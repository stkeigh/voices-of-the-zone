"""Commercially safe (Apache 2.0) TTS adapters: VoxCPM2, Qwen3-TTS, and Orpheus TTS."""

from __future__ import annotations

from typing import Callable, Tuple

import numpy as np

from ..config import validate_model_license
from ..render_hybrid import LineProsody
from .audio_cleanup import resample_audio_antialiased


def build_tts_adapter(
    *,
    target_sr: int = 48_000,
    device: str = "cuda",
) -> Callable[[str, str, str, int, LineProsody], Tuple[np.ndarray, int]]:
    """Build a license-checked zero-shot TTS callable `(backbone, text, anchor_wav, seed, prosody)`."""
    loaded: dict = {}

    def _synthesize(
        backbone: str,
        text: str,
        anchor_wav: str,
        seed: int,
        prosody: LineProsody,
    ) -> Tuple[np.ndarray, int]:
        canonical = validate_model_license(backbone, role="tts")

        import torch

        torch.manual_seed(int(seed))
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(int(seed))

        if canonical == "voxcpm2":
            if "voxcpm2" not in loaded:
                from voxcpm import VoxCPM  # type: ignore[import-not-found]

                loaded["voxcpm2"] = VoxCPM.from_pretrained("openbmb/VoxCPM-2", device=device)
            model = loaded["voxcpm2"]
            wav = model.generate(
                text=text,
                prompt_wav_path=anchor_wav,
                cfg_value=2.0,
                inference_timesteps=16,
            )
            native_sr = int(getattr(model, "sample_rate", 48_000))
            arr = np.asarray(wav, dtype=np.float32).squeeze()
            return resample_audio_antialiased(arr, native_sr, target_sr), target_sr

        if canonical == "qwen3_tts":
            if "qwen3_tts" not in loaded:
                from qwen_tts import QwenTTS  # type: ignore[import-not-found]

                loaded["qwen3_tts"] = QwenTTS.from_pretrained("Qwen/Qwen3-TTS-1.7B", device=device)
            model = loaded["qwen3_tts"]
            wav, native_sr = model.synthesize(
                text=text,
                reference_audio=anchor_wav,
                seed=int(seed),
            )
            arr = np.asarray(wav, dtype=np.float32).squeeze()
            return resample_audio_antialiased(arr, int(native_sr), target_sr), target_sr

        if canonical == "orpheus_tts":
            if "orpheus_tts" not in loaded:
                from orpheus_tts import OrpheusModel  # type: ignore[import-not-found]

                loaded["orpheus_tts"] = OrpheusModel(model_name="canopylabs/orpheus-3b-0.1-ft")
            model = loaded["orpheus_tts"]
            chunks = list(model.generate_speech(prompt=text, voice=anchor_wav, seed=int(seed)))
            pcm = np.frombuffer(b"".join(chunks), dtype=np.int16).astype(np.float32) / 32768.0
            return resample_audio_antialiased(pcm, 24_000, target_sr), target_sr

        raise RuntimeError(f"Unhandled allowlisted TTS backbone: {canonical}")

    return _synthesize
