"""Lazy-loaded DeepFilterNet (MIT) + Silero VAD (MIT) cleanup adapter."""

from __future__ import annotations

from fractions import Fraction
from typing import Callable

import numpy as np
from scipy.signal import resample_poly


def resample_audio_antialiased(samples: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
    """Anti-aliased polyphase resampling preserving float32 [-1, 1] dynamics."""
    if orig_sr == target_sr or len(samples) == 0:
        return samples.astype(np.float32, copy=False)
    ratio = Fraction(target_sr, orig_sr).limit_denominator(1000)
    out = resample_poly(samples.astype(np.float64), ratio.numerator, ratio.denominator)
    return np.clip(out, -1.0, 1.0).astype(np.float32)


def build_deepfilternet_silero_cleaner(*, apply_vad_trim: bool = True) -> Callable[[np.ndarray, int], np.ndarray]:
    """Build a lazy-loaded DeepFilterNet3 + Silero VAD audio cleaner."""
    state: dict = {}

    def _clean(samples: np.ndarray, sr: int) -> np.ndarray:
        import torch
        from df.enhance import enhance, init_df

        if "df_model" not in state:
            model, df_state, _ = init_df(post_filter=True)
            state["df_model"] = model
            state["df_state"] = df_state
            state["df_sr"] = int(df_state.sr())

        df_sr = state["df_sr"]
        work = resample_audio_antialiased(samples, sr, df_sr)
        tensor = torch.from_numpy(work).unsqueeze(0)
        enhanced = enhance(state["df_model"], state["df_state"], tensor)
        cleaned = enhanced.squeeze(0).detach().cpu().numpy().astype(np.float32)

        if apply_vad_trim:
            from silero_vad import get_speech_timestamps, load_silero_vad

            if "vad_model" not in state:
                state["vad_model"] = load_silero_vad()
            vad_16k = resample_audio_antialiased(cleaned, df_sr, 16_000)
            stamps = get_speech_timestamps(
                torch.from_numpy(vad_16k),
                state["vad_model"],
                sampling_rate=16_000,
                min_silence_duration_ms=250,
                speech_pad_ms=60,
            )
            if stamps:
                scale = df_sr / 16_000.0
                start = max(0, int(round(stamps[0]["start"] * scale)))
                end = min(len(cleaned), int(round(stamps[-1]["end"] * scale)))
                if end > start:
                    cleaned = cleaned[start:end]

        return resample_audio_antialiased(cleaned, df_sr, sr)

    return _clean
