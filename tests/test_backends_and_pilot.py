"""Tests for SID resolution, speaker aliases, physical line cues, backends, and pilot CLI runner."""

from __future__ import annotations

import csv
import json
import stat
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

from pipeline.backends import build_dry_run_backends, resample_audio_antialiased
from pipeline.config import LicenseViolationError, PipelineConfig
from pipeline.ingest_character import glottis_supports_source_lang
from pipeline.render_hybrid import LineProsody
from pipeline.run_pilot import main as pilot_cli_main
from pipeline.sid_resolver import (
    infer_physical_cue,
    load_inventory_csv,
    normalize_speaker_id,
    resolve_sid_from_stem,
)


def _write_pcm16_wav(path: Path, dur_s: float = 5.0, sr: int = 48_000, amp: float = 0.22) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    t = np.arange(int(sr * dur_s), dtype=np.float32) / float(sr)
    samples = amp * np.sin(2.0 * np.pi * 145.0 * t)
    pcm = np.clip(samples * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


class TestBackendsAndPilotRunner(unittest.TestCase):
    def test_sid_resolver_preserves_vo_and_composite_sids(self) -> None:
        known = {"pc", "boroda", "professor_german", "gen_army"}
        self.assertEqual(
            resolve_sid_from_stem("VO_EN_E01_Intro_HERMANN_FR2926_professor_german", known),
            "VO_EN_E01_Intro_HERMANN_FR2926",
        )
        self.assertEqual(
            resolve_sid_from_stem("54186_6441_gen_army_84696441", known),
            "54186_6441",
        )
        self.assertEqual(
            resolve_sid_from_stem("3761_pc_anchor_plus", known),
            "3761",
        )
        self.assertEqual(
            resolve_sid_from_stem("9912_boroda", known),
            "9912",
        )

    def test_speaker_aliases_and_inventory_csv_filtering(self) -> None:
        self.assertEqual(normalize_speaker_id("german"), "professor_german")
        self.assertEqual(normalize_speaker_id("sustyj"), "sustryj")
        self.assertEqual(normalize_speaker_id("pc"), "pc")

        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "voice_inventory.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(
                    fh,
                    fieldnames=["sid", "speaker_id", "action", "en_text", "quest_group", "duration_s"],
                )
                writer.writeheader()
                writer.writerow({
                    "sid": "VO_EN_E01_Intro_HERMANN_FR2926",
                    "speaker_id": "german",
                    "action": "synthesize_english",
                    "en_text": "Scanner readings are off the scale.",
                    "quest_group": "VO_E01_MQ01",
                    "duration_s": "2.4",
                })
                writer.writerow({
                    "sid": "3770",
                    "speaker_id": "pc",
                    "action": "keep_ukrainian",
                    "en_text": "[pain grunt]",
                    "quest_group": "VO_Combat",
                    "duration_s": "0.8",
                })
                writer.writerow({
                    "sid": "3771",
                    "speaker_id": "pc",
                    "action": "synthesize_english",
                    "en_text": "Stay behind me near Zalissya.",
                    "quest_group": "VO_Zalesie_Hub",
                    "duration_s": "2.1",
                })

            hermann_only = load_inventory_csv(
                csv_path, speakers=["professor_german"], only_synthesize_english=True
            )
            self.assertEqual(len(hermann_only), 1)
            self.assertEqual(hermann_only[0].speaker_id, "professor_german")
            self.assertEqual(hermann_only[0].raw_speaker_id, "german")

            synth_only = load_inventory_csv(csv_path, only_synthesize_english=True)
            self.assertEqual([x.sid for x in synth_only], ["VO_EN_E01_Intro_HERMANN_FR2926", "3771"])

    def test_physical_cue_inference_respirator_and_injury(self) -> None:
        seva = infer_physical_cue(
            sid="1024",
            speaker_id="pc",
            quest_group="VO_X18_Psi_Field",
            en_text="Filters are holding for now.",
        )
        self.assertEqual(seva.respirator, "seva")
        self.assertTrue(seva.requires_glottis_post)

        dying = infer_physical_cue(
            sid="8801",
            speaker_id="duh",
            quest_group="VO_E12_MQ01",
            en_text="Take the key before they come back.",
        )
        self.assertGreaterEqual(dying.constriction, 0.5)
        self.assertEqual(dying.biometrics, "clenched_grit")

    def test_glottis_source_lang_capability_probe(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            old_bin = tmp_path / "glottis_old.sh"
            old_bin.write_text("#!/bin/sh\necho 'Usage: glottis --clone <in.wav>'\n", encoding="utf-8")
            old_bin.chmod(old_bin.stat().st_mode | stat.S_IEXEC)

            new_bin = tmp_path / "glottis_new.sh"
            new_bin.write_text("#!/bin/sh\necho 'Usage: glottis --clone <in.wav> --source-lang <uk>'\n", encoding="utf-8")
            new_bin.chmod(new_bin.stat().st_mode | stat.S_IEXEC)

            self.assertFalse(glottis_supports_source_lang(str(old_bin)))
            self.assertTrue(glottis_supports_source_lang(str(new_bin)))

    def test_antialiased_resampler_and_license_guard(self) -> None:
        t = np.arange(24_000, dtype=np.float32) / 24_000.0
        sig = 0.4 * np.sin(2.0 * np.pi * 440.0 * t)
        up = resample_audio_antialiased(sig, 24_000, 48_000)
        self.assertEqual(len(up), 48_000)
        self.assertTrue(np.all(np.isfinite(up)))

        cfg = PipelineConfig(tts_backbone="qwen3_tts", vc_backbone="seed_vc")
        suite = build_dry_run_backends(cfg)
        with self.assertRaises(LicenseViolationError):
            suite.tts_fn("f5_tts", "Hello.", "anchor.wav", 1, LineProsody())

    def test_end_to_end_pilot_cli_ingest_and_render(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            raw_pc = tmp_path / "raw_uk" / "pc"
            _write_pcm16_wav(raw_pc / "pc_01.wav", dur_s=5.5, amp=0.20)
            _write_pcm16_wav(raw_pc / "pc_02.wav", dur_s=6.2, amp=0.35)

            donor_wav = tmp_path / "donors" / "uk_en_male_gritty_01.wav"
            _write_pcm16_wav(donor_wav, dur_s=6.0, amp=0.25)
            donor_json = tmp_path / "donors.json"
            donor_json.write_text(
                json.dumps({"uk_en_male_gritty_01": str(donor_wav)}), encoding="utf-8"
            )

            bundles_dir = tmp_path / "characters"
            rc_ing = pilot_cli_main([
                "ingest",
                "--speaker-id", "pc",
                "--display-name", "Skif",
                "--wav-dir", str(raw_pc),
                "--out-dir", str(bundles_dir),
                "--accent-strategy", "donor_vc",
                "--accent-donor-id", "uk_en_male_gritty_01",
                "--dry-run",
            ])
            self.assertEqual(rc_ing, 0)
            self.assertTrue((bundles_dir / "pc" / "bundle.json").exists())

            inv_csv = tmp_path / "voice_inventory.csv"
            with inv_csv.open("w", encoding="utf-8", newline="") as fh:
                writer = csv.DictWriter(
                    fh,
                    fieldnames=["sid", "speaker_id", "action", "en_text", "quest_group", "duration_s"],
                )
                writer.writeheader()
                writer.writerow({
                    "sid": "3761",
                    "speaker_id": "pc",
                    "action": "synthesize_english",
                    "en_text": "The Zone is quiet near Zalissya tonight.",
                    "quest_group": "VO_Zalesie_Hub",
                    "duration_s": "2.6",
                })
                writer.writerow({
                    "sid": "3762_pain",
                    "speaker_id": "pc",
                    "action": "keep_ukrainian",
                    "en_text": "[pain grunt]",
                    "quest_group": "VO_Combat",
                    "duration_s": "0.7",
                })

            out_dir = tmp_path / "pilot_out"
            reviews_dir = tmp_path / "reviews"
            rc_ren = pilot_cli_main([
                "render",
                "--inventory", str(inv_csv),
                "--bundles-dir", str(bundles_dir),
                "--out-dir", str(out_dir),
                "--reviews-dir", str(reviews_dir),
                "--speakers", "pc",
                "--donor-map-json", str(donor_json),
                "--tts-backbone", "voxcpm2",
                "--dry-run",
            ])
            self.assertEqual(rc_ren, 0)

            exported_wav = out_dir / "pilot_spoken" / "3761_pc.wav"
            exported_manifest = out_dir / "pilot_spoken" / "3761_pc.json"
            pilot_review = reviews_dir / "pc.pilot.json"

            self.assertTrue(exported_wav.exists())
            self.assertTrue(exported_manifest.exists())
            self.assertTrue(pilot_review.exists())
            self.assertIn(b"iXML", exported_wav.read_bytes())

            manifest_data = json.loads(exported_manifest.read_text(encoding="utf-8"))
            self.assertEqual(manifest_data["sample_rate"], 48_000)
            self.assertEqual(manifest_data["bit_depth"], 24)
            self.assertLessEqual(abs(manifest_data["integrated_lufs"] - (-23.0)), 0.7)
            self.assertGreater(len(manifest_data["lipsync_phonemes"]), 0)

            rev_data = json.loads(pilot_review.read_text(encoding="utf-8"))
            self.assertIn("3761", rev_data["lines"])
            self.assertNotIn("3762_pain", rev_data["lines"])


if __name__ == "__main__":
    unittest.main()
