"""Commercially safe (Apache 2.0) Seed-VC zero-shot voice conversion adapter."""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Tuple

import numpy as np

from ..config import validate_model_license
from ..ingest_character import read_wav_mono_f32
from .audio_cleanup import resample_audio_antialiased


def build_seed_vc_adapter(
    *,
    backbone: str = "seed_vc",
    target_sr: int = 48_000,
    device: str = "cuda",
    diffusion_steps: int = 25,
) -> Callable[[np.ndarray, int, str, int], Tuple[np.ndarray, int]]:
    """Build a license-checked Seed-VC callable `(source_audio, source_sr, target_anchor_wav, seed)`."""
    canonical = validate_model_license(backbone, role="vc")
    loaded: dict = {}

    def _convert(
        source_audio: np.ndarray,
        source_sr: int,
        target_anchor_wav: str,
        seed: int,
    ) -> Tuple[np.ndarray, int]:
        import torch

        torch.manual_seed(int(seed))
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(int(seed))

        if "seed_vc" not in loaded:
            from seed_vc import SeedVCWrapper  # type: ignore[import-not-found]

            loaded["seed_vc"] = SeedVCWrapper(device=device)

        vc = loaded["seed_vc"]
        ref_samples, ref_sr = read_wav_mono_f32(Path(target_anchor_wav))
        converted, out_sr = vc.convert_audio(
            source=source_audio,
            source_sr=source_sr,
            target=ref_samples,
            target_sr=ref_sr,
            diffusion_steps=diffusion_steps,
            length_adjust=1.0,
            inference_cfg_rate=0.7,
        )
        arr = np.asarray(converted, dtype=np.float32).squeeze()
        return resample_audio_antialiased(arr, int(out_sr), target_sr), target_sr

    _ = canonical
    return _convert
