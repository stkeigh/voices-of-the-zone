"""Hard-fail QC gatekeeper and 4-take tournament selector for Voices of the Zone."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, FrozenSet, List, Optional, Tuple

import numpy as np

from .bundle import CharacterBundle
from .config import PipelineConfig
from .ingest_character import cosine_similarity

STOPWORDS: FrozenSet[str] = frozenset({
    "a", "an", "the", "to", "of", "in", "on", "at", "for", "and", "or", "is", "it",
    "be", "as", "by", "that", "this", "with", "from", "are", "was", "were",
})

LEAD_IN_FILLERS: FrozenSet[str] = frozenset({"uh", "um", "er", "ah", "hmm"})


@dataclass
class TakeEvaluation:
    seed: int
    wav_path: Optional[str]
    ok: bool
    score: float
    wer: float
    missing_words: List[str]
    has_lead_in_filler: bool
    speaker_cosine: float
    duration_ratio: float
    active_speech_s: float
    clipped: bool
    dc_offset: float
    max_internal_gap_s: float
    failures: List[str] = field(default_factory=list)
    recipe_hash: str = ""


@dataclass
class TournamentResult:
    line_id: str
    speaker_id: str
    ok: bool
    status: str  # "approved" | "quarantined"
    selected_take: Optional[TakeEvaluation]
    attempts: List[TakeEvaluation]
    output_path: Optional[str]
    error: Optional[str] = None


def compute_recipe_hash(
    *,
    text: str,
    bundle_version: str,
    speaker_id: str,
    backbone: str,
    seed: int,
    glottis_post_params: Dict | None = None,
) -> str:
    payload = {
        "text": text,
        "bundle_version": bundle_version,
        "speaker_id": speaker_id,
        "backbone": backbone,
        "seed": seed,
        "glottis_post_params": glottis_post_params or {},
    }
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def normalize_content_words(text: str) -> List[str]:
    tokens = re.findall(r"[a-zA-Z0-9']+", text.lower())
    return [t for t in tokens if t not in STOPWORDS]


def check_whisper_words(
    expected_text: str,
    transcript: str,
    lexicon: FrozenSet[str] = frozenset(),
) -> Tuple[float, List[str], bool]:
    """Compute content-word miss rate, missing words, and lead-in filler detection."""
    exp_tokens = normalize_content_words(expected_text)
    got_raw = re.findall(r"[a-zA-Z0-9']+", transcript.lower())
    got_set = set(got_raw)

    has_lead_in_filler = bool(
        got_raw and got_raw[0] in LEAD_IN_FILLERS and (not exp_tokens or exp_tokens[0] != got_raw[0])
    )

    if not exp_tokens:
        return 0.0, [], has_lead_in_filler

    missing = []
    for tok in exp_tokens:
        if tok in got_set:
            continue
        if tok in lexicon and any(g.startswith(tok[:4]) for g in got_set if len(tok) >= 4):
            continue
        missing.append(tok)

    wer = len(missing) / float(len(exp_tokens))
    return wer, missing, has_lead_in_filler


def measure_signal_hygiene(samples: np.ndarray, sr: int) -> Tuple[bool, float, float, float]:
    """Return (clipped, dc_offset, active_speech_s, max_internal_gap_s)."""
    if len(samples) == 0:
        return False, 0.0, 0.0, 0.0
    peak = float(np.max(np.abs(samples)))
    clipped = peak >= 0.999
    dc_offset = float(abs(np.mean(samples)))

    frame_len = max(int(sr * 0.020), 1)
    n_frames = len(samples) // frame_len
    if n_frames == 0:
        return clipped, dc_offset, 0.0, 0.0

    frames = samples[: n_frames * frame_len].reshape(n_frames, frame_len)
    rms = np.sqrt(np.mean(frames * frames, axis=1))
    thresh = max(float(np.max(rms)) * 0.06, 1e-4)
    active = rms >= thresh

    active_indices = np.flatnonzero(active)
    if len(active_indices) == 0:
        return clipped, dc_offset, 0.0, 0.0

    active_speech_s = float(np.sum(active) * (frame_len / float(sr)))
    first, last = int(active_indices[0]), int(active_indices[-1])
    max_gap_frames = 0
    cur_gap = 0
    for is_act in active[first : last + 1]:
        if not is_act:
            cur_gap += 1
            if cur_gap > max_gap_frames:
                max_gap_frames = cur_gap
        else:
            cur_gap = 0
    max_internal_gap_s = float(max_gap_frames * (frame_len / float(sr)))
    return clipped, dc_offset, active_speech_s, max_internal_gap_s


def evaluate_take(
    *,
    samples: np.ndarray,
    sr: int,
    expected_text: str,
    transcript: str,
    take_embedding: np.ndarray,
    speaker_centroid: np.ndarray,
    target_duration_s: float,
    bundle: CharacterBundle,
    config: PipelineConfig,
    seed: int,
    backbone: str,
    wav_path: Optional[str] = None,
    prosody_max_pause_s: float = 0.0,
    glottis_post_params: Optional[Dict] = None,
) -> TakeEvaluation:
    """Run all 4 hard QC gates on a single synthesized take."""
    thresholds = bundle.qc_thresholds
    failures: List[str] = []

    wer, missing, lead_in = check_whisper_words(
        expected_text, transcript, lexicon=config.stalker_lexicon
    )
    if missing:
        failures.append(f"missing_words:{','.join(missing)}")
    if lead_in:
        failures.append("lead_in_filler")

    spk_cos = cosine_similarity(take_embedding, speaker_centroid)
    if spk_cos < thresholds.min_speaker_cosine:
        failures.append(f"speaker_cosine_low:{spk_cos:.3f}<{thresholds.min_speaker_cosine:.2f}")

    clipped, dc_offset, active_speech_s, max_gap_s = measure_signal_hygiene(samples, sr)
    dur_s = len(samples) / float(sr) if sr > 0 else 0.0
    duration_ratio = dur_s / max(target_duration_s, 1e-3)
    if not (thresholds.min_duration_ratio <= duration_ratio <= thresholds.max_duration_ratio):
        failures.append(f"duration_ratio_oob:{duration_ratio:.2f}")

    word_count = len(re.findall(r"[a-zA-Z0-9']+", expected_text))
    if word_count <= 2 and active_speech_s < thresholds.min_short_line_speech_s:
        failures.append(f"short_line_too_brief:{active_speech_s:.2f}s")

    if clipped:
        failures.append("clipping")
    if dc_offset > thresholds.max_dc_offset:
        failures.append(f"dc_offset:{dc_offset:.4f}")
    allowed_gap = max(thresholds.max_unprompted_gap_s, prosody_max_pause_s + 0.15)
    if max_gap_s > allowed_gap:
        failures.append(f"dead_air_gap:{max_gap_s:.2f}s")

    dur_penalty = min(abs(duration_ratio - 1.0) / 0.5, 1.0)
    score = (
        0.45 * (1.0 - min(wer, 1.0))
        + 0.35 * max(0.0, min(spk_cos, 1.0))
        + 0.20 * (1.0 - dur_penalty)
    )
    if failures:
        score *= 0.5

    recipe_hash = compute_recipe_hash(
        text=expected_text,
        bundle_version=bundle.bundle_version,
        speaker_id=bundle.speaker_id,
        backbone=backbone,
        seed=seed,
        glottis_post_params=glottis_post_params,
    )

    return TakeEvaluation(
        seed=seed,
        wav_path=wav_path,
        ok=len(failures) == 0,
        score=round(score, 4),
        wer=round(wer, 4),
        missing_words=missing,
        has_lead_in_filler=lead_in,
        speaker_cosine=round(spk_cos, 4),
        duration_ratio=round(duration_ratio, 4),
        active_speech_s=round(active_speech_s, 4),
        clipped=clipped,
        dc_offset=round(dc_offset, 5),
        max_internal_gap_s=round(max_gap_s, 4),
        failures=failures,
        recipe_hash=recipe_hash,
    )


def run_qc_tournament(
    *,
    line_id: str,
    expected_text: str,
    target_duration_s: float,
    bundle: CharacterBundle,
    speaker_centroid: np.ndarray,
    config: PipelineConfig,
    base_seed: int,
    synthesize_fn: Callable[[int], Tuple[np.ndarray, int]],
    transcribe_fn: Callable[[np.ndarray, int], str],
    embed_fn: Callable[[np.ndarray, int], np.ndarray],
    save_wav_fn: Callable[[Path, np.ndarray, int], None],
    spoken_dir: Path,
    quarantine_dir: Path,
    progress_jsonl: Path,
    prosody_max_pause_s: float = 0.0,
) -> TournamentResult:
    """Run up to 4 takes, early-exiting on high-scoring pass; hard-fail to quarantine on failure."""
    attempts: List[TakeEvaluation] = []
    best_pass: Optional[Tuple[TakeEvaluation, np.ndarray, int]] = None
    best_any: Optional[Tuple[TakeEvaluation, np.ndarray, int]] = None

    for idx in range(config.tournament_max_takes):
        seed = base_seed + idx * config.tournament_seed_step
        samples, sr = synthesize_fn(seed)
        transcript = transcribe_fn(samples, sr)
        emb = embed_fn(samples, sr)
        ev = evaluate_take(
            samples=samples,
            sr=sr,
            expected_text=expected_text,
            transcript=transcript,
            take_embedding=emb,
            speaker_centroid=speaker_centroid,
            target_duration_s=target_duration_s,
            bundle=bundle,
            config=config,
            seed=seed,
            backbone=config.tts_backbone,
            prosody_max_pause_s=prosody_max_pause_s,
        )
        attempts.append(ev)

        if best_any is None or ev.score > best_any[0].score:
            best_any = (ev, samples, sr)
        if ev.ok:
            if best_pass is None or ev.score > best_pass[0].score:
                best_pass = (ev, samples, sr)
            if ev.score >= config.tournament_early_exit_score:
                break

    progress_jsonl.parent.mkdir(parents=True, exist_ok=True)

    if best_pass is not None:
        ev, samples, sr = best_pass
        out_path = Path(spoken_dir) / bundle.speaker_id / f"{line_id}.wav"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        save_wav_fn(out_path, samples, sr)
        ev.wav_path = str(out_path)
        result = TournamentResult(
            line_id=line_id,
            speaker_id=bundle.speaker_id,
            ok=True,
            status="approved",
            selected_take=ev,
            attempts=attempts,
            output_path=str(out_path),
            error=None,
        )
    else:
        assert best_any is not None
        ev, samples, sr = best_any
        out_path = Path(quarantine_dir) / bundle.speaker_id / f"{line_id}.wav"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        save_wav_fn(out_path, samples, sr)
        ev.wav_path = str(out_path)
        err_msg = "; ".join(ev.failures) if ev.failures else "qc_failed_all_takes"
        result = TournamentResult(
            line_id=line_id,
            speaker_id=bundle.speaker_id,
            ok=False,
            status="quarantined",
            selected_take=ev,
            attempts=attempts,
            output_path=str(out_path),
            error=err_msg,
        )

    log_row = {
        "line_id": result.line_id,
        "speaker_id": result.speaker_id,
        "ok": result.ok,
        "status": result.status,
        "wav": result.output_path,
        "error": result.error,
        "score": result.selected_take.score if result.selected_take else 0.0,
        "seed": result.selected_take.seed if result.selected_take else base_seed,
        "recipe_hash": result.selected_take.recipe_hash if result.selected_take else "",
        "attempts": len(attempts),
    }
    with progress_jsonl.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(log_row, ensure_ascii=False) + "\n")

    return result
