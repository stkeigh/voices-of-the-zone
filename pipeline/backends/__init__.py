"""Backend suite factory supporting Apache 2.0/MIT GPU weights and deterministic CPU dry-run."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np

from ..config import PipelineConfig, validate_model_license
from ..render_hybrid import LineProsody
from .audio_cleanup import build_deepfilternet_silero_cleaner, resample_audio_antialiased
from .embeddings_asr import build_faster_whisper_asr, build_speechbrain_ecapa_embedder
from .tts_backbones import build_tts_adapter
from .vc_backbones import build_seed_vc_adapter


@dataclass
class BackendSuite:
    clean_fn: Optional[Callable[[np.ndarray, int], np.ndarray]]
    embed_fn: Callable[[np.ndarray, int], np.ndarray]
    transcribe_fn: Callable[[np.ndarray, int], str]
    align_words_fn: Callable[[np.ndarray, int], List[Dict]]
    tts_fn: Callable[[str, str, str, int, LineProsody], Tuple[np.ndarray, int]]
    vc_fn: Callable[[np.ndarray, int, str, int], Tuple[np.ndarray, int]]


def build_dry_run_backends(config: PipelineConfig) -> BackendSuite:
    """Build deterministic, zero-GPU synthetic backends for end-to-end pipeline smoke tests."""
    validate_model_license(config.tts_backbone, role="tts")
    validate_model_license(config.vc_backbone, role="vc")
    sr = config.target_sample_rate
    last_spoken: Dict[str, str] = {"text": ""}

    def _anchor_vector(tag: str) -> np.ndarray:
        digest = hashlib.sha256(tag.encode("utf-8")).digest()
        raw = np.frombuffer(digest[:32], dtype=np.uint8).astype(np.float32) + 1.0
        return (raw / np.linalg.norm(raw)).astype(np.float32)

    def _embed(samples: np.ndarray, sample_rate: int) -> np.ndarray:
        if len(samples) >= 32:
            vec = np.ones(32, dtype=np.float32)
            vec[0] = float(np.sqrt(np.mean(samples * samples))) + 1.0
            return (vec / np.linalg.norm(vec)).astype(np.float32)
        return _anchor_vector("default")

    def _tts(
        backbone: str,
        text: str,
        anchor_wav: str,
        seed: int,
        prosody: LineProsody,
    ) -> Tuple[np.ndarray, int]:
        validate_model_license(backbone, role="tts")
        last_spoken["text"] = text
        dur = max(prosody.duration_s, 0.55)
        n = int(round(dur * sr))
        t = np.arange(n, dtype=np.float32) / float(sr)
        f0 = 125.0 + (seed % 17) * 0.5
        env = np.minimum(t / 0.03, 1.0) * np.minimum((dur - t) / 0.04, 1.0)
        wave = 0.22 * env * (
            np.sin(2.0 * np.pi * f0 * t)
            + 0.4 * np.sin(2.0 * np.pi * 2.0 * f0 * t)
            + 0.18 * np.sin(2.0 * np.pi * 3.0 * f0 * t)
        )
        return wave.astype(np.float32), sr

    def _vc(
        source_audio: np.ndarray,
        source_sr: int,
        target_anchor_wav: str,
        seed: int,
    ) -> Tuple[np.ndarray, int]:
        resampled = resample_audio_antialiased(source_audio, source_sr, sr)
        return (resampled * 0.98).astype(np.float32), sr

    def _transcribe(samples: np.ndarray, sample_rate: int) -> str:
        return last_spoken["text"]

    def _align_words(samples: np.ndarray, sample_rate: int) -> List[Dict]:
        words = [w for w in last_spoken["text"].split() if w.strip()]
        if not words:
            return []
        dur = len(samples) / float(max(sample_rate, 1))
        step = dur / len(words)
        return [
            {
                "word": w,
                "start_s": round(i * step, 4),
                "end_s": round((i + 1) * step, 4),
                "probability": 0.99,
            }
            for i, w in enumerate(words)
        ]

    return BackendSuite(
        clean_fn=lambda s, r: s,
        embed_fn=_embed,
        transcribe_fn=_transcribe,
        align_words_fn=_align_words,
        tts_fn=_tts,
        vc_fn=_vc,
    )


def build_production_backends(
    config: PipelineConfig,
    *,
    device: str = "cuda",
    whisper_model: str = "large-v3-turbo",
) -> BackendSuite:
    """Build real lazy-loaded GPU/CPU backends using exclusively Apache 2.0 / MIT models."""
    validate_model_license(config.tts_backbone, role="tts")
    validate_model_license(config.vc_backbone, role="vc")
    transcribe_fn, align_words_fn = build_faster_whisper_asr(
        model_size=whisper_model,
        device=device,
        compute_type="float16" if device == "cuda" else "int8",
    )
    return BackendSuite(
        clean_fn=build_deepfilternet_silero_cleaner(apply_vad_trim=True),
        embed_fn=build_speechbrain_ecapa_embedder(device=device),
        transcribe_fn=transcribe_fn,
        align_words_fn=align_words_fn,
        tts_fn=build_tts_adapter(target_sr=config.target_sample_rate, device=device),
        vc_fn=build_seed_vc_adapter(
            backbone=config.vc_backbone,
            target_sr=config.target_sample_rate,
            device=device,
        ),
    )


__all__ = [
    "BackendSuite",
    "build_dry_run_backends",
    "build_production_backends",
    "build_deepfilternet_silero_cleaner",
    "build_speechbrain_ecapa_embedder",
    "build_faster_whisper_asr",
    "build_tts_adapter",
    "build_seed_vc_adapter",
    "resample_audio_antialiased",
]
