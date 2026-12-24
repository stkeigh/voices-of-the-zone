# Hybrid Neural-Physics Voice Pipeline — Implementation Specification (v1.1)

**Target Repositories:** `SamKeightley/glottis` (Rust) & `SamKeightley/Voices-Of-The-Zone` (Python)
**Scope:** Offline 48 kHz / 24-bit `.wav` generation for S.T.A.L.K.E.R. 2 English dubbing (`Voices of the Zone`), preserving Ukrainian actor identity, Zone/Ukrainian-family accent, and natural acting with minimal iteration.

## Core Invariants
1. **No vocoder sheen, no second-actor leakage:** Neural backbones handle human coarticulation and acting; `glottis --post-wav` applies voiced-only physical constriction and respirator acoustics without re-synthesizing consonants.
2. **Commercial-safe weights only:** Only Apache 2.0 / MIT models (`voxcpm2`, `qwen3_tts`, `orpheus_tts`, `seed_vc`, `DeepFilterNet`, `Silero VAD`, `SpeechBrain ECAPA-TDNN`, `faster-whisper`) are permitted. Restricted weights (`f5_tts`, `xtts_v2`, `fish_s2_pro`) are blocked at configuration and runtime.
3. **Combat & vocal FX remain Ukrainian:** Pain, effort, death, hit reacts, coughs, laughs, non-speech, and any `voice_inventory.csv` row with `action != synthesize_english` bypass English TTS.
4. **Hard-fail QC gate:** Lines failing content-word, speaker-similarity, cadence, or signal-hygiene gates after 4 takes are logged with `"ok": false` and routed to `quarantine/<speaker_id>/`—never `spoken_all/`.

## Modules Included
- `pipeline/config.py` — Commercial-safe allowlist enforcement and combat FX guard.
- `pipeline/bundle.py` — Model-agnostic `CharacterBundle` schema (`bundle.json`).
- `pipeline/ingest_character.py` — Automated cleanup hook, medoid-seeded ECAPA-TDNN outlier rejection, delivery anchor clustering, and `glottis --clone` integration (auto-probing `--source-lang uk`).
- `pipeline/sid_resolver.py` — Fixes composite/non-numeric SID parsing (`VO_EN_E01_Intro_HERMANN_FR2926_professor_german.wav` -> `VO_EN_E01_Intro_HERMANN_FR2926`), normalizes speaker aliases (`german` -> `professor_german`, `sustyj` -> `sustryj`), loads `voice_inventory.csv`, and infers physical cues (`gp5`/`seva` respirators, injury constriction).
- `pipeline/backends/` — Lazy-loaded production GPU/CPU adapters (`audio_cleanup.py`, `embeddings_asr.py`, `tts_backbones.py`, `vc_backbones.py`) plus deterministic CPU `--dry-run` suite.
- `pipeline/audit_quarantine.py` — Audits `progress.jsonl` for silent `ok: true` missing-word rows and quarantines them.
- `pipeline/qc_gatekeeper.py` — 4-take QC tournament (Whisper WER, ECAPA cosine similarity, lip-sync duration ratio, signal hygiene, SHA-256 recipe hash).
- `pipeline/render_hybrid.py` — Path A (`direct_anchor`), Path B (Ukrainian-accented donor + `seed_vc`), hero scratch-track VC, and `glottis --extract-prosody` transfer.
- `pipeline/master_export.py` — `glottis --post-stdin/--post-stdout` piping, ITU-R BS.1770-4 K-weighted `-23.0 LUFS` / `-1.0 dBTP` mastering, 48 kHz / 24-bit mono WAV with iXML recipe hash, and companion `<line_id>.json` word/phoneme alignment manifest.
- `pipeline/run_pilot.py` — End-to-end CLI (`ingest`, `render`, `quarantine-audit`) writing parallel `reviews/<speaker_id>.pilot.json` for listen-site comparison without touching shipped `zzzzz_` packs.

## Quickstart Commands

### 1. Audit Legacy `progress.jsonl` (Dry-Run & Apply)
```bash
python -m pipeline.run_pilot quarantine-audit D:\Stalker2_VoiceMod_Work\v5_cosyvoice\spoken_all\progress.jsonl
# Add --apply --quarantine-dir D:\Stalker2_VoiceMod_Work\v5_cosyvoice\quarantine to move the 853 broken takes
```

### 2. Ingest Pilot Cast (`pc`, `boroda`, `professor_german`)
```bash
python -m pipeline.run_pilot ingest \
  --speaker-id pc \
  --display-name "Skif" \
  --wav-dir D:\Stalker2_VoiceMod_Work\uk_raw\pc \
  --out-dir characters \
  --accent-strategy donor_vc \
  --accent-donor-id uk_en_male_gritty_01 \
  --glottis-bin D:\glottis\target\release\glottis-cli.exe
```

### 3. Render 20-Line Pilot Batch & Emit Listen-Site Review JSON
```bash
python -m pipeline.run_pilot render \
  --inventory D:\Stalker2_VoiceMod_Work\v5_cosyvoice\voice_inventory.csv \
  --bundles-dir characters \
  --out-dir D:\Stalker2_VoiceMod_Work\pilot_hybrid \
  --reviews-dir reviews \
  --speakers pc boroda professor_german \
  --limit 20 \
  --tts-backbone voxcpm2 \
  --donor-map-json characters/donors.json \
  --glottis-bin D:\glottis\target\release\glottis-cli.exe \
  --enable-glottis-post
```
*(Add `--dry-run` to smoke-test the full CSV -> QC -> 24-bit WAV + iXML + manifest flow on CPU without loading GPU weights.)*
