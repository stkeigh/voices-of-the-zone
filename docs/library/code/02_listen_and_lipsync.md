# Listen site and lip sync — code review

Review date: 2026-12-24 (Australia/Brisbane).  
Scope: `v5_cosyvoice/github_listen/`, `build_listen_html.py`, `build_character_progress.py`, `listen_server.py`, `push_listen_page.py`, and `v5_cosyvoice/lipsync/`.  
Live listen files, game files, and audio were inspected only. Nothing in those trees was changed.

Rules used for the listen site:

1. Show only the current approved Skif, Beard, and Prof. Hermann voices.
2. Never display speaker ids.

Approved banks used as the voice check:

- **Beard:** `exports/beard_votz_v4_c_speed115/wav` (ElevenLabs v4 + approved C DSP + 15% speed).
- **Prof. Hermann:** `exports/hermann_b_full/wav` (approved `B_ua_intro_timbre` pipeline).
- **Skif:** no frozen export bank. The listen builder treats current `spoken_all/{sid}_pc.wav` as the live take.

The published clone at `docs/Voices-Of-The-Zone/` was compared with `github_listen/` where the two trees diverge.

## Verdict

The generated roster currently lists only Skif, Beard, and Prof. Hermann. Beard and Hermann Spoken wavs match their approved banks. The live pages still break both listen-site rules: speaker ids appear in URLs, HTML attributes, JSON, and published docs, and the Skif page still offers Experimental / Experimental+ players. Lip-sync code can rewrite English face slots, but sid-only matching, filename parsing, and missing Skif faces make a full pack unsafe.

## What currently holds

Confirmed from the generated pages and disk:

- `github_listen/characters/` and the published clone each contain only `pc.html`, `boroda.html`, and `professor_german.html`.
- Landing, roster, and samples pages name the three characters and link those three pages.
- `PUBLISHED_SPEAKERS = ("pc", "boroda", "professor_german")` in `build_character_progress.py` is the current publish filter.
- Beard: 118 approved wavs, 118 `spoken_all/*_boroda.wav`, 118 listen `*.votz.mp3`, hashes match.
- Hermann: 127 approved wavs match `spoken_all` (`professor_german` and `german` filenames). Listen page has 127 `*.votz.mp3`. Inventory maps 127 of 132 Hermann lines; the other 5 are keep-UA.
- Current `github_listen` Skif VotZ MP3 count is 1511, matching current `*_pc.wav` files. HTML status for all 3092 Skif inventory rows matches the current inventory.
- `PUBLISH_EXPERIMENTAL = False` in the current builder. Experimental MP3s are absent from both listen audio folders.
- `samples.html` is absent from both trees. Push code deletes remote `preview.html`.

Those holds are incomplete. The defects below are the ones that still violate the two rules or can ship the wrong take.

## Listen-site defects

### D1. Speaker ids are displayed

The rule is that the listen site must never display speaker ids. Current pages and published files still do.

Visible or easily visible:

- Character URLs: `characters/pc.html`, `characters/boroda.html`, `characters/professor_german.html`. The landing buttons say Skif / Beard / Prof. Hermann, but the address bar and link targets show the ids.
- Samples page section `id="pc"` and character cards `id="pc"`, `id="boroda"`, `id="professor_german"`.
- Roster `data-name` includes the id (`skif (player) pc`, `beard boroda`, `prof. hermann professor_german`), so typing `pc` or `boroda` filters the list.
- Character pages set `data-speaker="pc"` (and the Beard / Hermann equivalents).
- Embedded JSON seeds include `"speaker_id": "pc"` and the same for Beard and Hermann.
- `progress/progress.json` stores `speaker_id` for all three published characters.
- Published `characters.json` lists every production speaker id, including bandit pool ids.
- Published `docs/CHARACTERS.md` prints `` `pc` ``, `` `general_bandits` ``, and the `gen_bandits_*` ids, and still says each main-cast speaker has a listen page.
- `reviews/README.md` tells the owner to save `pc.json`. The download button writes `{speaker}.json`.
- Audio folders are `characters/pc/audio/`, `characters/boroda/audio/`, `characters/professor_german/audio/`.
- `AUDIO_ON_GITHUB.md` documents `characters/<id>/audio/*.mp3`.

Line ids (`sid`) are a separate identifier. They appear as a table column, sample labels (`#55282`), and Hermann cutscene stems (`VO_EN_E01_Intro_HERMANN_FR2926`). The stated rule names speaker ids. Line ids still leak production keys and should be treated as a follow-on cleanup if the site is meant to show only character names and line text.

### D2. Skif page still offers non-approved Experimental takes

`characters/pc.html` in both `github_listen` and the published clone still contains Experimental and Experimental+ players. Counts from the HTML: 6 `*.exp.mp3` references and 20 `*.expplus.mp3` references. The Experimental tab is gone, and `data-experimental` is `0` on those rows, so the players sit on Pending / All rows rather than a dedicated tab.

The referenced Experimental MP3s are missing, so the buttons currently fail to play. The defect remains: the page still presents non-approved Skif takes beside the current Spoken column. Pending lines such as 273 and 276 show an empty VotZ player and an Experimental player. That is the opposite of “only the current approved voice.”

Cause: the live HTML was generated while Experimental publishing was on. The current builder would omit those tracks, but the live HTML was not rebuilt after `PUBLISH_EXPERIMENTAL` was turned off. `build_character_progress.py` mtime is later than `pc.html`, so the generator and the live page are out of sync.

Published `reviews/pc.experimental.json` and `reviews/pc.experimental_plus.json` are still pushed. They contain `"speaker_id": "pc"` and absolute machine paths under `spoken_all/experimental/`.

### D3. Published clone still holds old Skif VotZ files for pending lines

`docs/Voices-Of-The-Zone/characters/pc/audio/` has 1733 `*.votz.mp3` files. Current `github_listen` has 1511. The extra 222 files are all current inventory `synthesize_english` lines with no current `spoken_all` wav, including `273.votz.mp3` and `276.votz.mp3`. Current HTML does not link those two files, but the published audio folder still serves the old takes by direct path.

`write_character_pages()` deletes stale MP3s in the local listen tree. `push_to_listen_repo()` copies current MP3s and does not delete published VotZ files that disappeared from the local tree, except Experimental names. A later push can leave old approved-looking Skif audio on the published clone.

### D4. Local `preview.html` still plays old Skif preview takes

`github_listen/preview.html` is dated 2026-12-14 and embeds six “New-guide takes,” including pending lines 273, 276, 289, 294, and 297. It links `characters/pc.html`. The published clone does not contain this file. Anyone opening the local listen folder can still play those preview takes. Push currently unlinks remote `preview.html`, which is the right publish action, but the local file remains a listen surface.

### D5. Legacy generators can republish every speaker and every speaker id

`build_listen_html.py` still builds `samples.html` for every Spoken character, prints speaker ids as section headings, prints line sids, and embeds original / Spoken / old length-locked / Improved tracks. `needs_rebuild()` / `build()` write into `github_listen/`. `push_listen_page.py` copies `samples.html` if it exists.

`push_listen_page.py` falls back to pushing `index.html` only if the full rebuild throws. That fallback can publish a stale landing page and skip character-page cleanup.

`watch_push_listen.py` calls `rebuild(..., push=True)` and can republish whatever the current builder emits, including any remaining rule breaks.

### D6. `listen_server.py` is a second listen surface that ignores both rules

The localhost CosyVoice audition page lists every wav in `v5_cosyvoice/wavs`, shows speaker ids (`bronevoj`, `medik_s_ikara`, `pc`, `serz_pikman`), shows `SID` values, and offers a speaker dropdown of raw ids. Featured lines include non-published speakers. `/audio?path=` serves any `.wav` under the work root. `AUDIO_ON_GITHUB.md` documents this server as a listen path. It is not the GitHub site, but it is listen code in the requested review set, and it displays speaker ids and non-approved / non-published voices.

### D7. Site copy claims a rule the pages do not fully keep

Landing, roster, and field notes say the site shows only the current approved voice for Skif, Beard, and Prof. Hermann. The Skif Experimental players, speaker-id URLs, published `characters.json`, and `CHARACTERS.md` contradict that copy.

Footer text `Spoken wavs on disk: 4534` reports the whole `spoken_all` tree, including unpublished speakers. That is not a speaker-id display, but it publishes production scope the three-character site is supposed to hide.

### D8. `spoken_map()` keys audio by line id only

```386:408:v5_cosyvoice/build_character_progress.py
def spoken_map() -> dict[str, Path]:
    """Map sid → current Spoken wav.
    ...
        found.setdefault(sid, wav)
    return found
```

If two speakers share a line id, the first glob hit wins. Current Skif / Beard / Hermann wavs do not collide with each other. The 334 naive first-token collisions in `spoken_all` are mostly composite army / bandit filenames. The mapper is still unsafe if a later unpublished speaker reuses a published line id, or if Hermann `german` and `professor_german` ever share a sid. Today those two Hermann filename sets do not overlap.

`write_character_pages()` uses `on_disk.get(sid)` for the VotZ file, so a wrong map hit would be encoded into the listen MP3.

### D9. Keep-UA rows can still play a VotZ file

Six Skif keep-UA lines have `spoken_all` wavs and VotZ players, including 34998, whose inventory text is spoken dialogue marked `combat_or_vocal_fx`. The row status is keep-UA, but the compare grid still labels the Spoken file “Voices of the Zone.” Reviewers can treat a keep-UA copy as the approved English take.

### D10. Ear-review gate is a client hash

`site.js` stores a SHA-256 of the owner passphrase in the page script and unlocks review in `sessionStorage`. Anyone with the published JS can attack the hash offline. Review marks live in `localStorage` and are not written back to the repo until a manual download. Committed `reviews/pc.json` is empty, so the live Good / Needs redo counts are 0. This is a review-process defect more than a voice-publish defect, but it means “approved” on the site is not tied to ear-review Good marks.

## Listen-site risks

- A rebuild from current `build_character_progress.py` would drop Experimental players, but it would still emit speaker-id URLs, attributes, and JSON. Rebuilding alone does not satisfy the speaker-id rule.
- `push_to_listen_repo()` publishes `characters.json`, all `uk_gloss/*.json` (78 speaker files, including unpublished speakers), and all `reviews/*.json`. Unpublished speaker material stays on the private repo even when HTML pages are filtered.
- Beard install writes listen MP3s directly, then a later rebuild regenerates them from `spoken_all`. If `spoken_all` drifts from the approved bank, the site follows `spoken_all`. Beard and Hermann currently match; Skif has no independent bank to check against.
- Skif “approved” currently means “whatever `spoken_all` holds.” A later overwrite of `*_pc.wav` would change the listen site with no bank hash check.
- Character pages are about 9 MB for Skif because sample audio is embedded as base64 and the full line table is inlined. That is a maintainability and publish-size risk, not a rule break.
- `resolve_uk_line_wav()` can fall back to another speaker’s phase-B extract when matching only the numeric sid. Compare audio could play the wrong original if two speakers share a numeric id.

## Lip-sync defects

### L1. Face maps keep one asset per line id

```36:39:v5_cosyvoice/lipsync/build_lipsync.py
def face_maps() -> tuple[dict[str, Path], dict[str, Path]]:
    en = {p.stem.rsplit("_", 1)[-1]: p for p in (HERE / "en_faces").rglob("AS_FAC_EN_*.uasset")}
    ua = {p.stem.rsplit("_", 1)[-1]: p for p in (HERE / "ua_faces").rglob("AS_FAC_UA_*.uasset")}
    return en, ua
```

The English extract has 19257 faces and 1225 line ids that appear on more than one asset. Generic army / bandit voices reuse the same numeric sid across VoiceA–VoiceF. Dict insertion keeps one path and drops the rest. A pack can write the wrong voice’s face into an English slot.

`eval_faces.py`, `build_index.py`, and `coverage.py` use the same sid-only key.

### L2. Spoken wav lookup breaks cutscene and composite names

```45:45:v5_cosyvoice/lipsync/build_lipsync.py
    spoken = {p.stem.split("_", 1)[0]: p for p in (ROOT / "spoken_all").glob("*.wav")}
```

`VO_EN_E01_Intro_HERMANN_FR2926_professor_german.wav` becomes sid `VO`. Composite names such as `54186_6441_gen_army_84696441.wav` collapse to `54186`. There are 113 top-level Spoken wavs whose first token is not numeric. Hermann cutscene lines that the listen site already maps correctly are invisible or mis-keyed here. `eval_faces.py` uses the same split.

The listen builder’s `spoken_map()` strips known speaker suffixes and handles these names. Lip-sync build does not.

### L3. Build is not limited to the three published / approved voices

Without `--sids`, `build_lipsync.py` walks every Spoken wav that also exists in `queue.json` and the English face map. It can pack unpublished speakers. `--with-audio` then packs those Spoken wavs into a voice mod. That is outside the current listen-site cast and can ship unapproved audio into the game.

`queue.json` is also a weak source of truth: it currently has 1995 Skif rows and 61 Hermann rows, while the listen inventory has 3092 Skif rows and 132 Hermann rows.

### L4. Skif English faces are missing from the extract

No English face asset ends with Skif line ids 55282, 3761, or 273. `train_index.json` has 476 speakers and no `pc` speaker. Queue Skif rows with a matching English face sid: 0 of 1995. Beard has 88 faces for 118 inventory lines. Hermann inventory synth lines with a matching face sid: 41 of 127; queue Hermann faces: 0 of 61.

`build_lipsync.py` skips lines with no English template. A Skif pack would currently emit no faces. Hermann coverage is partial. The listen site’s lip-sync claim (“reuse Unreal faces when timing fits; new ACL anims when English diverges”) is not backed by a Skif face extract.

Player faces may live outside `CharacterHead` or use a different naming scheme. That is an open question. The current code has no Skif-specific locator.

### L5. `load_face()` depends on brittle cooked-package offsets

`face_retime.load_face()` requires exactly two ACL blobs, fixed size-field positions, a sampled-key count at `uexp[-16]`, and a unique SequenceLength float in the first 64 bytes. `prep.log` shows 146 skipped lines: missing second ACL block, three ACL blocks, or sampled-key count not where expected. Those lines never enter training, and the same loader is used at generate / retime / score time. A game patch that moves those fields will fail closed or, worse, match the wrong float.

`write_face()` patches export sizes by searching for a unique 8-byte old size. If that value appears twice, it raises. Global byte replacement of `AS_FAC_UA_` can also rewrite unrelated name-table bytes if the same ASCII appears elsewhere.

### L6. Generation and scoring are weakly tied to mouth shape

`sync_score` / `mouth_sync` correlate a handful of mouth curves with loudness. Loudness tracks jaw open more than visemes. `build_lipsync.py` picks retimed vs generated with a 0.03 margin on that score. A louder wrong mouth can beat a quieter correct one.

Training finished at step 20000 with validation curve median R² 0.213 and 126 of 313 curves above 0.3. `generate_face.py` copies model output only when channel R² ≥ 0.3 and otherwise stretches the English template. Most curves stay stretched vanilla motion. Inference always passes language id `0` (English), which is correct for English output, but the speaker embedding falls back to index 0 for unknown speakers, including Skif if `pc` was never in the training vocab.

`FaceNet` and HuBERT are hard-wired to CUDA. There is no CPU path.

### L7. Retime can throw or warp badly on edge audio

`build_warp()` indexes `en_regions[0]` and `ua_regions[0]`. A silent or near-silent wav can raise `IndexError`. Pause matching uses energy regions, not words. English and Ukrainian pause counts often differ; unmatched pauses are skipped. `refine_warp()` then DTW-aligns energy inside each phrase. That can smear consonants when the two languages do not share syllable timing.

`resample_bones()` lerps quaternions and renormalizes. That is acceptable for small steps and wrong for large rotations. `face_retime.RATE = 30.0` is a default; resampling uses `face.rate`, which is the safer value, but callers that omit the rate can silently assume 30 fps.

### L8. Pack path can write game containers

`build_lipsync.py --with-audio` calls `pack_mod.build_voiceover_iostore_mod` and `retoc to-zen`. This review did not run those commands. The code path writes `dist/lipsync` containers and can replace in-game English faces and voices. Staging is deleted and rebuilt per `--name`. There is no dry-run, no approved-speaker allowlist, and no check that the Spoken wav is the current approved take.

### L9. Training split and dataset cache are easy to stale

`train_face.py` shuffles files and holds out about 1/30 at random, not by speaker or line. The same line’s EN and UK takes can land on opposite sides of the split. `prep_data.py` skips an existing `.npz` even if the wav or face later changes. `eval_faces.py` writes generated faces into a temp directory and does not delete it.

`build_index.py` walks the whole work tree for `*_en.wav` / `*_uk.wav` under folders named `orig`, then pairs by sid only. Duplicate sids keep the first wav. Speaker is inferred from the face parent folder, which is wrong when one sid has several voice folders.

## Lip-sync risks

- Running `build_lipsync.py` without a speaker allowlist can pack unpublished or unapproved Spoken wavs.
- Sid collisions can install another NPC’s mouth on a shared line id.
- Missing Skif faces mean the player character would keep vanilla English mouths against new English audio.
- ACL decode marks a sub-track NaN when two sentinel passes disagree. A real pose that happens to match one sentinel could be treated as bind pose.
- `acl.py` loads `acl_codec.dll` at import. A missing or mismatched DLL fails every lipsync script.
- Coverage and eval scripts print to stdout only. There is no checked-in coverage report for Skif / Beard / Hermann.

## Ranked improvements

1. **Make the publish filter a hard allowlist and strip speaker ids from every published surface.** Use display names and opaque slugs (`skif`, `beard`, `hermann`) in URLs, folders, HTML ids, JSON, review filenames, and docs. Stop publishing full `characters.json`, unpublished `uk_gloss` files, and experimental review JSON. Rebuild and push only after a check that no `pc` / `boroda` / `professor_german` / other speaker id appears in HTML text, attributes, or public JSON.

2. **Rebuild the Skif page so only the current Spoken take is playable.** Remove Experimental / Experimental+ tracks and labels. Delete leftover published `*.votz.mp3` files whose line is no longer in the current approved bank. Add a push-time delete for published audio files that are absent locally.

3. **Pin approved audio instead of “whatever is in `spoken_all`.”** Keep Beard and Hermann bank hashes as the listen source of truth. Create the same frozen bank for Skif. `spoken_map()` should key `(speaker, sid)` and refuse a wav whose hash is not the approved take.

4. **Retire or quarantine legacy listen entry points.** Remove or disable `build_listen_html.py` publish, `preview.html`, and the `push_listen_page.py` index-only fallback. Point `listen_server.py` at the same three approved banks, or keep it as a clearly separate engineering tool that is not described as the listen site. Do not let `watch_push_listen.py` push until the allowlist check passes.

5. **Align published docs with the three-character rule.** `CHARACTERS.md`, `README.md`, `PROJECT.md`, and `AUDIO_ON_GITHUB.md` still describe a full-cast listen site and speaker-id paths. Field notes and landing copy should match the actual pages after the rebuild.

6. **Key lip-sync assets by speaker folder plus line id, and parse Spoken filenames with the same suffix logic as `spoken_map()`.** Refuse to pack when a sid maps to more than one face. Limit build input to Skif, Beard, and Hermann approved wavs.

7. **Find or extract Skif faces before any player lip-sync pack.** Measure Beard and Hermann coverage with the same speaker-aware key. Do not claim listen-site lip sync until those three coverage numbers are known and the missing Skif slots have a documented source.

8. **Harden face I/O.** Version the `load_face()` layout checks, fail with the asset path, and stop skipping silently in prep without a coverage report. Replace quaternion lerp with slerp. Guard `build_warp()` against empty speech regions.

9. **Replace loudness correlation as the pack decision metric.** Keep it as a cheap smoke test. Score viseme timing against the English transcript or a held-out native English face, and do not auto-pick retimed vs generated on a 0.03 loudness margin.

10. **Add a dry-run pack and a pre-push listen audit.** The audit should fail if unpublished character pages exist, speaker ids are visible, Experimental players exist, VotZ hashes drift from the approved banks, or published audio contains files the current HTML does not own.

## Open questions

- Where do Skif / player face animations live if they are not under `CharacterHead/.../pc/`? Confirmed: the current English extract has no `pc` speaker and no faces for sampled Skif line ids.
- Is Skif’s current approved voice exactly the present `spoken_all/*_pc.wav` set, or is there a later approved bank that was never frozen the way Beard and Hermann were?
- Should keep-UA rows play the Ukrainian original in the VotZ column, or hide that column?
- Are line ids allowed on the review UI? The written rule names speaker ids only.
- Is `docs/Voices-Of-The-Zone/` the live published clone? It matches the listen HTML size and still contains the Skif Experimental players plus 222 extra VotZ files.

## Sources inspected

- Generators and servers listed in the scope line.
- Live HTML / JSON / docs under `github_listen/` and `docs/Voices-Of-The-Zone/`.
- Approved Beard and Hermann export banks, hashed against `spoken_all`.
- Lip-sync Python modules, `acl_codec.cpp`, `train.log`, `prep.log`, face extracts, and `train_index.json`.
