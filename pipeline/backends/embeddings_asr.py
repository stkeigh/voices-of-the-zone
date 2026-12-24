"""Lazy-loaded SpeechBrain ECAPA-TDNN (Apache 2.0) and faster-whisper (MIT) adapters."""

from __future__ import annotations

from typing import Callable, Dict, List, Tuple

import numpy as np

from .audio_cleanup import resample_audio_antialiased


def build_speechbrain_ecapa_embedder(
    *,
    model_source: str = "speechbrain/spkrec-ecapa-voxceleb",
    device: str = "cuda",
) -> Callable[[np.ndarray, int], np.ndarray]:
    """Build a lazy-loaded 192-D ECAPA-TDNN speaker embedding callable."""
    state: dict = {}

    def _embed(samples: np.ndarray, sr: int) -> np.ndarray:
        import torch
        from speechbrain.inference.speaker import EncoderClassifier

        if "classifier" not in state:
            run_dev = device if (device == "cpu" or torch.cuda.is_available()) else "cpu"
            state["classifier"] = EncoderClassifier.from_hparams(
                source=model_source,
                run_opts={"device": run_dev},
            )

        wav_16k = resample_audio_antialiased(samples, sr, 16_000)
        wav_t = torch.from_numpy(wav_16k).unsqueeze(0)
        with torch.no_grad():
            emb = state["classifier"].encode_batch(wav_t)
        vec = emb.squeeze().detach().cpu().numpy().astype(np.float32)
        norm = max(float(np.linalg.norm(vec)), 1e-9)
        return (vec / norm).astype(np.float32)

    return _embed


def build_faster_whisper_asr(
    *,
    model_size: str = "large-v3-turbo",
    device: str = "cuda",
    compute_type: str = "float16",
) -> Tuple[Callable[[np.ndarray, int], str], Callable[[np.ndarray, int], List[Dict]]]:
    """Return `(transcribe_fn, word_timestamps_fn)` backed by faster-whisper (MIT)."""
    state: dict = {}

    def _get_model():
        if "model" not in state:
            from faster_whisper import WhisperModel

            state["model"] = WhisperModel(model_size, device=device, compute_type=compute_type)
        return state["model"]

    def _transcribe_with_words(samples: np.ndarray, sr: int) -> Tuple[str, List[Dict]]:
        model = _get_model()
        wav_16k = resample_audio_antialiased(samples, sr, 16_000)
        segments, _ = model.transcribe(
            wav_16k,
            language="en",
            beam_size=3,
            word_timestamps=True,
            vad_filter=True,
        )
        texts: List[str] = []
        words_out: List[Dict] = []
        for seg in segments:
            texts.append(seg.text.strip())
            for w in (seg.words or []):
                words_out.append({
                    "word": w.word.strip(),
                    "start_s": round(float(w.start), 4),
                    "end_s": round(float(w.end), 4),
                    "probability": round(float(w.probability), 4),
                })
        return " ".join(t for t in texts if t), words_out

    def _transcribe(samples: np.ndarray, sr: int) -> str:
        text, _ = _transcribe_with_words(samples, sr)
        return text

    def _align_words(samples: np.ndarray, sr: int) -> List[Dict]:
        _, words = _transcribe_with_words(samples, sr)
        return words

    return _transcribe, _align_words
