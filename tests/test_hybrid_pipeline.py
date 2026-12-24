"""Unit and integration tests for the Voices of the Zone hybrid neural-physics pipeline."""

from __future__ import annotations

import json
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

from pipeline.audit_quarantine import audit_progress_jsonl
from pipeline.bundle import CharacterBundle, DeliveryAnchors, QCThresholds
from pipeline.config import (
    LicenseViolationError,
    PipelineConfig,
    validate_model_license,
)
from pipeline.ingest_character import ingest_character_bundle
from pipeline.master_export import master_and_export
from pipeline.qc_gatekeeper import run_qc_tournament
from pipeline.render_hybrid import HybridRenderEngine, LineProsody


def _make_sine(freq_hz: float, dur_s: float, sr: int = 48_000, amp: float = 0.25) -> np.ndarray:
    t = np.arange(int(sr * dur_s), dtype=np.float32) / float(sr)
    return (amp * np.sin(2.0 * np.pi * freq_hz * t)).astype(np.float32)


def _write_pcm16_wav(path: Path, samples: np.ndarray, sr: int = 48_000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


class TestHybridPipeline(unittest.TestCase):
    def test_audit_quarantine_flags_and_moves_silent_failures(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            spoken_dir = tmp_path / "spoken_all"
            bad_wav = spoken_dir / "3761_pc.wav"
            good_wav = spoken_dir / "3762_pc.wav"
            _write_pcm16_wav(bad_wav, _make_sine(220.0, 1.0))
            _write_pcm16_wav(good_wav, _make_sine(220.0, 1.0))

            progress = tmp_path / "progress.jsonl"
            rows = [
                {"line_id": "3761", "speaker_id": "pc", "ok": True, "error": "missing words after retry", "wav": str(bad_wav)},
                {"line_id": "3762", "speaker_id": "pc", "ok": True, "error": None, "wav": str(good_wav)},
            ]
            progress.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

            dry = audit_progress_jsonl(progress, quarantine_dir=tmp_path / "quarantine", dry_run=True)
            self.assertEqual(dry.flagged_ok_rows, 1)
            self.assertEqual(dry.by_speaker, {"pc": 1})
            self.assertTrue(bad_wav.exists())

            applied = audit_progress_jsonl(
                progress,
                quarantine_dir=tmp_path / "quarantine",
                rewrite_progress=True,
                dry_run=False,
            )
            self.assertEqual(applied.flagged_ok_rows, 1)
            self.assertFalse(bad_wav.exists())
            self.assertTrue((tmp_path / "quarantine" / "pc" / "3761_pc.wav").exists())

            rewritten = [json.loads(l) for l in progress.read_text(encoding="utf-8").splitlines() if l.strip()]
            self.assertIs(rewritten[0]["ok"], False)
            self.assertEqual(rewritten[0]["status"], "quarantined")
            self.assertIs(rewritten[1]["ok"], True)

    def test_ingest_rejects_foreign_speaker_outlier(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            raw_dir = tmp_path / "raw_pc"
            wavs = []
            for name in ("pc_calm_01.wav", "pc_calm_02.wav", "pc_urgent_01.wav", "foreign_leak_01.wav", "pc_pain_hit.wav"):
                p = raw_dir / name
                amp = 0.40 if "urgent" in name else 0.15
                _write_pcm16_wav(p, _make_sine(180.0, 5.0, amp=amp))
                wavs.append(p)

            call_idx = {"i": 0}
            ordered_names = ["pc_calm_01", "pc_calm_02", "pc_urgent_01", "foreign_leak_01"]

            def fake_embed(samples: np.ndarray, sr: int) -> np.ndarray:
                idx = call_idx["i"]
                call_idx["i"] += 1
                if ordered_names[idx].startswith("foreign"):
                    return np.array([0.0, 1.0, 0.0, 0.0], dtype=np.float32)
                return np.array([1.0, 0.02 * idx, 0.0, 0.0], dtype=np.float32)

            bundle, rejected = ingest_character_bundle(
                speaker_id="pc",
                display_name="Skif",
                input_wavs=wavs,
                output_dir=tmp_path / "characters",
                embed_fn=fake_embed,
            )
            self.assertEqual(bundle.speaker_id, "pc")
            self.assertEqual(len(rejected), 1)
            self.assertEqual(rejected[0].name, "foreign_leak_01.wav")
            self.assertTrue((tmp_path / "characters" / "pc" / "bundle.json").exists())
            self.assertTrue((tmp_path / "characters" / "pc" / "ecapa_centroid.npy").exists())
            self.assertEqual(call_idx["i"], 4)

    def test_license_allowlist_blocks_noncommercial_models(self) -> None:
        self.assertEqual(validate_model_license("voxcpm2", role="tts"), "voxcpm2")
        self.assertEqual(validate_model_license("qwen3_tts", role="tts"), "qwen3_tts")
        self.assertEqual(validate_model_license("seed_vc", role="vc"), "seed_vc")
        for bad in ("f5_tts", "xtts_v2", "fish_s2_pro", "unknown_model"):
            with self.assertRaises(LicenseViolationError):
                validate_model_license(bad)

    def test_hybrid_render_donor_vc_and_combat_fx_bypass(self) -> None:
        cfg = PipelineConfig(tts_backbone="voxcpm2", vc_backbone="seed_vc")
        bundle = CharacterBundle(
            speaker_id="pc",
            display_name="Skif",
            accent_strategy="donor_vc",
            accent_donor_id="uk_en_male_01",
            delivery_anchors=DeliveryAnchors(calm=["pc_calm.wav"], urgent=["pc_urgent.wav"]),
        )
        calls = []

        def fake_tts(backbone, text, anchor, seed, prosody):
            calls.append(("tts", backbone, anchor))
            return _make_sine(200.0, 2.0), 48_000

        def fake_vc(audio, sr, target_anchor, seed):
            calls.append(("vc", target_anchor))
            return audio * 0.9, sr

        engine = HybridRenderEngine(
            cfg,
            tts_fn=fake_tts,
            vc_fn=fake_vc,
            donor_anchors={"uk_en_male_01": "donor_uk_en.wav"},
        )

        fx = engine.render_line(line_id="pc_combat_pain_01", english_text="[groan]", bundle=bundle, seed=1)
        self.assertEqual(fx.mode, "bypass_uk_fx")
        self.assertEqual(calls, [])

        res = engine.render_line(
            line_id="3761",
            english_text="The Zone is quiet tonight.",
            bundle=bundle,
            seed=42,
            prosody=LineProsody(duration_s=2.0, inferred_delivery="urgent"),
        )
        self.assertEqual(res.mode, "donor_vc")
        self.assertEqual(calls, [("tts", "voxcpm2", "donor_uk_en.wav"), ("vc", "pc_urgent.wav")])

    def test_qc_tournament_quarantines_on_missing_words_and_never_writes_spoken(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cfg = PipelineConfig()
            bundle = CharacterBundle(
                speaker_id="pc",
                display_name="Skif",
                accent_strategy="direct_anchor",
                delivery_anchors=DeliveryAnchors(calm=["pc_calm.wav"]),
                qc_thresholds=QCThresholds(min_speaker_cosine=0.72),
            )
            centroid = np.array([1.0, 0.0, 0.0], dtype=np.float32)
            spoken = tmp_path / "spoken_all"
            quarantine = tmp_path / "quarantine"
            progress = tmp_path / "progress.jsonl"

            result = run_qc_tournament(
                line_id="9001",
                expected_text="Move toward Zalissya now.",
                target_duration_s=2.0,
                bundle=bundle,
                speaker_centroid=centroid,
                config=cfg,
                base_seed=100,
                synthesize_fn=lambda seed: (_make_sine(210.0, 2.0), 48_000),
                transcribe_fn=lambda s, sr: "Move now.",
                embed_fn=lambda s, sr: centroid,
                save_wav_fn=lambda p, s, sr: _write_pcm16_wav(p, s, sr),
                spoken_dir=spoken,
                quarantine_dir=quarantine,
                progress_jsonl=progress,
            )
            self.assertIs(result.ok, False)
            self.assertEqual(result.status, "quarantined")
            self.assertEqual(len(result.attempts), 4)
            self.assertFalse((spoken / "pc" / "9001.wav").exists())
            self.assertTrue((quarantine / "pc" / "9001.wav").exists())
            row = json.loads(progress.read_text(encoding="utf-8").strip())
            self.assertIs(row["ok"], False)
            self.assertEqual(row["status"], "quarantined")

    def test_qc_tournament_early_exits_on_high_score(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cfg = PipelineConfig()
            bundle = CharacterBundle(
                speaker_id="pc",
                display_name="Skif",
                accent_strategy="direct_anchor",
                delivery_anchors=DeliveryAnchors(calm=["pc_calm.wav"]),
            )
            centroid = np.array([1.0, 0.0, 0.0], dtype=np.float32)
            result = run_qc_tournament(
                line_id="9002",
                expected_text="Move toward Zalissya now.",
                target_duration_s=2.0,
                bundle=bundle,
                speaker_centroid=centroid,
                config=cfg,
                base_seed=100,
                synthesize_fn=lambda seed: (_make_sine(210.0, 2.0), 48_000),
                transcribe_fn=lambda s, sr: "Move toward Zalissya now",
                embed_fn=lambda s, sr: centroid,
                save_wav_fn=lambda p, s, sr: _write_pcm16_wav(p, s, sr),
                spoken_dir=tmp_path / "spoken_all",
                quarantine_dir=tmp_path / "quarantine",
                progress_jsonl=tmp_path / "progress.jsonl",
            )
            self.assertIs(result.ok, True)
            self.assertEqual(len(result.attempts), 1)
            self.assertTrue((tmp_path / "spoken_all" / "pc" / "9002.wav").exists())

    def test_master_export_lufs_24bit_and_ixml(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cfg = PipelineConfig()
            raw = _make_sine(440.0, 1.5, sr=48_000, amp=0.05)
            out_wav = tmp_path / "export" / "3761.wav"

            manifest = master_and_export(
                line_id="3761",
                speaker_id="pc",
                samples=raw,
                sr=48_000,
                out_wav=out_wav,
                recipe_hash="abc123deadbeef",
                qc_score=0.96,
                config=cfg,
                respirator="none",
                constriction=0.0,
            )
            self.assertTrue(out_wav.exists())
            self.assertTrue(out_wav.with_suffix(".json").exists())
            self.assertLessEqual(abs(manifest.integrated_lufs - (-23.0)), 0.6)
            self.assertLessEqual(manifest.true_peak_dbtp, -0.95)
            self.assertEqual(manifest.sample_rate, 48_000)
            self.assertEqual(manifest.bit_depth, 24)

            raw_bytes = out_wav.read_bytes()
            self.assertIn(b"iXML", raw_bytes)
            self.assertIn(b"abc123deadbeef", raw_bytes)


if __name__ == "__main__":
    unittest.main()
