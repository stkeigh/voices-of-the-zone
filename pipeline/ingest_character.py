"""Automated Character Bundle ingestion: cleanup, ECAPA outlier rejection, clustering, glottis clone."""

from __future__ import annotations

import subprocess
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Sequence, Tuple

import numpy as np

from .bundle import CharacterBundle, DeliveryAnchors, QCThresholds
from .config import is_combat_or_vocal_fx


@dataclass
class ClipAnalysis:
    path: Path
    duration_s: float
    rms_db: float
    peak: float
    estimated_f0_hz: float
    is_radio: bool
    embedding: np.ndarray


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def glottis_supports_source_lang(glottis_bin: str) -> bool:
    """Return True if the installed `glottis` CLI binary advertises `--source-lang`."""
    try:
        proc = subprocess.run(
            [glottis_bin, "--help"],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        combined = f"{proc.stdout}\n{proc.stderr}"
        return "--source-lang" in combined
    except OSError:
        return False


def read_wav_mono_f32(path: Path) -> Tuple[np.ndarray, int]:
    """Read 16-bit, 24-bit, or 32-bit PCM WAV into mono float32 in [-1.0, 1.0]."""
    with wave.open(str(path), "rb") as wf:
        channels = wf.getnchannels()
        sampwidth = wf.getsampwidth()
        sr = wf.getframerate()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)

    if sampwidth == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sampwidth == 3:
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        ints = (
            arr[:, 0].astype(np.int32)
            | (arr[:, 1].astype(np.int32) << 8)
            | (arr[:, 2].astype(np.int32) << 16)
        )
        ints = np.where(ints >= 0x800000, ints - 0x1000000, ints)
        data = ints.astype(np.float32) / 8388608.0
    elif sampwidth == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width {sampwidth} in {path}")

    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    return data, sr


def reject_speaker_outliers(
    clips: Sequence[ClipAnalysis],
    *,
    min_centroid_cosine: float = 0.68,
) -> Tuple[List[ClipAnalysis], List[ClipAnalysis], np.ndarray]:
    """Compute robust speaker centroid and reject misattributed foreign-speaker clips."""
    if not clips:
        raise ValueError("Cannot compute speaker centroid from zero clips")

    embs = np.stack([c.embedding / max(float(np.linalg.norm(c.embedding)), 1e-9) for c in clips])
    sim_matrix = embs @ embs.T
    medoid_idx = int(np.argmax(sim_matrix.mean(axis=1)))
    centroid = embs[medoid_idx].copy()

    inlier_mask = (embs @ centroid) >= min_centroid_cosine
    if inlier_mask.any():
        centroid = embs[inlier_mask].mean(axis=0)
        centroid /= max(float(np.linalg.norm(centroid)), 1e-9)

    kept: List[ClipAnalysis] = []
    rejected: List[ClipAnalysis] = []
    for clip, unit_emb in zip(clips, embs):
        if float(np.dot(unit_emb, centroid)) >= min_centroid_cosine:
            kept.append(clip)
        else:
            rejected.append(clip)

    if kept:
        final_embs = np.stack([c.embedding / max(float(np.linalg.norm(c.embedding)), 1e-9) for c in kept])
        centroid = final_embs.mean(axis=0)
        centroid /= max(float(np.linalg.norm(centroid)), 1e-9)

    return kept, rejected, centroid.astype(np.float32)


def cluster_delivery_anchors(
    clips: Sequence[ClipAnalysis],
    *,
    max_per_bucket: int = 3,
) -> DeliveryAnchors:
    """Cluster clean character clips into calm, urgent, whisper, and radio delivery anchors."""
    radio = [c for c in clips if c.is_radio]
    clean = [c for c in clips if not c.is_radio]

    if not clean:
        return DeliveryAnchors(radio=[str(c.path) for c in radio[:max_per_bucket]])

    rms_vals = np.array([c.rms_db for c in clean], dtype=np.float32)
    p25 = float(np.percentile(rms_vals, 25))
    p75 = float(np.percentile(rms_vals, 75))

    whisper: List[ClipAnalysis] = []
    calm: List[ClipAnalysis] = []
    urgent: List[ClipAnalysis] = []

    for c in clean:
        if c.rms_db <= p25 and c.rms_db < -26.0:
            whisper.append(c)
        elif c.rms_db >= p75 and (c.rms_db > -18.0 or c.estimated_f0_hz > 175.0):
            urgent.append(c)
        else:
            calm.append(c)

    if not calm:
        calm = list(clean)

    def rank_key(c: ClipAnalysis) -> float:
        return abs(c.duration_s - 7.0)

    return DeliveryAnchors(
        calm=[str(c.path) for c in sorted(calm, key=rank_key)[:max_per_bucket]],
        urgent=[str(c.path) for c in sorted(urgent, key=rank_key)[:max_per_bucket]],
        whisper=[str(c.path) for c in sorted(whisper, key=rank_key)[:max_per_bucket]],
        radio=[str(c.path) for c in sorted(radio, key=rank_key)[:max_per_bucket]],
    )


def ingest_character_bundle(
    speaker_id: str,
    display_name: str,
    input_wavs: Sequence[Path],
    output_dir: Path,
    *,
    embed_fn: Callable[[np.ndarray, int], np.ndarray],
    clean_fn: Optional[Callable[[np.ndarray, int], np.ndarray]] = None,
    accent_strategy: str = "donor_vc",
    accent_donor_id: Optional[str] = "uk_en_male_gritty_01",
    min_duration_s: float = 3.0,
    max_duration_s: float = 12.0,
    min_centroid_cosine: float = 0.68,
    glottis_bin: Optional[str] = None,
) -> Tuple[CharacterBundle, List[Path]]:
    """Build a unified CharacterBundle from raw Ukrainian character WAVs."""
    char_dir = Path(output_dir) / speaker_id
    anchors_dir = char_dir / "anchors"
    anchors_dir.mkdir(parents=True, exist_ok=True)

    analyses: List[ClipAnalysis] = []
    for wav_path in input_wavs:
        if is_combat_or_vocal_fx(wav_path.stem, text="placeholder"):
            continue
        samples, sr = read_wav_mono_f32(wav_path)
        if clean_fn is not None:
            samples = clean_fn(samples, sr)
        dur = len(samples) / float(sr)
        if dur < min_duration_s or dur > max_duration_s:
            continue
        peak = float(np.max(np.abs(samples))) if len(samples) else 0.0
        if peak >= 0.995 or peak < 1e-4:
            continue
        rms = float(np.sqrt(np.mean(samples * samples)))
        rms_db = float(20.0 * np.log10(max(rms, 1e-9)))
        emb = np.asarray(embed_fn(samples, sr), dtype=np.float32)
        is_radio = "radio" in wav_path.stem.lower() or "pda" in wav_path.stem.lower()
        analyses.append(
            ClipAnalysis(
                path=wav_path,
                duration_s=dur,
                rms_db=rms_db,
                peak=peak,
                estimated_f0_hz=130.0,
                is_radio=is_radio,
                embedding=emb,
            )
        )

    kept, rejected, centroid = reject_speaker_outliers(
        analyses, min_centroid_cosine=min_centroid_cosine
    )
    centroid_path = char_dir / "ecapa_centroid.npy"
    np.save(centroid_path, centroid)

    anchors = cluster_delivery_anchors(kept)
    glottis_profile_path = char_dir / f"{speaker_id}.glottis"

    if glottis_bin and kept:
        cmd = [glottis_bin, "--clone", str(kept[0].path)]
        if glottis_supports_source_lang(glottis_bin):
            cmd.extend(["--source-lang", "uk"])
        cmd.extend(["--save-profile", str(glottis_profile_path)])
        subprocess.run(cmd, check=True)

    bundle = CharacterBundle(
        speaker_id=speaker_id,
        display_name=display_name,
        source_lang="uk",
        glottis_profile=str(glottis_profile_path),
        identity_embedding_path=str(centroid_path),
        accent_strategy=accent_strategy,  # type: ignore[arg-type]
        accent_donor_id=accent_donor_id if accent_strategy == "donor_vc" else None,
        delivery_anchors=anchors,
        qc_thresholds=QCThresholds(),
    )
    bundle.save(char_dir / "bundle.json")
    return bundle, [r.path for r in rejected]
