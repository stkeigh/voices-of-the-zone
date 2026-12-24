# Hybrid Neural-Physics Voice Pipeline — Implementation Specification (v1.0)

**Target Repositories:** `SamKeightley/glottis` (Rust) & `SamKeightley/Voices-Of-The-Zone` (Python)
**Scope:** Offline 48 kHz / 24-bit `.wav` generation for S.T.A.L.K.E.R. 2 English dubbing (`Voices of the Zone`), preserving Ukrainian actor identity, Zone/Ukrainian-family accent, and natural acting with minimal iteration.

## Core Invariants
1. **No vocoder sheen, no second-actor leakage:** Neural backbones handle human coarticulation and acting; `glottis --post-wav` applies voiced-only physical constriction and respirator acoustics without re-synthesizing consonants.
2. **Commercial-safe weights only:** Only Apache 2.0 / MIT models (`voxcpm2`, `qwen3_tts`, `orpheus_tts`, `seed_vc`) are permitted. Restricted weights (`f5_tts`, `xtts_v2`, `fish_s2_pro`) are blocked.
3. **Combat & vocal FX remain Ukrainian:** Pain, effort, death, hit reacts, coughs, laughs, and non-speech bypass English TTS.
4. **Hard-fail QC gate:** Lines failing content-word, speaker-similarity, cadence, or signal-hygiene gates after 4 takes are logged with `"ok": false` and routed to `quarantine/<speaker_id>/`—never `spoken_all/`.

## Modules Included
- `pipeline/config.py` — Commercial-safe allowlist enforcement and combat FX guard.
- `pipeline/bundle.py` — Model-agnostic `CharacterBundle` schema (`bundle.json`).
- `pipeline/ingest_character.py` — Automated cleanup hook, ECAPA-TDNN outlier rejection, delivery anchor clustering, and `glottis --clone --source-lang uk` integration.
- `pipeline/audit_quarantine.py` — Audits `progress.jsonl` for silent `ok: true` missing-word rows and quarantines them.
- `pipeline/qc_gatekeeper.py` — 4-take QC tournament (Whisper WER, ECAPA cosine similarity, lip-sync duration ratio, signal hygiene, SHA-256 recipe hash).
- `pipeline/render_hybrid.py` — Path A (direct accented anchor), Path B (Ukrainian-accented donor + `seed_vc`), hero scratch-track VC, and `glottis --extract-prosody` transfer.
- `pipeline/master_export.py` — `glottis --post-stdin/--post-stdout` piping, ITU-R BS.1770-4 K-weighted `-23.0 LUFS` / `-1.0 dBTP` mastering, 48 kHz / 24-bit mono WAV with iXML recipe hash, and companion `<line_id>.json` lipsync manifest.
- `tests/test_hybrid_pipeline.py` — Unit and integration test suite (`python -m unittest` / `pytest`).
