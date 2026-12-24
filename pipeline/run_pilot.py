"""End-to-end CLI orchestrator for Voices of the Zone hybrid neural-physics voice production."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

from .audit_quarantine import audit_progress_jsonl
from .backends import BackendSuite, build_dry_run_backends, build_production_backends
from .bundle import CharacterBundle
from .config import PipelineConfig, is_combat_or_vocal_fx
from .ingest_character import ingest_character_bundle, read_wav_mono_f32
from .master_export import ExportManifest, master_and_export
from .qc_gatekeeper import run_qc_tournament
from .render_hybrid import HybridRenderEngine, LineProsody, extract_uk_prosody
from .sid_resolver import (
    InventoryLine,
    infer_physical_cue,
    load_inventory_csv,
    normalize_speaker_id,
)


@dataclass
class BatchSummary:
    total_lines: int = 0
    approved: int = 0
    quarantined: int = 0
    kept_ukrainian_fx: int = 0
    manifests: List[ExportManifest] = field(default_factory=list)
    review_files: List[Path] = field(default_factory=list)


def _write_temp_pcm16(path: Path, samples: np.ndarray, sr: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def _estimate_text_duration_s(text: str) -> float:
    words = max(len(text.split()), 1)
    return max(0.65, round(words / 2.7, 2))


def run_pilot_batch(
    *,
    inventory_lines: List[InventoryLine],
    bundles_dir: Path,
    output_dir: Path,
    config: PipelineConfig,
    backends: BackendSuite,
    donor_anchors: Optional[Dict[str, str]] = None,
    reviews_dir: Optional[Path] = None,
    enable_glottis_post: bool = False,
    base_seed: int = 42,
) -> BatchSummary:
    """Execute end-to-end hybrid render -> 4-take QC -> glottis post -> 24-bit -23 LUFS export."""
    summary = BatchSummary(total_lines=len(inventory_lines))
    engine = HybridRenderEngine(
        config,
        tts_fn=backends.tts_fn,
        vc_fn=backends.vc_fn,
        donor_anchors=donor_anchors or {},
    )

    staging_spoken = output_dir / "_staging_spoken"
    quarantine_dir = output_dir / "quarantine"
    master_dir = output_dir / "pilot_spoken"
    prosody_cache_dir = output_dir / "prosody_cache"
    progress_jsonl = output_dir / "progress.jsonl"

    loaded_bundles: Dict[str, Tuple[CharacterBundle, np.ndarray]] = {}
    review_entries_by_speaker: Dict[str, Dict[str, Dict]] = {}

    for line in inventory_lines:
        if not line.should_synthesize_english or is_combat_or_vocal_fx(
            line.sid, tags=line.tags, text=line.en_text
        ):
            summary.kept_ukrainian_fx += 1
            progress_jsonl.parent.mkdir(parents=True, exist_ok=True)
            bypass_row = {
                "line_id": line.sid,
                "speaker_id": line.speaker_id,
                "ok": True,
                "status": "keep_ukrainian",
                "wav": line.uk_wav or None,
                "error": None,
            }
            with progress_jsonl.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(bypass_row, ensure_ascii=False) + "\n")
            continue

        if line.speaker_id not in loaded_bundles:
            bundle_path = bundles_dir / line.speaker_id / "bundle.json"
            bundle = CharacterBundle.load(bundle_path)
            centroid = np.load(bundle.identity_embedding_path).astype(np.float32)
            loaded_bundles[line.speaker_id] = (bundle, centroid)
        bundle, centroid = loaded_bundles[line.speaker_id]

        prosody = LineProsody(
            duration_s=line.target_duration_s or _estimate_text_duration_s(line.en_text)
        )
        if line.uk_wav and Path(line.uk_wav).exists() and shutil.which(config.glottis_bin):
            prosody_json = prosody_cache_dir / line.speaker_id / f"{line.sid}.prosody.json"
            try:
                prosody = extract_uk_prosody(
                    Path(line.uk_wav), prosody_json, glottis_bin=config.glottis_bin
                )
            except Exception:
                pass

        target_dur = (
            line.target_duration_s
            if line.target_duration_s > 0.0
            else prosody.duration_s
        )

        def _synth_seed(seed: int):
            decision = engine.render_line(
                line_id=line.sid,
                english_text=line.en_text,
                bundle=bundle,
                seed=seed,
                prosody=prosody,
                line_tags=line.tags,
            )
            if decision.samples is None:
                raise RuntimeError(f"Unexpected empty audio for line {line.sid}")
            return decision.samples, decision.sample_rate

        t_res = run_qc_tournament(
            line_id=line.sid,
            expected_text=line.en_text,
            target_duration_s=target_dur,
            bundle=bundle,
            speaker_centroid=centroid,
            config=config,
            base_seed=base_seed,
            synthesize_fn=_synth_seed,
            transcribe_fn=backends.transcribe_fn,
            embed_fn=backends.embed_fn,
            save_wav_fn=_write_temp_pcm16,
            spoken_dir=staging_spoken,
            quarantine_dir=quarantine_dir,
            progress_jsonl=progress_jsonl,
            prosody_max_pause_s=prosody.max_pause_s,
        )

        if not t_res.ok or t_res.selected_take is None or not t_res.output_path:
            summary.quarantined += 1
            continue

        staged_samples, staged_sr = read_wav_mono_f32(Path(t_res.output_path))
        cue = infer_physical_cue(
            sid=line.sid,
            speaker_id=line.speaker_id,
            quest_group=line.quest_group,
            en_text=line.en_text,
            tags=line.tags,
        )
        words_alignment = backends.align_words_fn(staged_samples, staged_sr)
        final_wav = master_dir / f"{line.sid}_{line.speaker_id}.wav"

        use_glottis = bool(
            enable_glottis_post
            and cue.requires_glottis_post
            and bundle.glottis_profile
            and Path(bundle.glottis_profile).exists()
        )
        manifest = master_and_export(
            line_id=line.sid,
            speaker_id=line.speaker_id,
            samples=staged_samples,
            sr=staged_sr,
            out_wav=final_wav,
            recipe_hash=t_res.selected_take.recipe_hash,
            qc_score=t_res.selected_take.score,
            config=config,
            glottis_profile=bundle.glottis_profile if use_glottis else None,
            constriction=cue.constriction,
            respirator=cue.respirator,
            apply_glottis_post=use_glottis,
            lipsync_phonemes=words_alignment,
        )
        summary.approved += 1
        summary.manifests.append(manifest)

        review_entries_by_speaker.setdefault(line.speaker_id, {})[line.sid] = {
            "wav": str(final_wav),
            "qc_score": manifest.qc_score,
            "lufs": manifest.integrated_lufs,
            "true_peak_dbtp": manifest.true_peak_dbtp,
            "duration_s": manifest.duration_s,
            "recipe_hash": manifest.recipe_hash,
            "delivery": prosody.inferred_delivery,
            "respirator": cue.respirator,
            "constriction": cue.constriction,
        }

    if reviews_dir is not None:
        reviews_dir.mkdir(parents=True, exist_ok=True)
        now_iso = dt.datetime.now(dt.timezone.utc).isoformat()
        for spk_id, lines_map in sorted(review_entries_by_speaker.items()):
            rev_path = reviews_dir / f"{spk_id}.pilot.json"
            payload = {
                "speaker_id": spk_id,
                "notes": (
                    f"Parallel Hybrid Neural-Physics pilot takes ({config.tts_backbone} + "
                    f"{config.vc_backbone} + glottis post). Never replaces Good / Spoken VotZ banks."
                ),
                "updated": now_iso,
                "lines": lines_map,
            }
            rev_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
            summary.review_files.append(rev_path)

    return summary


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Voices of the Zone — Hybrid Neural-Physics Offline Voice Pipeline CLI"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ing = sub.add_parser("ingest", help="Ingest raw Ukrainian WAVs into a CharacterBundle")
    p_ing.add_argument("--speaker-id", required=True, help="Canonical speaker_id (e.g. pc, boroda)")
    p_ing.add_argument("--display-name", required=True, help="Character display name (e.g. Skif)")
    p_ing.add_argument("--wav-dir", required=True, help="Directory of raw Ukrainian WAV clips")
    p_ing.add_argument("--out-dir", default="characters", help="Output bundles root directory")
    p_ing.add_argument("--accent-strategy", choices=["direct_anchor", "donor_vc"], default="donor_vc")
    p_ing.add_argument("--accent-donor-id", default="uk_en_male_gritty_01")
    p_ing.add_argument("--glottis-bin", default=None, help="Optional path to glottis CLI binary")
    p_ing.add_argument("--device", default="cuda", help="Inference device (cuda or cpu)")
    p_ing.add_argument("--dry-run", action="store_true", help="Use deterministic CPU dry-run embedder")

    p_ren = sub.add_parser("render", help="Render pilot/batch lines from voice_inventory.csv")
    p_ren.add_argument("--inventory", required=True, help="Path to voice_inventory.csv")
    p_ren.add_argument("--bundles-dir", default="characters", help="Root directory containing <id>/bundle.json")
    p_ren.add_argument("--out-dir", default="pilot_out", help="Output directory for WAVs, manifests, quarantine")
    p_ren.add_argument("--reviews-dir", default="reviews", help="Directory for parallel <id>.pilot.json files")
    p_ren.add_argument("--speakers", nargs="*", default=None, help="Filter speaker_ids (e.g. pc boroda professor_german)")
    p_ren.add_argument("--limit", type=int, default=20, help="Max lines per speaker (0 = unlimited)")
    p_ren.add_argument("--tts-backbone", default="voxcpm2", choices=["voxcpm2", "qwen3_tts", "orpheus_tts"])
    p_ren.add_argument("--vc-backbone", default="seed_vc", choices=["seed_vc"])
    p_ren.add_argument("--donor-map-json", default=None, help="JSON mapping donor_id -> accented EN donor WAV")
    p_ren.add_argument("--glottis-bin", default="glottis", help="Path to glottis CLI binary")
    p_ren.add_argument("--enable-glottis-post", action="store_true", help="Enable voiced-only glottis post-pass")
    p_ren.add_argument("--device", default="cuda", help="Inference device (cuda or cpu)")
    p_ren.add_argument("--seed", type=int, default=42, help="Base deterministic seed")
    p_ren.add_argument("--dry-run", action="store_true", help="Run full pipeline with synthetic CPU backends")

    p_aud = sub.add_parser("quarantine-audit", help="Audit progress.jsonl for silent missing-word rows")
    p_aud.add_argument("progress_jsonl", help="Path to progress.jsonl")
    p_aud.add_argument("--quarantine-dir", default="quarantine", help="Quarantine output directory")
    p_aud.add_argument("--apply", action="store_true", help="Move WAVs and rewrite progress.jsonl")

    args = parser.parse_args(argv)

    if args.command == "quarantine-audit":
        rep = audit_progress_jsonl(
            args.progress_jsonl,
            quarantine_dir=args.quarantine_dir,
            rewrite_progress=args.apply,
            dry_run=not args.apply,
        )
        mode = "APPLIED" if args.apply else "DRY-RUN"
        print(f"[{mode}] total={rep.total_rows} flagged_ok_rows={rep.flagged_ok_rows}")
        for spk, cnt in rep.by_speaker.items():
            print(f"  {spk}: {cnt}")
        return 0

    if args.command == "ingest":
        cfg = PipelineConfig()
        suite = build_dry_run_backends(cfg) if args.dry_run else build_production_backends(cfg, device=args.device)
        wavs = sorted(Path(args.wav_dir).glob("*.wav"))
        spk = normalize_speaker_id(args.speaker_id)
        bundle, rejected = ingest_character_bundle(
            speaker_id=spk,
            display_name=args.display_name,
            input_wavs=wavs,
            output_dir=Path(args.out_dir),
            embed_fn=suite.embed_fn,
            clean_fn=suite.clean_fn,
            accent_strategy=args.accent_strategy,
            accent_donor_id=args.accent_donor_id if args.accent_strategy == "donor_vc" else None,
            glottis_bin=args.glottis_bin,
        )
        print(
            f"Ingested {bundle.speaker_id} ({bundle.display_name}): "
            f"calm={len(bundle.delivery_anchors.calm)} urgent={len(bundle.delivery_anchors.urgent)} "
            f"outliers_rejected={len(rejected)}"
        )
        return 0

    if args.command == "render":
        cfg = PipelineConfig(
            tts_backbone=args.tts_backbone,
            vc_backbone=args.vc_backbone,
            glottis_bin=args.glottis_bin,
        )
        suite = build_dry_run_backends(cfg) if args.dry_run else build_production_backends(cfg, device=args.device)
        donors: Dict[str, str] = {}
        if args.donor_map_json:
            donors = json.loads(Path(args.donor_map_json).read_text(encoding="utf-8"))

        limit = args.limit if args.limit and args.limit > 0 else None
        lines = load_inventory_csv(
            args.inventory,
            speakers=args.speakers,
            only_synthesize_english=False,
            limit_per_speaker=limit,
        )
        summary = run_pilot_batch(
            inventory_lines=lines,
            bundles_dir=Path(args.bundles_dir),
            output_dir=Path(args.out_dir),
            config=cfg,
            backends=suite,
            donor_anchors=donors,
            reviews_dir=Path(args.reviews_dir) if args.reviews_dir else None,
            enable_glottis_post=args.enable_glottis_post,
            base_seed=args.seed,
        )
        print(
            f"Batch complete: total={summary.total_lines} approved={summary.approved} "
            f"quarantined={summary.quarantined} kept_ukrainian={summary.kept_ukrainian_fx}"
        )
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
