# Voice-production process reevaluation

**Date:** 2026-12-24  
**Scope:** S.T.A.L.K.E.R. 2 English voice mod, Voices of the Zone  
**Sources:** `v5_cosyvoice` process docs and scripts, Hermann/Beard/Skif export READMEs, installed `zzzzz_VotZ_*` packs, Glottis at `D:\glottis`, existing wavs already on disk  
**Out of scope for this pass:** new game audio, game-bank changes, git commits

This report judges each method by one test: does the line sound like **that character’s own voice**? The pass conditions are identity, accent, delivery, personality, and a single clean speaker with no dual-voice or vocoder residue. Historical approvals are treated as evidence, then rechecked against the current files.

Measurements below come from existing wavs. They support the process judgment. They do not replace an ear pass.

---

## 1. Verdict

The project currently has **three approved voices made by three different recipes**. That is the central process failure.

| Character | Installed bank | Recipe that shipped | Coverage |
|---|---|---|---|
| Skif (`pc`) | `zzzzz_VotZ_Skif_VO_P` (2026-12-15) | Chatterbox, Ukrainian timbre lock | 1505 / 3019 spoken lines |
| Beard (`boroda`) | `zzzzz_VotZ_Boroda_VO_P` (2026-12-19) | ElevenLabs IVC `Beard UA v2` + `eleven_v4` + light DSP + 15% speed | 118 / 118 |
| Prof. Hermann | `zzzzz_VotZ_Hermann_VO_P` (2026-12-20) | Library voice Pavlo + Seed-VC onto intro Ukrainian Hermann | 127 spoken lines (`german` + `professor_german` + intro/radio) |

**Best current path:** clone the Ukrainian actor in ElevenLabs, speak English with `eleven_v4` and character-specific delivery tags, keep the take if it is already one speaker, and apply only light DSP. Beard is the working proof of that path.

**Path worth building toward:** Glottis profile-only speaking. Build the character profile from Ukrainian game audio, then speak every English line from that profile alone. Current Glottis output does not yet pass the character-voice test.

Combat, pain, effort, death, laughs, and other vocal FX stay the original Ukrainian recordings. That rule is correct and should remain.

The written “current method” in `docs/PROJECT.md`, `VOICE_GUIDE.md`, and the listen-site copy is stale. Those files still describe Chatterbox as the production engine. Beard and Hermann already left that engine.

---

## 2. What the job actually is

The design goal in `PROJECT.md` is still right: keep the Ukrainian actor’s timbre and character, speak natural English, and keep one language in the ear. Vanilla GOG paks stay untouched. Overrides ship as `zzzz_` / `zzzzz_` packs.

A line passes only when all of these are true:

1. **Identity.** A listener who knows the Ukrainian performance recognizes the same person.
2. **Accent.** The English is Zone / Ukrainian-family speech, not a Cockney, Scottish, or generic American recast.
3. **Delivery.** Pace, pauses, and intent match the line. Short lines still sound spoken.
4. **Personality.** Age, grit, authority, warmth, and habits survive the language change.
5. **One voice.** No second speaker under the first, no Seed-VC wash, no chorus, no dull parametric buzz, no missing consonant air.

Clear English with the wrong mouth fails. Correct timbre with a second voice underneath also fails.

---

## 3. Current approved banks, as they actually exist

### 3.1 Skif — Chatterbox, incomplete

`speak_all.py` still implements the 2026-12-15 Spoken baseline: Chatterbox locked to a dry Ukrainian profile, vanilla English duration as a soft cadence guide, `EXAG≈0.46`, short-line `EXAG≈0.28`, `CFG≈0.37`, seed `sid+7777`. Skif’s queue lock is `intro_cutscene/locked_profiles_v2/canonical_dry_pc.wav`.

The packed Skif bank is that Chatterbox run. Spoken wavs for `pc` were written 2026-12-15 00:39–05:25. The pack landed at 07:34 the same morning.

Coverage on disk now:

- Inventory: 3092 Skif rows, 3019 marked `synthesize_english`, 73 keep-UA.
- Spoken English wavs present: **1505 / 3019**.
- Keep-UA copies present: 6 / 73.
- Queue coverage: 1944 of 3019 synth sids. **1075 spoken Skif lines are not even in `queue.json`.**
- High-visibility defaults are missing from the approved pool: `273 Hello.`, `276 See you around.`, `289 Want to trade?`, `294 I need upgrades.`, `297 I need healing.`, `376 I need a guide.`
- Those short lines exist only as experimental / archive takes. The listen page still marks `273` pending, with an Experimental Hello beside an empty VotZ player.

`PROJECT.md` records an ear note that the promoted Skif re-run sounded “almost flawless.” That note cannot stand as a finished-character approval. Half the spoken bank is absent, including the lines the player hears constantly. `VOICE_GUIDE.md` already knew short greetings were a Chatterbox weak point.

On the sampled line `19600` (“I'm Skif. Zotov sent me.”):

| Take | Median F0 | 8–12 kHz / mid | 12–16 kHz / mid |
|---|---:|---:|---:|
| Ukrainian original | 106.7 Hz | 0.139 | 0.031 |
| Vanilla English | 129.5 Hz | — | — |
| Approved Chatterbox | 99.0 Hz | 0.092 | 0.000 |

Pitch landed near the Ukrainian actor, which is the one Chatterbox win. The take is brighter than the original (centroid 2487 vs 1575) and has no energy above 12 kHz. Other sampled Skif lines drifted: `62492` sat at 132 Hz against a 100 Hz Ukrainian reading.

Chatterbox also cannot edit pitch contour. `VOICE_GUIDE.md` says so directly. Delivery is approximated with gap length. That is a hard limit for a player character who has to sound like one person across thousands of lines.

A later ElevenLabs proof cloned Skif from Ukrainian audio (`boPvx02DiacCJl3itvZQ`, export `skif_hermann_el_proof`). That clone was never promoted to a full bank.

### 3.2 Beard — ElevenLabs clone, full bank, best current result

Beard’s shipped voice is `MDBsaYJ96KkNQnrEyBMC` (“Beard UA v2”), `eleven_v4`, stability 0.58, similarity 0.78, tags `[slowly] [low gravelly voice] [calm, measured, understated strength]` plus `[pause]`. Post is the approved C chain: light `afftdn`, small high shelf, soft compressor, loudnorm. The install then applied `atempo=1.15`. Seed-VC was tried and rejected.

That rejection is the most important Beard finding. Identity-proof README: **“Raw v4 is best; A/B identity pulls rejected.”** Light Seed-VC toward `canonical_dry_boroda` and closer clone settings both lost to the raw ElevenLabs take. Earlier v3 sanitize passes used Seed-VC to “unify” the bank toward a centroid. Those passes existed because the bank did not already sound like one stable speaker. They were the wrong repair.

Beard is complete: 118 / 118 spoken lines, packed and deployed.

Identity is still imperfect. On sampled lines the approved English sits **lower** than the Ukrainian original:

| SID | Line | UA F0 | Approved F0 |
|---|---|---:|---:|
| 42465 | The Zone sees right through everyone… | 136.0 | 103.4 |
| 47868 | I would pay… | 97.9 | 94.5 |
| 47881 | He’s a mob boss… | 97.3 | 89.0 |
| 51153 | I wish you could've saved them all… | 99.0 | 75.5 |
| 58498 | Good hunting. | 123.7 | 86.7 |

The clone captured a gravelly male instrument and a paced delivery. It did not reliably keep Beard’s Ukrainian register, especially on short lines. The 15% speed-up changes pace only. It does not restore the missing pitch centre.

Beard still beats the other two approved recipes because the shipped files are one ElevenLabs speaker, full-band enough to keep some 12–16 kHz air (0.017 vs Ukrainian 0.027 on `42465`), and free of a second conversion voice.

### 3.3 Professor Hermann — Pavlo delivery, then Seed-VC

The approved Hermann bank is **not** Hermann’s own ElevenLabs clone. Casting compared the Hermann UA clone against library voices. Pavlo (`5nGIpKQWEmhylnRK4h9b`) won on English delivery. The full-bank script then converted Pavlo onto `canonical_dry_professor_german.wav` with Seed-VC v2, similarity 0.88, wash-clean, loudnorm.

That is a two-speaker pipeline by construction:

1. Pavlo speaks clear English.
2. Seed-VC tries to replace Pavlo with Hermann.
3. Wash-clean tries to hide conversion residue.

The export history shows why this kept failing:

- Light conversion left Pavlo audible under Hermann (`hermann_one_voice`: “Mild similarity leaves C audible under the Ukrainian timbre”).
- Stronger conversion added wash/echo (`hermann_d_deecho`).
- Waveform or spectral averages of dry Pavlo and converted Hermann **kept two speakers** (`hermann_fuse_c_i`: “Averaging C into I kept two speakers”).
- Two-pass conversion drove one proof line down to 96 Hz, well below Hermann’s Ukrainian centre.
- Direct Hermann clones existed (`LLUxTem5GsY1n0VBekhw`, later longest-line clone `l39qMZBR6yzEbXZszWAo`) and were set aside because delivery lost to Pavlo.

On sampled `42084`:

| Take | Median F0 | 8–12 kHz / mid | 12–16 kHz / mid |
|---|---:|---:|---:|
| Ukrainian Hermann | 129.9–136.8 Hz | 0.062 | 0.010 |
| Pavlo delivery | 125.8 Hz | 0.014 | 0.001 |
| Approved B after Seed-VC | 148.8 Hz | 0.029 | 0.000 |
| Vanilla English Hermann | 149.6 Hz | — | — |

Seed-VC moved pitch **away** from Ukrainian Hermann and toward the English dub. Across five Hermann lines the approved F0 error versus Ukrainian ran from −12 Hz to +21 Hz. The conversion also stripped the remaining air band.

Hermann’s bank is complete and installed. Completeness is not the same as “the character’s own voice.” The approved recipe bought clear English by starting from a different man, then asked a vocoder to put Hermann back on top. That is the dual-voice failure mode the later sanitize passes were cleaning up.

Keep-UA still holds at pack time: the Hermann installer states combat / vocal FX stay original Ukrainian. Five `professor_german` keep lines were correctly left unsynthesized.

---

## 4. Method judgments

### 4.1 Chatterbox with Ukrainian timbre lock

**What it got right**

- Canonical dry Ukrainian lock avoided the earlier line-local pause leak, once the lock file was actually used.
- Dropping Ukrainian length-lock fixed mid-clause holes.
- Keep-UA for real grunts stopped invented pain voices.
- On some Skif lines, F0 stayed near the Ukrainian actor and away from the vanilla English dub.

**What it failed**

- English delivery stayed model-bound: fillers, clipped onsets, thin short lines, no controllable pitch.
- `VOICE_GUIDE.md` is a repair manual for those failures, not a solved recipe.
- The Skif bank shipped half-finished.
- Same-family Chatterbox mouths made dialogue partners hard to tell apart. `PROJECT.md` already recorded that speaker-segregation problem.
- Output is vocoder speech with a hard ceiling at 12 kHz on the sampled Skif line.

Chatterbox can still be a local fallback for experiments. It is the wrong production spine for remaining characters.

### 4.2 ElevenLabs for clear English delivery

ElevenLabs is the only engine in this project that has repeatedly produced intelligible, paced, character-tagged English that survived ear review.

It passes the delivery test when:

- the voice is an IVC of the Ukrainian actor, as with Beard;
- tags and stability are fitted to that character;
- the take is judged by ear, including short lines.

It fails the identity test when:

- a library voice such as Pavlo is treated as the character;
- accent tags are asked to do the work of a real clone;
- a clone exists but is abandoned because a library voice reads more cleanly.

Clear English from the wrong speaker is still the wrong speaker. Pavlo-for-Hermann is the example.

ElevenLabs also breaks the “everything stays local” line in `PROJECT.md`. That is a production fact. The later approved banks already depend on the API.

### 4.3 Seed-VC Ukrainian timbre over English delivery

Seed-VC is a zero-shot converter. In this project it was asked to do three different jobs:

1. Pull a delivery voice onto the Ukrainian actor.
2. Unify a bank toward a centroid.
3. Repair leftover source speaker after a light first pass.

Job 1 can move timbre. It does not create a new performance. The source speaker’s timing, mouth, and often pitch remain. If conversion is light, both speakers are audible. If conversion is strong, the vocoder wash appears. Hermann’s own scripts document both outcomes.

Job 2 is how Beard’s sanitize passes started. Unifying toward a centroid of already-synthetic lines does not recover the Ukrainian actor. It makes the synthetic bank more internally consistent, which can hide line-to-line drift while moving the whole bank further from the game voice.

Job 3 is a second vocoder pass. Two-pass Hermann proofs changed pitch and did not produce a cleaner character.

Seed-VC output in the approved Hermann path is 22.05 kHz internally, then resampled to 48 kHz. The sampled approved Hermann line has **zero** 12–16 kHz energy. That is vocoder bandwidth, not Hermann’s studio recording.

Use Seed-VC only as a last-resort identity repair after a same-speaker take has already failed ear review, and only with dual-voice and bandwidth checks. Do not make it the default second stage.

### 4.4 Dual-voice failures, echo, and sanitize passes

The Hermann folder sequence is a record of trying to edit a two-speaker file into one speaker:

| Pass | Intent | Result recorded in the export |
|---|---|---|
| Light Seed-VC | Keep delivery, add Hermann chest | Source speaker remained |
| Stronger Seed-VC | Kill leftover source | Wash / echo |
| De-echo blends | Mix dry delivery back in | Reintroduced the first speaker |
| Wash-clean / isolator | Pull residual wash down | Cosmetic; identity still converted |
| Wave / spectral average | Fuse two takes | Two speakers remained |
| Second conversion | Drop leftover source | Extra vocoder damage, pitch collapse on proof |
| Beard-style sanitize on Hermann N | EQ, centroid VC, de-ess | Another conversion on top of conversion |

Sanitize can reduce hiss, sibilance, and loudness jumps. It cannot turn Pavlo-plus-Hermann into Hermann. Averaging two voices is especially unsafe: the ear hears chorus or a third hybrid, which is exactly the dual-voice failure.

The correct sanitize rule is preventive: **start from one speaker.** If a take needs a second conversion to become the character, the take is not ready.

### 4.5 Combat and vocal FX stay Ukrainian

This rule is correct. Chatterbox invented pain when asked to speak grunts. Vanilla English grunts are the wrong actor. The Ukrainian original is the same body as the spoken lines.

Keep the tightened stem rules in `speak_all.py`: real grunt / pain / death / effort / laugh stems stay UA; spoken combat banter still gets English. Do not reopen broad “combat” matching.

### 4.6 Glottis, including the intended profile-only rule

The intended later rule is the right architecture:

> Use the voice files only to build a character profile. After that, speak lines from the profile alone.

That rule matches the character-voice test. A profile is one anatomy and one set of speaking habits. Profile-only speech cannot leak a second neural speaker, and it does not need the original wav at line time.

Current Glottis work does not yet satisfy that rule in practice.

**What exists**

- `D:\glottis` is a physical / hybrid speech engine: parametric waveguide speech, clone-to-`.glottis`, optional diphone / unit banks, convert, copy-synth, Slavic accent preset, Ukrainian alignment support.
- `v5_cosyvoice/build_glottis_profiles.py` concatenated every available Ukrainian and vanilla English line per character and cloned a profile. 713 character folders exist. Manifest rows: 1395 ok, 103 failed at least once.
- Preview speech is parametric: `--load-profile` + `--engine parametric` + the same sentence, “The Zone is quiet tonight.”
- `D:\glottis\profiles\skif_uk.glottis` and `skif_en.glottis` are richer than the bulk clones: vowel tables, consonant tables, source wavetables, linked unit banks.

**Why current Glottis speech is not the character**

1. **Bulk clones are shallow.** Clone calls used `opt_steps=0` and `gpu_fit=false`. Many fitted values sit on defaults or clamps: `age_years=32` on Skif, Beard, and Hermann; `jitter_amount=0.02` and `shimmer_amount=0.04` on those same profiles; `palatal_vault`, `sibilant_sharpness`, and `larynx_height` often 0.
2. **English profiles were built from vanilla English game audio.** `professor_german_en` has F0 159 Hz and tract 16.72 cm. `professor_german_uk` has F0 147.5 Hz and tract 17.24 cm. Those are different mouths. The vanilla English actor is the dub the mod is replacing. An English Glottis profile cloned from that dub is the wrong identity.
3. **Parametric previews fail the artifact test.** On the three approved characters, Glottis UK/EN previews have almost no 8–12 kHz energy (`0.001` vs `0.06–0.17` on real speech) and no usable 12–16 kHz air. They are short, loud, and dull. That is vocoder / formant speech, not the game actor.
4. **Profile-only speaking is not what the richer Skif banks do.** `skif_uk.glottis` links `unit_bank=D:\glottis\banks\skif_uk.gbank`. Auto engine can speak from recorded units. That can sound more human, and it also violates the later rule if those units remain required at speak time. Unit banks are legitimate **profile-building material**. They should not be a hidden second voice source in production.
5. **Conversion tests did not preserve approved Hermann.** In `exports/glottis_hermann_test`, converting the approved B line changed F0 behaviour and raised spectral centroid from ~2777 to ~3131. Copy-synth and convert are analysis tools until they pass an ear check against the Ukrainian original.
6. **Docs lag the engine.** `D:\glottis\docs\PLAN.md` still stops at the early physical-synth phases. The CLI already has banks, accents, audit, and speaker builds. Process decisions should follow the current CLI and the actual wavs, not the short roadmap.

Glottis is the right destination because it can, in principle, store one character and speak new English without a neural clone or a second conversion. It is not the current production engine.

---

## 5. Process defects around the methods

These are production defects, separate from engine quality.

1. **No single recipe.** Three approved characters, three pipelines. The next character has no binding rule.
2. **Stale canon.** `PROJECT.md`, `VOICE_GUIDE.md`, `speak_all.py`, and listen-site method panels still teach Chatterbox as current. Anyone following the docs will rebuild the wrong bank.
3. **Skif was packed unfinished.** Defaults such as “Hello.” are pending. A player-character approval that omits greetings is not a finished voice.
4. **Queue holes.** 1075 Skif synth lines are outside `queue.json`. Inventory and queue are not the same scope.
5. **Listen / inventory drift.** `voice_inventory.csv` still shows almost no Skif `spoken_on_disk=yes`. Progress pages dated 2026-12-20 still describe Chatterbox. Listen-site policy says show only the current approved voice; the method text on those pages does not match the approved Beard/Hermann banks.
6. **Approval criteria drifted.** Skif was approved on Chatterbox timbre. Beard was approved on raw ElevenLabs quality. Hermann was approved on a hybrid after dual-voice repairs. The pass test was not held constant.
7. **Sanitize became a habit.** Once conversion artifacts appeared, the process added DSP and more conversion instead of changing the source speaker.
8. **Glottis bulk clone mixed languages and actors.** Ukrainian profiles and vanilla-English profiles were both saved as character profiles. Only the Ukrainian profile can represent the actor.
9. **Local-only claim vs ElevenLabs banks.** The approved Beard and Hermann voices are cloud-generated. The process docs still say everything stays local.

---

## 6. Best current path

Use this for the next character, and for any Skif rebuild. Do not invent a fourth hybrid unless the first three steps fail ear review.

### 6.1 One character, one speaker

1. Collect clean Ukrainian speech from that actor only. Prefer dry, mid-length lines with varied vowels. Keep intro and gameplay if they are the same person (`german` + `professor_german` already share one Hermann profile).
2. Build one ElevenLabs IVC from those Ukrainian lines.
3. Write a short casting sheet for **that clone only**: pace, age, grit, authority, warmth. Tags describe the character. They do not import a library voice.
4. Proof 6–10 lines that stress the character: a greeting, a long explanation, a question, an angry line, a quiet line.
5. Ear-check against the Ukrainian original first, then against vanilla English. Vanilla English is the dub to beat, not the identity target.
6. If the clone already sounds like the actor speaking English, generate the full bank with `eleven_v4`, then apply only light DSP in the Beard C class: mild denoise, small shelf, soft compression, loudnorm. Change speed only if the whole bank is systematically slow or fast.
7. Reject Seed-VC, centroid unify, waveform average, and second-pass conversion unless a same-speaker take has failed identity and a conversion proof beats the raw clone on identity **and** still sounds like one voice.
8. Keep combat / vocal FX as Ukrainian originals.
9. Do not pack until high-visibility lines, including short greetings, are in the bank and have passed ear review.
10. Update `PROJECT.md`, `VOICE_GUIDE.md`, and the listen-site method panel to the recipe that actually shipped.

### 6.2 What to do with the three approved characters

- **Beard:** keep the current bank as the playable voice. The remaining identity gap is register, especially short lines. Any Beard redo should stay on the same IVC and fix delivery/pitch, without Seed-VC.
- **Hermann:** treat the installed Pavlo→Seed-VC bank as a playable compromise. It is complete, and it is not Hermann’s own unconverted voice. A later Hermann pass should start from a Hermann IVC and beat Pavlo on delivery, or keep Pavlo only if a conversion proof is truly one voice. The current dual-voice history says that bar was hard to clear.
- **Skif:** the Chatterbox pack is a partial bank. Do not call Skif finished. Finish coverage only after choosing the recipe. The unused Skif IVC proof is the first thing to re-ear against the Chatterbox takes and the Ukrainian original.

### 6.3 Acceptance gate for any new bank

A character bank is approvable only when:

- every spoken line is present;
- short lines pass ear review;
- A/B against Ukrainian original keeps identity and personality;
- accent is the actor’s English, not a library stereotype pasted on;
- no line has a second voice, wash, chorus, or obvious vocoder ceiling;
- keep-UA lines are untouched Ukrainian originals;
- the listen site shows that bank only, and the method text names the real recipe.

Whisper word match is a content check. It is not this gate.

---

## 7. Path worth building toward

Build Glottis until profile-only speech can pass the same gate.

### 7.1 Profile construction

1. Build **one Ukrainian profile per actor** from Ukrainian game audio. Alias shared ids (`german` → `professor_german`).
2. Use vanilla English audio only as a cadence / English-duration reference, never as the identity source.
3. Fit more than the current bulk clone: iterative optimize, and keep vowel / consonant / source tables when the clone can support them.
4. Store accent as articulatory setting and vowel targets derived from the Ukrainian actor, then speak English phonemes through that setting. `--accent slavic` is a preset, not a character.
5. Use recordings to **fit** the profile. After the profile is saved, line synthesis loads the `.glottis` file only.
6. If a unit bank is built, treat it as optional profile evidence. Production speech should still be possible from the profile alone. If unit playback is required for quality, the later rule is not yet met.
7. Re-clone after the long-reference crash is gone. Beard’s first Ukrainian clone panicked on an out-of-range index and was later chunk-averaged. Averaged chunk profiles are a workaround, not a finished identity.

### 7.2 Speaking and review

1. Speak proof lines from `--load-profile` with `--engine parametric` first. That is the true profile-only test.
2. Compare with the Ukrainian original on identity, accent, delivery, and personality.
3. Fail any take with missing sibilant air, buzzy formants, or a generic narrator mouth.
4. Only after profile-only proofs pass, generate a character bank. Do not pack Glottis audio into the game before that.
5. Keep Glottis convert / copy-synth as measurement tools. They are not a back door for reprocessing ElevenLabs banks.

### 7.3 Why this is the destination

ElevenLabs can make a usable English performance now. It still depends on a cloud clone, and Hermann showed how quickly the process slides into a second speaker. Glottis profile-only speaking is the path that can keep one anatomy, one accent setting, and one delivery model, with no neural vocoder and no conversion residue. The current previews show how far that path still has to go. The architecture is still the one that matches the character-voice test.

---

## 8. Recommended operating rules

1. Judge every method by whether the output is the character’s own voice.
2. Prefer one speaker from the first sample. Repair passes are a warning, not a workflow.
3. Use ElevenLabs IVC + `eleven_v4` + light DSP as the current production path.
4. Keep Chatterbox for local experiments only.
5. Keep Seed-VC off the default path.
6. Keep combat and vocal FX Ukrainian.
7. Finish Skif coverage only under the chosen recipe.
8. Treat Hermann’s installed bank as complete and identity-compromised.
9. Build Glottis profiles from Ukrainian audio, then speak from the profile alone.
10. Rewrite the process docs so they describe the recipe that is actually approved.

---

## 9. Evidence notes

- Docs read: `v5_cosyvoice/docs/PROJECT.md`, `VOICE_GUIDE.md`, `docs/CHARACTERS.md`, listen-site copies of the same, Glottis `README.md` / `SPEC.md` / `PLAN.md`.
- Export READMEs read for every Hermann and Beard folder under `v5_cosyvoice/exports/`, plus `skif_hermann_el_proof`.
- Scripts checked include `speak_all.py`, Beard/Hermann generate and install scripts, Seed-VC proof scripts, sanitize / de-echo / fuse scripts, and `build_glottis_profiles.py`.
- Installed packs confirmed in `dist/votz_spoken` and the live `~mods` folder. This pass did not modify them.
- Coverage counted from `voice_inventory.csv`, `queue.json`, and `spoken_all`.
- Acoustic checks used existing wavs only: F0, spectral centroid, high-band energy, and a coarse dual-peak probe. Dual-peak scores were noisy even on some vanilla files, so dual-voice conclusions lean on the project’s own ear notes and export READMEs, with spectra used for bandwidth and identity drift.
- No new game audio was generated. No game banks were changed. Nothing was committed.
