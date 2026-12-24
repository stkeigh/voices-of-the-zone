"""Post-processing via glottis --post-wav, ITU-R BS.1770-4 LUFS mastering, 24-bit WAV + iXML + manifest."""

from __future__ import annotations

import json
import struct
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from xml.sax.saxutils import escape

import numpy as np
from scipy.signal import lfilter

from .config import PipelineConfig


@dataclass
class ExportManifest:
    line_id: str
    speaker_id: str
    wav_path: str
    sample_rate: int
    bit_depth: int
    duration_s: float
    integrated_lufs: float
    true_peak_dbtp: float
    recipe_hash: str
    qc_score: float
    glottis_post_applied: bool
    respirator: str
    constriction: float
    lipsync_phonemes: List[Dict]


def k_weight_filter(samples: np.ndarray, sr: int) -> np.ndarray:
    """ITU-R BS.1770-4 two-stage K-weighting filter (high-shelf pre-filter + RLB high-pass)."""
    f0 = 1681.974450955533
    G = 3.999843853973347
    Q = 0.7071752369554196
    K = np.tan(np.pi * f0 / sr)
    Vh = 10.0 ** (G / 20.0)
    Vb = Vh ** 0.4996667741545416
    a0 = 1.0 + K / Q + K * K
    b1 = np.array([
        (Vh + Vb * K / Q + K * K) / a0,
        2.0 * (K * K - Vh) / a0,
        (Vh - Vb * K / Q + K * K) / a0,
    ])
    a1 = np.array([1.0, 2.0 * (K * K - 1.0) / a0, (1.0 - K / Q + K * K) / a0])

    f0_hp = 38.13547087602444
    Q_hp = 0.5003270373238773
    K_hp = np.tan(np.pi * f0_hp / sr)
    a0_hp = 1.0 + K_hp / Q_hp + K_hp * K_hp
    b2 = np.array([1.0, -2.0, 1.0]) / a0_hp
    a2 = np.array([1.0, 2.0 * (K_hp * K_hp - 1.0) / a0_hp, (1.0 - K_hp / Q_hp + K_hp * K_hp) / a0_hp])

    y = lfilter(b1, a1, samples.astype(np.float64))
    y = lfilter(b2, a2, y)
    return y


def measure_integrated_lufs(samples: np.ndarray, sr: int) -> float:
    """Measure ITU-R BS.1770-4 gated integrated loudness in LUFS."""
    if len(samples) == 0:
        return -70.0
    kw = k_weight_filter(samples, sr)
    block_len = int(round(0.400 * sr))
    hop_len = int(round(0.100 * sr))

    if len(kw) < block_len:
        ms = float(np.mean(kw * kw))
        return float(-0.691 + 10.0 * np.log10(max(ms, 1e-12)))

    block_ms = []
    for start in range(0, len(kw) - block_len + 1, hop_len):
        seg = kw[start : start + block_len]
        block_ms.append(float(np.mean(seg * seg)))

    block_ms_arr = np.asarray(block_ms, dtype=np.float64)
    block_lufs = -0.691 + 10.0 * np.log10(np.maximum(block_ms_arr, 1e-12))

    abs_pass = block_ms_arr[block_lufs > -70.0]
    if len(abs_pass) == 0:
        return -70.0
    ungated_lufs = -0.691 + 10.0 * np.log10(float(np.mean(abs_pass)))

    rel_pass = block_ms_arr[block_lufs > (ungated_lufs - 10.0)]
    if len(rel_pass) == 0:
        return float(ungated_lufs)
    return float(-0.691 + 10.0 * np.log10(float(np.mean(rel_pass))))


def trim_and_pad(
    samples: np.ndarray,
    sr: int,
    *,
    pad_ms: float = 50.0,
    silence_db: float = -50.0,
) -> np.ndarray:
    """Trim leading/trailing silence and apply deterministic head/tail padding."""
    if len(samples) == 0:
        return samples
    thresh = 10.0 ** (silence_db / 20.0)
    active = np.flatnonzero(np.abs(samples) >= thresh)
    if len(active) == 0:
        core = samples
    else:
        core = samples[int(active[0]) : int(active[-1]) + 1]
    pad_n = int(round((pad_ms / 1000.0) * sr))
    pad = np.zeros(pad_n, dtype=np.float32)
    return np.concatenate([pad, core.astype(np.float32), pad])


def normalize_lufs_and_limit(
    samples: np.ndarray,
    sr: int,
    *,
    target_lufs: float = -23.0,
    true_peak_ceiling_dbtp: float = -1.0,
) -> Tuple[np.ndarray, float, float]:
    """Normalize audio to target LUFS while honoring true-peak ceiling."""
    current_lufs = measure_integrated_lufs(samples, sr)
    gain_db = target_lufs - current_lufs
    gain_lin = 10.0 ** (gain_db / 20.0)
    scaled = samples.astype(np.float64) * gain_lin

    ceiling_lin = 10.0 ** (true_peak_ceiling_dbtp / 20.0)
    peak = float(np.max(np.abs(scaled))) if len(scaled) else 0.0
    if peak > ceiling_lin and peak > 1e-9:
        scaled = np.tanh(scaled / ceiling_lin) * ceiling_lin

    out = scaled.astype(np.float32)
    final_lufs = measure_integrated_lufs(out, sr)
    final_peak = float(np.max(np.abs(out))) if len(out) else 1e-9
    final_dbtp = float(20.0 * np.log10(max(final_peak, 1e-9)))
    return out, round(final_lufs, 2), round(final_dbtp, 2)


def write_wav_24bit_with_ixml(
    path: Path,
    samples: np.ndarray,
    sr: int,
    *,
    recipe_hash: str,
    speaker_id: str,
    line_id: str,
) -> None:
    """Write 48 kHz / 24-bit mono PCM WAV with an embedded iXML metadata chunk."""
    clipped = np.clip(samples, -1.0, 1.0)
    int_vals = np.round(clipped * 8388607.0).astype(np.int32)
    b0 = (int_vals & 0xFF).astype(np.uint8)
    b1 = ((int_vals >> 8) & 0xFF).astype(np.uint8)
    b2 = ((int_vals >> 16) & 0xFF).astype(np.uint8)
    pcm_bytes = np.stack([b0, b1, b2], axis=1).tobytes()

    ixml_str = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<BWFXML>"
        "<PROJECT>Voices-Of-The-Zone</PROJECT>"
        f"<SCENE>{escape(speaker_id)}</SCENE>"
        f"<TAKE>{escape(line_id)}</TAKE>"
        f"<USER><RECIPE_SHA256>{escape(recipe_hash)}</RECIPE_SHA256></USER>"
        "</BWFXML>"
    )
    ixml_bytes = ixml_str.encode("utf-8")
    if len(ixml_bytes) % 2 == 1:
        ixml_bytes += b"\x00"

    fmt_chunk = struct.pack(
        "<4sIHHIIHH",
        b"fmt ",
        16,
        1,
        1,
        sr,
        sr * 3,
        3,
        24,
    )
    data_chunk = struct.pack("<4sI", b"data", len(pcm_bytes)) + pcm_bytes
    if len(pcm_bytes) % 2 == 1:
        data_chunk += b"\x00"
    ixml_chunk = struct.pack("<4sI", b"iXML", len(ixml_bytes)) + ixml_bytes

    riff_size = 4 + len(fmt_chunk) + len(data_chunk) + len(ixml_chunk)
    header = struct.pack("<4sI4s", b"RIFF", riff_size, b"WAVE")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + fmt_chunk + data_chunk + ixml_chunk)


def run_glottis_post_pipe(
    samples: np.ndarray,
    sr: int,
    *,
    glottis_bin: str,
    profile_path: str,
    constriction: float = 0.0,
    respirator: str = "none",
    target_lufs: float = -23.0,
) -> np.ndarray:
    """Pipe raw 48 kHz f32 PCM through `glottis --post-stdin --post-stdout`."""
    cmd = [
        glottis_bin,
        "--post-stdin",
        "--post-stdout",
        "--load-profile",
        profile_path,
        "--constriction",
        f"{constriction:.3f}",
        "--respirator",
        respirator,
        "--lufs",
        f"{target_lufs:.2f}",
    ]
    proc = subprocess.run(
        cmd,
        input=samples.astype(np.float32).tobytes(),
        capture_output=True,
        check=True,
    )
    return np.frombuffer(proc.stdout, dtype=np.float32).copy()


def master_and_export(
    *,
    line_id: str,
    speaker_id: str,
    samples: np.ndarray,
    sr: int,
    out_wav: Path,
    recipe_hash: str,
    qc_score: float,
    config: PipelineConfig,
    glottis_profile: Optional[str] = None,
    constriction: float = 0.0,
    respirator: str = "none",
    apply_glottis_post: bool = False,
    lipsync_phonemes: Optional[List[Dict]] = None,
) -> ExportManifest:
    """Run optional glottis post-pass, trim/pad, K-weighted LUFS master, and write 24-bit WAV + JSON."""
    audio = samples.astype(np.float32)
    if apply_glottis_post and glottis_profile:
        audio = run_glottis_post_pipe(
            audio,
            sr,
            glottis_bin=config.glottis_bin,
            profile_path=glottis_profile,
            constriction=constriction,
            respirator=respirator,
            target_lufs=config.target_lufs,
        )

    audio = trim_and_pad(audio, sr, pad_ms=config.pad_ms)
    mastered, final_lufs, final_dbtp = normalize_lufs_and_limit(
        audio,
        sr,
        target_lufs=config.target_lufs,
        true_peak_ceiling_dbtp=config.true_peak_ceiling_dbtp,
    )

    write_wav_24bit_with_ixml(
        out_wav,
        mastered,
        sr,
        recipe_hash=recipe_hash,
        speaker_id=speaker_id,
        line_id=line_id,
    )

    manifest = ExportManifest(
        line_id=line_id,
        speaker_id=speaker_id,
        wav_path=str(out_wav),
        sample_rate=sr,
        bit_depth=config.target_bit_depth,
        duration_s=round(len(mastered) / float(sr), 4),
        integrated_lufs=final_lufs,
        true_peak_dbtp=final_dbtp,
        recipe_hash=recipe_hash,
        qc_score=qc_score,
        glottis_post_applied=bool(apply_glottis_post and glottis_profile),
        respirator=respirator,
        constriction=constriction,
        lipsync_phonemes=lipsync_phonemes or [],
    )
    manifest_path = out_wav.with_suffix(".json")
    manifest_path.write_text(json.dumps(asdict(manifest), indent=2), encoding="utf-8")
    return manifest
