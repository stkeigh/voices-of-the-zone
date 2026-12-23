# Voice pipeline code review

Deep read of the S.T.A.L.K.E.R. 2 voice-mod Python under `D:\Stalker2_VoiceMod_Work\v5_cosyvoice\*.py` and `D:\Stalker2_VoiceMod_Work\v5_cosyvoice\lipsync\*.py`. Virtualenvs, model weights, and `third_party` were ignored. Production code, game files, and audio were left unchanged.

Review date: 2026-12-24. Facts below come from the scripts, inventory CSV, queue, spoken banks, listen-site output, and installed `~mods` names as they sit on disk.

## What must stay unchanged

These constraints are production policy. Pipeline work has to preserve them.

1. **Vanilla GOG paks stay untouched.** Packers read `pakchunk10` / `pakchunk20` / `pakchunk37` under `D:\Program Files (x86)\GOG Galaxy\Games\STALKER2\Stalker2\Content\Paks` and write override containers into `dist\` and `~mods\`. Vanilla `pakchunk*` files are extract-only inputs.
2. **Combat and vocal FX stay Ukrainian.** Pain, effort, death, hit reacts, coughs, laughs, and true non-speech keep the Ukrainian actor recording. English TTS must not invent those sounds. Spoken English play still needs those Ukrainian clips in the English slot, otherwise the English-language game keeps vanilla English combat audio.
3. **The listen site shows only the current approved Skif, Beard, and Hermann voices.** Published speakers are `pc`, `boroda`, and `professor_german` (Hermann’s gameplay id `german` is merged onto Hermann’s page). Older Chatterbox, CosyVoice, experimental, and proof takes stay off the public pages.

Approved banks currently on disk:

| Character | Approved method | Bank on disk | Installed pack |
|---|---|---|---|
| Skif (`pc`) | Chatterbox Spoken via `speak_all.py` | `spoken_all/{sid}_pc.wav` (1511 files) | `zzzzz_VotZ_Skif_VO_P` |
| Beard (`boroda`) | ElevenLabs `eleven_v4` + C light DSP + 15% speed | `spoken_all/{sid}_boroda.wav` (118 files) | `zzzzz_VotZ_Boroda_VO_P` |
| Hermann (`professor_german` + `german`) | Pavlo `eleven_v4` delivery, Seed-VC onto intro Ukrainian Hermann, wash-clean + loudnorm | `spoken_all/{sid}_professor_german.wav` (109) and `{sid}_german.wav` (18), plus cutscene stems in the Hermann pack | `zzzzz_VotZ_Hermann_VO_P` |

Listen pages currently published: `github_listen/characters/pc.html`, `boroda.html`, `professor_german.html`. Experimental MP3s are absent (`PUBLISH_EXPERIMENTAL = False`).

## What the code actually does now

The live player path is no longer one engine. Three approved recipes write the same `spoken_all` pool. Listen rebuilds and most packers then treat whatever wav is sitting in that pool as the current voice.

```
inventory CSV ──► skip rules
                      │
     ┌────────────────┼────────────────────────┐
     │                │                        │
 speak_all.py    Beard EL v4+C+15%      Hermann EL Pavlo
 Chatterbox      then install copy      then Seed-VC
     │                │                        │
     └────────► spoken_all/*.wav ◄─────────────┘
                      │
          ┌───────────┴────────────┐
          │                        │
   listen rebuild            pack / install
   (3 speakers only)         ~mods zzzzz_ packs
```

Older CosyVoice3 (`synthesize.py` → `v5_cosyvoice/wavs`), takes2/takes3/takes4 probes, Seed-VC Beard sanitise, and Hermann casting proofs still exist as runnable scripts. They write export folders or `wavs/`. Several of them can still copy into `spoken_all` or `wavs/` if someone reruns an installer or a redo helper.

Disk snapshot used for this review:

- Inventory: 26,471 lines; 25,699 marked synthesize; 772 marked keep-Ukrainian.
- Synth queue: 17,982 records. Regions 4–6 without `fresh_en_text` stay unqueued (`queue_summary.json`: 10,684 untranslated).
- `spoken_all`: 4,534 wavs. Skif 1,511; Beard 118; Hermann 109 + 18.
- Skif inventory is 3,092 lines; only 1,995 are in `queue.json`. The missing 1,097 are later quests (`VO_E12_MQ01`, `VO_E14_MQ02`, …) with 1,075 synthesize rows.
- Hermann inventory is 114 + 18; queue holds 43 + 18. Cutscene and some gameplay Hermann lines live outside the generic queue and are handled by the Hermann generator/installer.
- `reviews/pc.json` has an empty `lines` object. Beard and Hermann have no review JSON.

## Script inventory

### Current production path

| Script | Role now |
|---|---|
| `build_voice_inventory.py` | Unions manifests + queue into `spoken_all/voice_inventory.csv` and a local HTML list. Applies skip rules. |
| `speak_all.py` | Resumable Chatterbox batch into `spoken_all`. Skips existing wavs. Keep-UA copies Ukrainian wavs. Rebuilds/pushes the listen site every 25 new lines. |
| `takes4_spoken.py` | Chatterbox runtime used by `speak_all`: lock, batched generate, Whisper, duration analysis. |
| `src/audio_postprocess.py` | 48 kHz post: trim/pad, spectral tilt and RMS match to the line’s Ukrainian wav. |
| `redo_spoken_sids.py` | Force-regenerates listed sids with Chatterbox and overwrites `spoken_all`. |
| `reset_speaker_run.py` | Archives a speaker’s `spoken_all` wavs so the next `speak_all` run can refill them. |
| `fix_keep_uk_originals.py` | Copies Ukrainian originals over `spoken_all` for every queue row the keep rules flag. |
| `_gen_beard_el_v4_full_c.py` | Full Beard ElevenLabs v4 bank + approved C DSP into `exports/beard_elevenlabs_v4_c`. |
| `_install_beard_votz_v4_c_speed115.py` | Speeds that bank 15%, writes `spoken_all`, `wavs`, and listen MP3s. Does not pack the game. |
| `_gen_hermann_b_full.py` | Full Hermann bank: Pavlo EL delivery, Seed-VC to intro UA Hermann, wash-clean, loudnorm. |
| `_install_hermann_b_votz.py` | Copies Hermann bank into `spoken_all`/`wavs`, packs gameplay + intro + radio, deploys `zzzzz_VotZ_Hermann_VO_P`. |
| `pack_spoken_to_game.py` | Packs one speaker from `spoken_all` + `queue.json` into a `zzzzz_` IoStore override. Default `--only-good`. |
| `src/pack_mod.py` | Reads vanilla Zen chunks, patches Wwise payloads, writes a new override container. |
| `build_character_progress.py` | Builds the published listen site for Skif, Beard, Hermann only. |
| `push_listen_page.py` / `watch_push_listen.py` | Rebuild and git-push the private listen repo. |
| `merge_uk_gloss_batches.py` | Builds per-speaker Ukrainian→English gloss JSON for compare text. |

### Parallel, legacy, and probe scripts

| Script | Role now |
|---|---|
| `synthesize.py` | CosyVoice3 batch into `wavs/`. Skips existing wavs. Treats `is_non_verbal` as a hard skip. |
| `listen_server.py` | Local CosyVoice audition on `127.0.0.1:8765`, serving `wavs/`. |
| `download_cosyvoice3.py` | Weight download helper. |
| `takes2_cosy_perf.py`, `takes2_v4_perf.py`, `takes3_chatter_perf.py`, `takes4_spoken.py` | Four-line engine probes. `takes4_spoken.py` is also the live Chatterbox library. |
| `takes_vc_run.py` | Seed-VC of the four Improved Chatterbox lines. |
| `speak_experimental.py`, `speak_skif_anchor.py` | Write only `spoken_all/experimental/`. Listen site currently hides those tracks. |
| `build_listen_html.py` | Older all-speaker `samples.html` builder, including old/improved tracks. `samples.html` is currently absent. |
| `build_glottis_profiles.py` | Concatenates inventory UK/EN lines and clones Glottis profiles. No speak script loads those profiles. |
| Beard EL history | `_gen_beard_el_full.py` (multilingual_v2), `_gen_beard_el_v3_full.py`, `_gen_beard_el_v4_proof.py`, `_beard_v4_identity_proof.py`, `_beard_v4_demod_proof.py`, `_tmp_pace_proof.py`. |
| Beard VC / sanitise | `beard_el_seedvc_tweak.py`, `beard_sanitize_bank.py`. |
| Hermann EL / VC / proofs | `_gen_hermann_el_v4_full.py`, `_hermann_delivery_then_ua.py`, `_hermann_delivery_ua_timbre.py`, `_hermann_one_voice_vc.py`, `_hermann_n_sanitize.py`, `_hermann_d_deecho.py`, `_hermann_fuse_c_i.py`, `_hermann_clone_longest.py`, `_hermann_thicker_ua_*.py`, `_hermann_pavlo_timbre_proof.py`, `_hermann_voice_casting.py`, `_clone_skif_hermann_proof.py`, `_rank_hermann_*.py`, `_analyze_hermann_*.py`, `_count_hermann_*.py`. |
| One-off Skif redos | `_tmp_redo_273_hello.py`, `_tmp_redo_289_clean.py`, `_tmp_redo_clean_starts.py`. These overwrite `spoken_all`. |
| Ops helpers | `_el_quota_check.py`, `_tmp_list_voices.py`, `_tmp_skif_*.py`, `_tmp_idle_check.py`, `_tmp_watch_new_pc.py`, `_tmp_first5_skif.py`, `_tmp_pick_demo_sids.py`, `_tmp_check_preview.py`, `_tmp_write_preview.py`, `_tmp_probe_compare_assets.py`. |

### Lip sync (`v5_cosyvoice/lipsync`)

| Script | Role now |
|---|---|
| `build_index.py` | Pairs extracted EN/UK wavs with native face assets into `train_index.json`. |
| `prep_data.py` / `train_face.py` | HuBERT features + FaceNet training on the game’s own faces. |
| `generate_face.py` | Predicts speech curves/bones from Spoken audio; keeps template blinks/brows. |
| `face_retime.py` / `acl.py` | Warps the Ukrainian face onto English timing and re-encodes ACL. |
| `sync_score.py` / `mouth_set.py` / `eval_faces.py` | Mouth-to-loudness scoring. |
| `build_lipsync.py` | Picks retimed vs generated face, packs a faces container, optionally packs Spoken audio. |
| `coverage.py`, `survey.py`, `survey_errors.py`, `face_names.py` | Coverage and inspection helpers. |

## Inventory

`build_voice_inventory.py` walks `data/*manifest*.json` lists, then overlays `queue.json`. For each sid it writes `keep_ukrainian_original` or `synthesize_english`.

Keep reasons, in code order:

1. Combat/vocal stem regex on `stem` or `uk_orig_wav`.
2. Stage-direction / laugh-only text after stripping brackets and laugh tokens.
3. Empty text.
4. ≤4 words containing pain/reaction tokens (`hurt`, `hit`, `pain`, …).
5. ≤2 words matching `fuck|shit|damn|ah|oh|hey|no|yes`.
6. Manifest `is_non_verbal` with no remaining spoken letters.

Speech-bearing `is_non_verbal` rows stay on the synthesize list. That exception is implemented in both `speak_all.should_keep_uk_original` and `build_voice_inventory.keep_reason`.

Inventory gaps that affect later stages:

- Manifest loader accepts only JSON lists. Dict manifests such as `intro_cutscene_manifest.json` are skipped unless the queue already carries the sid. Hermann cutscenes were added to inventory later (42 non-numeric Hermann sids are present now).
- `spoken_on_disk` is true if any `spoken_all` wav starts with that sid, regardless of speaker suffix.
- `speak_all.py` and `pack_spoken_to_game.py` iterate `queue.json`, not the full inventory. Inventory-only Skif lines cannot be generated or packed by those two scripts.

## speak_all / Chatterbox path

`speak_all.py` is the Skif Spoken engine and the generic refill engine for any speaker still on Chatterbox.

Runtime:

- Refuses to start if another `python.exe` command line contains `synthesize.py`, `takes4_spoken.py`, or `speak_all.py`.
- Optional `--speakers` or `--priority-file` / `--priority-group`.
- Output: `spoken_all/{sid}_{speaker}.wav`, 48 kHz PCM16, atomic replace via `.partial.wav`.
- Existing files larger than 1000 bytes are skipped. That skip is the only protection for approved Beard/Hermann wavs if someone launches Chatterbox against those speakers.

Per speech line:

1. Lock timbre with `takes4_spoken.lock_speaker` on `lock_ref_wav`.
2. Split English on sentence ends, with abbreviation protection.
3. Generate Chatterbox phrases (`EXAG=0.46`, short-line `0.28`, `CFG=0.37`, seed `sid+7777`).
4. Post-process each phrase against **that line’s** Ukrainian wav (`EQ_STRENGTH=0.28`).
5. Assemble with fixed gaps (`.` 0.70 s, `?` 0.60 s, `!` 0.55 s, clause 0.28 s).
6. Crush internal gaps longer than 1.20 s down to 0.55 s, then pad edges 55 ms / 90 ms.
7. Whisper-check content words. One retry with seed+1000 if words are missing, a lead-in filler is heard, cadence is outside 0.70–1.45× the EN target, or a 1–2 word line is under 0.40 s active speech.
8. Keep the better of the two takes. A remaining miss is still written and marked `ok: true` with `error: missing words after retry`.

Timbre lock order in `lock_ref_wav`:

1. Queue `speaker_ref_wav` if the file exists.
2. Else `v4_character_profiles/canonical_dry_{speaker}.wav`.
3. Else the line’s `uk_orig_wav`.

Current queue refs: every Skif row points at `intro_cutscene/locked_profiles_v2/canonical_dry_pc.wav`. Beard has 115 rows on `v3_character_profiles/canonical_dry_boroda.wav` and 3 empty refs. Hermann rows point at `canonical_dry_professor_german.wav`. `v4_character_profiles` holds 129 canonical wavs and does **not** contain `canonical_dry_pc.wav`, `canonical_dry_boroda.wav`, or `canonical_dry_professor_german.wav`. Empty Beard refs therefore fall through to the line’s own Ukrainian wav, which reintroduces line-local silence and timbre.

Cadence uses vanilla English active duration when an `_en.wav` sibling exists. Ukrainian file length is not used as a duration lock. That matches the abandoned UA length-lock lesson.

Keep-UA rows copy `uk_orig_wav` into `spoken_all` unchanged. `original_audio_path` refuses English grunt copies.

Listen refresh: every 25 new lines, and again at the end, `refresh_character_progress()` calls `build_character_progress.rebuild(..., push=True)`. A Chatterbox run therefore republishes whatever is currently in `spoken_all` for the three published speakers.

Progress: `spoken_all/progress.jsonl` is append-only. On this disk it currently holds thousands of ok rows, including 853 ok rows whose error is `missing words after retry`.

## ElevenLabs scripts

Approved Beard and Hermann speech is ElevenLabs, not Chatterbox.

### Beard (approved)

`_gen_beard_el_v4_full_c.py`:

- Voice `MDBsaYJ96KkNQnrEyBMC`, model `eleven_v4`, stability 0.58, similarity 0.78.
- Loads every inventory row with `speaker_id == boroda` and non-empty `en_text`. It does **not** filter `action == synthesize_english`. Beard currently has 118 synthesize rows and 0 keep rows, so the bank is complete for today’s inventory.
- Optional VOTZ rewrites from `exports/beard_votz_scripts/votz_rewrite_samples.json`.
- Pace tags: `[slowly] [low gravelly voice] [calm, measured, understated strength]` plus `[pause]` after sentence ends.
- Writes raw MP3/WAV, then C chain: light `afftdn`, highshelf −1.5 dB at 9 kHz, soft compressor, `loudnorm I=-16`.
- Resume skips finished sids. Five EL retries with exponential sleep. A hard gen failure `continue`s and leaves that sid missing.

`_install_beard_votz_v4_c_speed115.py`:

- Requires exactly 118 source wavs.
- Backs up existing `*_boroda.wav` once into `_archive_boroda_pre_el_v4_c_speed115`.
- `atempo=1.15`, 48 kHz mono, copies into `spoken_all` and `wavs`, writes listen MP3s under `github_listen/characters/boroda/audio`.
- Does not rebuild HTML and does not pack `~mods`. The installed `zzzzz_VotZ_Boroda_VO_P` container exists in `dist/votz_spoken` and `~mods`; no Python file in this tree contains that pack name, so the pack step was a separate `pack_spoken_to_game.py --speaker boroda --name ...` (or equivalent) invocation.

Earlier Beard banks (`multilingual_v2`, `eleven_v3`, unsanitised v4 proofs) remain under `exports/`. They are unused by the installer, which reads only `beard_elevenlabs_v4_c`.

### Hermann (approved)

`_gen_hermann_b_full.py`:

- Delivery voice Pavlo `5nGIpKQWEmhylnRK4h9b`, `eleven_v4`, stability 0.42, similarity 0.72.
- Lines: intro `professor_german` clips from the intro manifest, plus inventory synthesize rows for `german` and `professor_german`. Keep-UA Hermann rows are excluded.
- Expression tags from final punctuation.
- Seed-VC v2 onto `canonical_dry_professor_german.wav`, 50 steps, intelligibility 0.72, similarity 0.88.
- Duration repair loops `length_adjust` until VC length is within 0.88–1.12 of the EL source, up to 3 attempts, then keeps the last attempt even if still outside the band.
- Wash-clean envelope gate, then `loudnorm I=-16`.
- Resume skips existing EL or VC outputs. A VC exception is logged and the sid is marked `ok: false`; the installer later refuses a short bank.

`_install_hermann_b_votz.py`:

- Requires 127 synthesize inventory rows and a wav for each.
- Copies into `spoken_all/{sid}_{speaker}.wav` and `wavs/`.
- Packs 85 numeric gameplay stems plus 42 cutscene clips (41 intro + Act 1 radio riff 1).
- Extracts vanilla uassets with retoc; writes only the new override. Deploy is skipped while the game process is running.
- Combat/vocal FX stems are omitted from the pack, which leaves those English-slot assets as vanilla unless a later keep-UA pack writes the Ukrainian originals.

`_gen_hermann_el_v4_full.py` is an earlier full-bank attempt using clone `LLUxTem5GsY1n0VBekhw`. It is not the approved installer source.

## Seed-VC / sanitize scripts

These scripts convert an existing take toward a target timbre. They write export folders. They do not, by themselves, install into `~mods`.

| Script | Source | Target | Output |
|---|---|---|---|
| `_gen_hermann_b_full.py` | Pavlo EL wav | intro UA Hermann canonical | approved Hermann bank |
| `beard_el_seedvc_tweak.py` | first Beard EL bank | `canonical_dry_boroda.wav` or line UA | `exports/beard_el_tweaked` |
| `beard_sanitize_bank.py` | Beard v3 bank | centroid of mid-length v3 lines | `exports/beard_v3_sanitized_v2` |
| `_hermann_n_sanitize.py` | Hermann N proofs | centroid of two N lines | proof folders only |
| `takes_vc_run.py` | four Improved Chatterbox lines | that line’s UA wav | `takes_vc/` |

Shared Seed-VC pattern: Windows symlink fallback to copy, `torch.load(..., weights_only=False)`, v2 wrapper, duration retry, peak clip at 0.99, 48 kHz resample.

Beard’s approved path dropped Seed-VC after the v4 + C DSP proofs. Hermann’s approved path kept Seed-VC because Pavlo supplies English delivery and the intro Ukrainian profile supplies Hermann’s body.

Sanitize risk: `beard_sanitize_bank.py --force` rebuilds `beard_v3_sanitized_v2` only. The danger is a later mistaken install of that folder, or of `beard_el_tweaked`, over `spoken_all`. No current installer reads those folders. The approved installer reads `beard_elevenlabs_v4_c` and then applies 15% speed.

## Glottis profile builder

`build_glottis_profiles.py` is a profile factory. Preference recorded 2026-12-21: use voice files only to build a character profile, then speak lines from the profile alone. No file under `v5_cosyvoice/*.py` loads a `.glottis` profile for synthesis. `speak_all.py` still locks Chatterbox to wav references.

What the builder does:

1. Reads `voice_inventory.csv`.
2. Maps `german` onto `professor_german`.
3. Collects every inventory UK wav and a resolved EN wav, including keep-UA combat lines.
4. Concatenates each language to 48 kHz mono with 80 ms gaps.
5. Calls `glottis-cli.exe --clone` and writes `{char}_{lang}.glottis` plus a preview wav of “The Zone is quiet tonight.”
6. If the full concat fails and duration exceeds 240 s, splits into 240 s chunks, clones each, and averages numeric profile fields.
7. Skips any `(character, language)` already marked `ok=yes` in `manifest.csv`.

On disk: 713 character folders; manifest 1,498 rows, 1,395 ok, 103 failed. 100 failures are `WinError 2` (CLI/ffmpeg path missing at run time). The CLI file exists now at `glottis_profiles/_bin/glottis-cli.exe`. Skif UK/EN profiles are marked ok (3,009 UK lines, 3,092 EN lines). Beard UK has a failed row and a later ok row. Hermann UK/EN profiles are ok.

EN resolution can attach the wrong file: for non-numeric sids it accepts any wav in the same folder whose name contains the sid. Combat and scream lines are concatenated into the same profile as dialogue, so a later “speak from profile” step would inherit grunt acoustics unless the collector is filtered.

Glottis concat of Skif UK used 3,009 lines against 3,092 inventory rows, so some UK paths were missing at profile-build time.

## Pack / install scripts

Vanilla safety: `pack_mod.lookup_chunk_ids_for_stems` and Hermann’s `list_voiceover_chunks` only `retoc list` / `retoc get` the live GOG utocs. Patched bytes go to a staging folder, then `retoc pack-raw` into `dist/votz_spoken`. Deploy copies `.pak/.utoc/.ucas` into `~mods`. Nothing in these scripts writes back into `pakchunk*`.

`pack_spoken_to_game.py`:

- Default speaker `pc`, default name `zzzzz_VotZ_Skif_VO_P`.
- Default mode `--only-good`, which reads `github_listen/reviews/{speaker}.json`. `pc.json` currently has zero Good marks, so a default pack run would pack nothing. The installed Skif container is ~631 MB, which matches an `--all-ready` dump of the Spoken wavs then on disk.
- `--all-ready` packs every queue sid for that speaker that has a `spoken_all` wav, including keep-UA copies and Chatterbox takes that still miss words.
- Stem lookup uses manifests, then the UK filename. Unresolved stems are dropped silently after the lookup count.
- Packing uses `queue.json` only. Hermann cutscenes and inventory-only Skif lines are invisible to this packer.
- `--speaker boroda` can pack Beard gameplay wavs. `--speaker professor_german` misses `german` rows and all cutscenes; Hermann’s installer is the path that covers those.

Hermann install is the only packer that currently documents combat FX staying Ukrainian, and it does that by omitting those stems. Omission leaves vanilla English combat audio in an English-language playthrough. Skif/Beard generic packing will include a keep-UA wav only if that wav already exists in `spoken_all`. Skif currently has 6 of 73 keep rows on disk.

Deploy copies into `~mods` and leaves other `zzzzz_` / `zzzz_` packs in place. Later-loading names win for overlapping stems. Three character packs can coexist.

`build_lipsync.py --with-audio` can pack Spoken wavs under a caller-chosen name. Its spoken map keys only by sid (`stem.split("_", 1)[0]`), which breaks cutscene sids and can attach the wrong speaker if two wavs share a numeric sid prefix.

## Listen-site builders

Published site path: `build_character_progress.py`.

- `PUBLISHED_SPEAKERS = ("pc", "boroda", "professor_german")`.
- Hermann lines are the union of `professor_german` and `german`.
- VotZ audio is whatever `spoken_map()` finds in `spoken_all`. There is no bank-id, recipe hash, or approved-manifest check. If Chatterbox overwrites Beard, the next rebuild publishes Chatterbox as “current approved”.
- `spoken_map` strips the longest speaker suffix first, so `professor_german` wins over `german`. Keys are sid-only; the first wav wins if two speakers share a sid.
- Character pages write UK / vanilla EN / VotZ MP3s. `write_line_mp3` skips rebuild when the MP3 mtime is newer than the wav. Installers that `copy2` preserve source mtimes, so a listen MP3 can stay stale after `spoken_all` is replaced with an older-stamped bank.
- Rebuild deletes character HTML/folders that are not in the published set, and deletes experimental MP3s.
- Push copies HTML, compare MP3s, reviews, and glosses to the private listen clone, commits, and pushes. `speak_all`, `reset_speaker_run --push`, `watch_push_listen.py`, and `push_listen_page.py` all take this path.
- Landing copy still describes Chatterbox as the current method for every published voice. Beard and Hermann pages play ElevenLabs banks.

Other listen tools:

- `listen_server.py` still auditions CosyVoice `wavs/`. Beard/Hermann installers also copy approved wavs into `wavs/`, so that local page can label approved takes as CosyVoice3 and can list every speaker that has a wav.
- `build_listen_html.py` still builds an all-character `samples.html` with old length-locked and “Improved” tracks. Push includes `samples.html` if the file exists. The file is currently absent.
- `github_listen/preview.html` still exists locally with six embedded Skif preview takes from 2026-12-14. Push deletes `preview.html` from the remote clone; the local file remains a stale review surface.
- `watch_push_listen.py --speaker pc` counts `*_pc.wav`. A Beard watch is safe. A `german` watch would also count `*_professor_german.wav` because of the glob suffix.

Current published audio counts: Skif 1,511 VotZ MP3s; Beard 118; Hermann 127. That matches the approved spoken banks, which is why the site is correct **until** `spoken_all` changes.

## Skip rules

Documented policy (`CHARACTERS.md`, `VOICE_GUIDE.md`, listen field notes): keep Ukrainian for combat/vocal FX, empty stage directions, true non-speech, and short pain/exclamation; synthesize any line that still has spoken English.

Implemented regex in `speak_all.py`:

```157:161:v5_cosyvoice/speak_all.py
_COMBAT_VOCAL_STEM = re.compile(
    r"(?i)(?:Wounded_Grunt|Grunt_Heal|HealReceive|Death(?:Grunt|Rattle)?|"
    r"HitReact|Effort(?:Grunt)?|PainGrunt|Breath(?:ing)?|Cough|Laugh|"
    r"Scream|Groan|NonVerbal|_Grunt_|Combat_Wounded)"
)
```

`Death(?:Grunt|Rattle)?` matches the bare token `Death`. Dialogue stems such as `aboutdeath`, `deservedeath`, `PseudoDeath`, `AfterFaustDeath`, `Solder_Death` therefore become keep-UA even when the English text is a full sentence. The same regex is applied to `uk_orig_wav`, so a shared Ukrainian filename can keep an English sibling line. Example: Skif cutscene `VO_EN_E02_MQ03_Solder_Live_Skif_FR416` (“rest.”) is keep-UA because its UK wav path contains `Solder_Death`.

Measured inventory effect:

- 345 lines marked `combat_or_vocal_fx`.
- 62 of those match `Death` without a tighter FX token; 58 of the 62 have at least three English words.
- Skif has 13 such Death-token dialogue lines, including queued lines `34998` “What happened to the courier?” and `44422` “You’re lying, and you deserve to die.”
- 389 of 772 keep lines have at least three English words.

Other skip misfires that change what the player hears:

- `short_pain_or_reaction` keeps “Are you hurt?” (`67394`) because the line has ≤4 words and contains `hurt`. The on-disk `67394_pc.wav` is byte-identical in size to the Ukrainian original.
- `short_exclamation` keeps Skif “Yes.” / “No.” (`55975`, `43908`, `56586`). Those on-disk wavs are also the Ukrainian originals. In an English playthrough the player hears Ukrainian for those replies.
- Hermann keep rows `68575`–`68580` are hit-react / wounded stems. Several still have spoken English (“You bastard!”, “Get that beast away from me!”). Policy wants true FX in Ukrainian; spoken combat barks need an explicit decision. The Hermann installer omits all five, so English-language play keeps vanilla English for those stems.

`synthesize.py` still skips every `is_non_verbal` row, including speech-bearing ones. That CosyVoice rule is stricter than Spoken policy.

`fix_keep_uk_originals.py` re-applies the same keep function to the queue and overwrites `spoken_all`. A misfire here replaces a Spoken English take with Ukrainian.

## Failure handling

| Stage | What happens on failure |
|---|---|
| `speak_all` line exception | Logs FAIL, deletes wavs ≤1000 bytes, appends `ok: false`, continues. CUDA OOM triggers `free_cuda`. A partial wav larger than 1000 bytes can remain and later count as done. |
| `speak_all` Whisper miss after retry | Writes the take, `ok: true`, error string lists missing words. Listen site shows the line as ready. |
| `speak_all` Whisper unavailable | Continues with duration floor only. Filler/missing-word retry still uses empty hyp/missing lists, so quality gates weaken. |
| `speak_all` GPU lock | Process-list check covers three Chatterbox/CosyVoice scripts. ElevenLabs, Seed-VC, Glottis, lipsync, and redo helpers are invisible to that lock. `_tmp_idle_check.py` also watches `redo_spoken`. |
| ElevenLabs gen | Five attempts, then Beard skips the sid; Hermann raises and stops that sid’s EL stage. |
| Seed-VC | Duration retries; Hermann records `ok: false` and continues. Installer later aborts if any of the 127 wavs is missing. |
| Beard install | Aborts unless exactly 118 source wavs exist. Backup uses `copy2` and will not refresh an existing backup file. |
| Hermann install | Aborts on missing bank files, unresolved stems, missing vanilla uassets, or count mismatches (127 / 85 / 42). Game-running returns 2 after packing, before deploy. |
| `pack_spoken_to_game` | Missing Good marks or missing wavs shrink the pack. Unresolved stems are dropped. Empty pack returns 1. |
| Listen rebuild | ffmpeg failures skip that MP3. Progress refresh exceptions are swallowed by `speak_all.refresh_character_progress`. Push failures surface to the caller. |
| Glottis | Per character/language try/except; failure written to manifest; joined concat kept only on failure. Successful clones delete the concat, so a later rebuild must reconcatenate. |
| Lip sync | `prep_data.py` skips a bad pair. `build_lipsync.py` assumes faces, queue rows, and spoken wavs exist for chosen sids. |

`speak_all` retry is one extra seed, not the multi-seed pool in `VOICE_GUIDE.md` §4. The `_tmp_redo_clean_starts.py` helper does sample several seeds, then overwrites `spoken_all`.

Whisper in `takes4_spoken.transcribe` truncates audio to 29.5 s, so long lines can false-fail the word check and trigger a needless retry, or pass with an unchecked tail.

## Places where old methods can still overwrite approved voices

`speak_all` skips a wav that already exists. Overwrite happens when a script deletes, archives, or writes the same `spoken_all` path.

| Action | What it overwrites | Why it matters |
|---|---|---|
| `reset_speaker_run.py --speakers boroda` or `professor_german` / `german` | Archives approved EL wavs | Next `speak_all` refill writes Chatterbox over the approved bank. `--speakers german` also matches `*_professor_german.wav`. |
| `speak_all.py --speakers boroda` after a reset or missing files | Chatterbox into Beard slots | Listen rebuild then publishes Chatterbox as Beard. |
| `redo_spoken_sids.py` with Beard/Hermann/Skif sids | Direct Chatterbox overwrite; backup goes to `_old_choppy` | No approved-bank guard. Default sid list is five Skif/listen lines if argv is empty. |
| `_tmp_redo_*.py` | Skif `spoken_all` wavs | Same Chatterbox overwrite, multi-seed. |
| `fix_keep_uk_originals.py` | Any queue sid currently flagged keep | Can replace English dialogue with Ukrainian when skip rules misfire. |
| `_install_beard_votz_v4_c_speed115.py` | All `*_boroda.wav` | Intended restore of the approved Beard bank. Safe only while the v4+C source folder remains the approved source. |
| `_install_hermann_b_votz.py` | 127 Hermann spoken wavs | Intended restore. Also copies into `wavs/`, which CosyVoice resume will then skip. |
| `synthesize.py` | `wavs/` only | Does not write `spoken_all`. Resume skips existing `wavs` files, including installer copies of Beard/Hermann. If those `wavs` files are deleted, CosyVoice can refill `wavs` while `spoken_all` stays approved. Listen site reads `spoken_all`; `listen_server.py` reads `wavs`. |
| `beard_sanitize_bank.py` / `beard_el_seedvc_tweak.py` / old Hermann proofs | Export folders | Harmless until someone copies an export over `spoken_all`. |
| `pack_spoken_to_game.py --all-ready` | Game pack, not wavs | Packs whatever `spoken_all` currently holds, including a silent overwrite. |
| `build_lipsync.py --with-audio` | Game VO pack under a new name | Packs `spoken_all` wavs chosen by sid prefix. |
| Listen rebuild after any of the above | Published MP3s | Site follows `spoken_all` with no recipe check. `write_line_mp3` mtime skip can also leave the previous MP3 in place. |

Skif is the approved Chatterbox bank, so a Skif `speak_all` resume is the intended refill for missing lines. A Skif reset still archives the current approved takes; that is recoverable from `_runs_archive`, and it is still an overwrite of the live bank.

`speak_all` GPU lock does not see `_gen_hermann_b_full.py`, Beard EL, Seed-VC, or redo scripts except through the separate idle helper. Two writers can hit `spoken_all` together.

## Lip sync

Lip sync is a separate rebuild onto English timing. It does not change Spoken wavs unless `--with-audio` packs them.

`build_lipsync.py` maps faces by the trailing sid token and maps spoken wavs by `split("_", 1)[0]`. Numeric gameplay sids work. Cutscene sids do not. For each sid it scores a generated face and, when a Ukrainian face exists, a retimed Ukrainian face, then keeps retimed if it is within 0.03 of generated.

`generate_face.py` uses the line’s English face as the template. Unknown speakers fall back to index 0. Curves/bones with R² ≥ 0.3 come from the model; the rest are the template stretched to the new duration.

`face_retime.py` finds speech islands, matches pauses, and DTW-warps the Ukrainian animation onto the Spoken wav, then ACL-encodes at the English length.

`build_index.py` searches the whole work tree for `orig` wavs named `{sid}_VO_*_{en|uk}.wav` and skips `v5_cosyvoice` plus a narrow `venv` path check. Other venvs can still be walked.

Lip sync has not been applied as a standing `~mods` companion to the three approved VO packs in this review’s `~mods` listing. Player-facing VO today is the three `zzzzz_VotZ_*` audio packs plus the older `zzzz_UkrainianAccentEN_FreshSubs_P.pak`.

Beard’s 15% speed change and Hermann’s Seed-VC duration repair both change line length relative to vanilla English faces. Until lip sync is rebuilt against the approved wavs, mouths follow the old English timing.

## Concrete defects and risks

Ranked here by closeness to what the player hears. Paths are the files that implement the behaviour.

### Player-audio defects

1. **Keep-UA stem regex treats dialogue as combat FX.**  
   `v5_cosyvoice/speak_all.py` (`_COMBAT_VOCAL_STEM`), mirrored by `build_voice_inventory.py`. Bare `Death` matches story stems (`aboutdeath`, `deservedeath`, `Solder_Death`). Result: 58 spoken dialogue lines inventory-wide are marked keep-Ukrainian. Queued Skif examples: `34998`, `44422`. Cutscene example: Live line `...Solder_Live_Skif_FR416` kept because the shared UK wav path contains `Death`.

2. **Short-line keep rules swallow real English speech.**  
   `speak_all.keep_original_audio` / inventory `short_pain_or_reaction` and `short_exclamation`. “Are you hurt?”, “Yes.”, “No.” become Ukrainian copies in `spoken_all`. Confirmed on disk for Skif `67394`, `55975`, `43908`, `56586`.

3. **Keep-UA combat is mostly absent from the live English packs.**  
   Skif has 6/73 keep wavs in `spoken_all`. Hermann installer omits five combat rows. English-language play therefore keeps vanilla English grunts/hit reacts unless those stems are packed from the Ukrainian originals. Policy requires Ukrainian FX.

4. **Listen site and packers trust `spoken_all` with no approved-recipe lock.**  
   `build_character_progress.spoken_map`, `pack_spoken_to_game.build_manifest`, `build_lipsync.pack_audio`. A Chatterbox redo of Beard or Hermann becomes the published and packable voice on the next rebuild/pack.

5. **Reset/redo/install globs can move the wrong speaker.**  
   `reset_speaker_run.speaker_wavs` and `watch_push_listen.count_wavs` use `*_{speaker}.wav`. `german` matches `professor_german`.

6. **Generic packer cannot ship the approved Hermann set, and default Skif pack is `--only-good` against empty reviews.**  
   `pack_spoken_to_game.py` reads `queue.json` and one speaker id. Hermann cutscenes and `german` rows need `_install_hermann_b_votz.py`. `reviews/pc.json` is empty, so the documented default pack command currently builds nothing.

7. **Skif coverage stops at the queue.**  
   1,097 inventory Skif lines, including late main-quest speech, are outside `queue.json`. `speak_all` and `pack_spoken_to_game` never see them. Listen site still lists them from inventory as pending.

8. **Whisper misses still ship.**  
   `speak_all.py` writes takes that still miss words and marks them ok. 853 such progress rows exist. Listen site presents them as ready.

9. **Timbre fallback can leave the canonical profile.**  
   `speak_all.lock_ref_wav` falls back to `v4_character_profiles`, which has no Skif/Beard/Hermann canonical file. Empty Beard queue refs fall through to the line UA wav.

10. **Beard generator ignores keep-UA if inventory later flags Beard FX.**  
    `_gen_beard_el_v4_full_c.py` loads every Beard row with English text. Today all 118 are synthesize. A later keep flag would still be spoken by EL if the generator is rerun.

11. **Hermann VC can keep a duration-failed take.**  
    `_gen_hermann_b_full.gen_vc` uses the last attempt after three tries even if the ratio is still outside 0.88–1.12. Lip sync and subtitle timing then drift.

12. **Listen MP3 mtime skip can hide a bank swap.**  
    `build_character_progress.write_line_mp3`. Combined with `copy2` installs, reviewers can hear an older MP3 than `spoken_all`.

13. **Lip-sync sid parsing is gameplay-numeric only.**  
    `lipsync/build_lipsync.py`, `eval_faces.py`. Hermann/Skif cutscene mouths will not pack through that helper as written.

14. **Glottis profiles mix combat audio into the character model and are unused by synthesis.**  
    `build_glottis_profiles.py`. Building profiles is done for Skif/Beard/Hermann; speaking from the profile alone is not wired. Concat includes keep-UA lines.

15. **Stale listen surfaces remain locally.**  
    `listen_server.py` (CosyVoice, all `wavs` speakers), `build_listen_html.py` (all speakers + old tracks), `github_listen/preview.html` (six old Skif previews). Published rebuild currently keeps the three approved pages clean.

16. **`synthesize.py` skip of all `is_non_verbal` rows** diverges from Spoken policy if CosyVoice is used again.

17. **GPU exclusion is incomplete.**  
    `speak_all.other_gpu_job` vs Seed-VC / EL / redo writers.

18. **AES key is hardcoded** in `src/pack_mod.py` and `_install_hermann_b_votz.py`. This is an operational secret in source; packers need it to read vanilla chunks. It does not change audio by itself.

## Improvement recommendations (ranked by impact on final player audio)

1. **Repair keep-UA classification before any further synth, copy, or pack.** Match combat FX on tight stem tokens (`HitReaction`, `Wounded_Grunt`, `DeathGrunt`, `DeathRattle`, `Combat_Wounded`, …). Require the absence of spoken English words before keeping a line. Stop matching bare `Death` / `Scream` / `Cough` inside dialogue stems and UK paths. Re-inventory, then resynthesize misfired speech lines (Skif `34998`, `44422`, `67394`, and the Yes/No replies if those should be English). This is the largest immediate player-facing defect.

2. **Pack Ukrainian originals for true combat/vocal FX into the English slot** for Skif, Beard, and Hermann, and keep those stems out of TTS. Until that pack exists, English-language play still hears vanilla English pain/death. Hermann’s installer comment already states the policy; the pack currently omits the stems.

3. **Freeze approved banks.** Record Skif / Beard / Hermann recipe ids and wav hashes. Make `speak_all`, `redo_spoken_sids`, `reset_speaker_run`, and `fix_keep_uk_originals` refuse Beard and Hermann unless an explicit replace flag is set. Make listen rebuild and packers read that approved manifest rather than “whatever wav is in `spoken_all`”.

4. **Fix speaker globs** in `reset_speaker_run.py` and `watch_push_listen.py` so `german` cannot archive or count Hermann’s `professor_german` files. Use the same longest-suffix rule as `spoken_map`.

5. **Give pack/install one approved entry point per character.** Skif: queue + inventory, keep-UA copies, `--all-ready` only against the frozen Skif bank. Beard: pack `spoken_all` Beard wavs under `zzzzz_VotZ_Boroda_VO_P` from a script that lives in the tree. Hermann: keep `_install_hermann_b_votz.py` as the only Hermann packer, and add the Ukrainian FX stems.

6. **Extend Skif coverage to inventory lines missing from `queue.json`**, with the same skip rules, before calling Skif done. Late main-quest speech is currently unreachable by the Spoken batch and the generic packer.

7. **Stop shipping Whisper-failed takes as ready.** Hold missing-word / filler / chopped short lines out of listen “ready” and out of `--all-ready` packs until a multi-seed redo passes ear check. Align `speak_all` retry with the voice-guide multi-seed rule.

8. **Rebuild lip sync against the approved wavs** after Beard speed and Hermann VC lengths are frozen. Teach `build_lipsync.py` cutscene sids and speaker-qualified wav names. Pack faces beside the three VO packs.

9. **Make listen MP3 rebuild content-based** (hash or wav identity), not mtime. After any install, force VotZ MP3 rewrite so the site cannot keep a previous take.

10. **Point Chatterbox lock fallback at the same canonical files the queue uses** (`locked_profiles_v2` / `v3_character_profiles`) so empty `speaker_ref_wav` cannot drop to a line-local UA take.

11. **Retire or quarantine overwrite-capable leftovers** from the default operator path: `build_listen_html.py`, local `preview.html`, CosyVoice `listen_server.py` labels, `_tmp_redo_*.py`, old Beard/Hermann export install copies. Keep them as archives; do not leave them one command away from `spoken_all`.

12. **If Glottis becomes the speaker**, build profiles from dialogue-only UK (and EN only as a reference, never as the speaking identity), then add a speak path that loads the profile. Today’s builder is a concat/clone farm and does not feed player audio.

13. **Broaden the GPU/writer lock** to every script that loads CUDA or writes `spoken_all`.

14. **Update listen field-notes / landing method text** so Beard and Hermann are described as their approved EL recipes. Reviewers currently read a Chatterbox method card while hearing ElevenLabs.

## Current coverage vs approved characters

| Check | Skif | Beard | Hermann |
|---|---|---|---|
| Inventory lines | 3,092 | 118 | 132 (`professor_german` 114 + `german` 18) |
| Queue lines | 1,995 | 118 | 61 |
| `spoken_all` wavs | 1,511 | 118 | 127 synth copies |
| Listen VotZ MP3s | 1,511 | 118 | 127 |
| Keep-UA inventory | 73 | 0 | 5 |
| Keep-UA wavs on disk | 6 | 0 | omitted from pack |
| Review JSON | empty `pc.json` | none | none |
| Game pack in `~mods` | `zzzzz_VotZ_Skif_VO_P` | `zzzzz_VotZ_Boroda_VO_P` | `zzzzz_VotZ_Hermann_VO_P` |

Beard is the only published character whose inventory, spoken bank, and listen VotZ count all match. Hermann speech copies match the 127 synthesize rows; FX rows stay unpacked. Skif is a partial Chatterbox bank with queue and keep-rule holes.

## Review method

Every `v5_cosyvoice/*.py` and `lipsync/*.py` file was listed. Production, install, listen, skip, pack, Glottis, ElevenLabs, Seed-VC, and lip-sync scripts were read in full or through their control flow and I/O paths. Inventory, queue, spoken-bank counts, keep-rule samples, listen output, Glottis manifest, and `~mods` pack names were checked on disk. No production script, game pak, or wav was modified. No git commit was made.
