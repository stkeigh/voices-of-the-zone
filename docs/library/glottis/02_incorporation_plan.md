# Glottis incorporation plan

Practical plan for putting every useful part of Glottis into the S.T.A.L.K.E.R. 2 English voice mod. This is a work plan only. Game banks, production audio, vanilla paks, and shipped `zzzzz_` override packs stay unchanged.

Quality bar: **players should hear the character, not a vocoder.** If a Glottis render sounds like a synthesizer, a WORLD resynthesis, or a second actor, it stays in the lab.

## 1. What stays in production

Finished-character speech currently ships on this path:

1. ElevenLabs English delivery (`eleven_v4`, expression tags as needed).
2. Seed-VC onto that character’s Ukrainian timbre (`canonical_dry_{speaker}.wav` where it exists).
3. Wash-clean, then `loudnorm` (Hermann approved chain: `I=-16:TP=-1.5:LRA=9`).
4. Pack as `zzzzz_` overrides. Vanilla GOG paks are never modified.

Combat and vocal FX stay original Ukrainian. Keep-UA rules still apply: true grunts, pain, death, laughs, empty stage directions, and non-verbal lines with no spoken words.

Beard’s installed bank is a nearby approved variant (ElevenLabs v4 + light DSP, no Seed-VC). Treat that as a finished-character exception, not as a reason to skip Seed-VC on characters whose approved proof used Ukrainian timbre transfer.

`v5_cosyvoice/docs/PROJECT.md` still describes the older Chatterbox Spoken path. Use the ElevenLabs → Seed-VC → wash-clean → loudnorm chain as the current approved path for finished characters.

Glottis joins this pipeline as a **measurement, identity, pronunciation, and later repair** tool. It does not take over delivery until a held-out listen proves the character is still in the recording.

## 2. What is already on disk

| Asset | Location | What it actually is |
|---|---|---|
| Current Glottis CLI | `D:\glottis\target\release\glottis-cli.exe` (2026-12-24) | Use this binary. |
| Older work-tree CLI | `D:\Stalker2_VoiceMod_Work\v5_cosyvoice\glottis_profiles\_bin\glottis-cli.exe` (2026-12-21) | Stale. Do not use for new work. |
| Bulk clone profiles | `v5_cosyvoice/glottis_profiles/{character}/{character}_{uk,en}.glottis` | Anatomy + habits only (63 lines). No vowel table, no consonant table, no glottal wavetables, no `unit_bank`. Built by concatenating **every** available line, including keep-UA / FX. |
| Bulk clone manifest | `v5_cosyvoice/glottis_profiles/manifest.csv` | 1,498 rows: 1,395 ok, 103 fail. 100 fails are `WinError 2` (CLI missing mid-run). Beard UK and Brodaga UK panicked on long concatenations, then succeeded via 240 s chunk averaging. |
| Inventory behind those clones | `v5_cosyvoice/glottis_profiles/inventory.json` | 26,471 rows, 712 characters with UK audio, 683 with EN audio. Generic faction speakers (`general_army`, `general_bandits`, …) have no resolved wavs. |
| Rich Skif profiles | `D:\glottis\profiles\skif_uk.glottis`, `skif_en.glottis` | Full VoiceProfile: vowels, consonants, pause, glottal source, linked unit bank. These are the right shape. |
| Skif corpora | `D:\glottis\corpora\skif_en` (3,092 wav + 3,092 txt), `skif_uk` (3,009 wav + 3,009 txt) | 48 kHz mono PCM. **No `lab/` alignments.** Forced alignment is required. |
| Skif banks | `D:\glottis\banks\skif_en.gbank` + `skif_en.gwav`; `skif_uk.gbank` **without** `.gwav` | English bank can do real-waveform PSOLA. Ukrainian bank currently falls back to WORLD. |
| Studio / CMU banks | `studio_*_fullband.gbank`, `us_male_rms.gbank`, `us_female_slt.gbank` | Alignment bootstraps and contrast only. Never a Zone character. |
| Canonical dry UA refs | `intro_cutscene/locked_profiles_v2/canonical_dry_pc.wav`, `canonical_dry_professor_german.wav` | Seed-VC identity targets. |
| Earlier Glottis proofs | `v5_cosyvoice/exports/glottis_hermann_test/`, `glottis_english_match/`, `glottis_vowel_table/` | Short probes. Converted clips keep source duration; they still need an ear check against the approved line. Do not treat them as a ship decision. |
| Speaker roster | `docs/library/speaker_roster.csv` | 720 speaker ids. `pc` has 3,092 lines. |

Inventory split for Skif (`pc`): 3,019 `synthesize_english`, 73 `keep_ukrainian_original`. The Skif English corpus currently contains **all** 3,092 wavs, including those 73 keep lines. Several keep rows still contain real spoken English (`What happened to the courier?`, `Need a medkit?`). Corpus builds must follow the inventory action, then a listen, not the folder dump.

`skif_uk` has 193 empty transcripts. Empty text is skipped by the bank builder, so those wavs never enter the unit bank until transcripts are filled or the clips are dropped on purpose.

## 3. How Glottis should be used

Use Glottis in this order of trust:

1. **Clone / profile** — measure who the speaker is.
2. **Pronunciation + director markup** — control what is said and how hard it is said, still on the approved delivery path.
3. **Unit bank from that speaker’s own lines, rendered with PSOLA** — only path that can sound like recorded speech.
4. **Conversion** — only as an A/B against Seed-VC.
5. **Profile-only / parametric / WORLD speech** — lab probes. Not a ship candidate.

CLI rules for every new render:

- Pin `D:\glottis\target\release\glottis-cli.exe`.
- Always pass `--load-profile` for a character, or `--engine parametric` when probing anatomy.
- Always pass an explicit `--bank` when using units. Never rely on auto-discovery of `banks/*.gbank`. A bare `--profile male --text ...` from `D:\glottis` will speak with `us_male_rms` or a studio bank.
- Prefer `--vocoder psola` for any unit-bank listen that might be compared with production. `--vocoder world` is a diagnostic ceiling, not a character voice.
- Never pass `--accent uk`. In Glottis, `uk` means Received Pronunciation. `--accent slavic` is a Dark Slavic caricature (strong tongue backing, dropped larynx). Ukrainian identity comes from the speaker’s own lines, not from that preset.
- Write outputs under `D:\Stalker2_VoiceMod_Work\v5_cosyvoice\exports\glottis_lab\...`. Do not write into `spoken_all`, `~mods`, or vanilla pak folders.

## 4. Clone

### What clone is for

`--clone` / `--build-speaker` fits a `.glottis` profile: tract length, F0, breathiness, vowel formants, fricative spectra, pause median, and (on the current CLI) glottal wavetables. That profile is the character fingerprint used later for Seed-VC target checks, speaker-contrast reports, conversion targets, and unit-bank metadata.

Clone works best on **3–30 seconds of clean speech**. `--build-speaker` already caps clone audio at about 42 seconds of clips. The bulk script concatenated every line (Skif UK ≈ 10,341 s) and then cloned that monster wav. That is the wrong reference: FX, shouts, radio, and hour-long concatenations smear F0 and formants, and long refs have already panicked the older CLI.

### What to rebuild

Do **not** rebuild the 712-character bulk dump first. Rebuild identity for characters that matter, from cleaned speech.

For each priority speaker (`pc`, then Hermann / Beard as finished references, then the main-cast list in `CHARACTERS.md`):

1. Build two speech-only corpora from `voice_inventory.csv`:
   - `{speaker}_uk_speech`: `uk_orig_wav` + Ukrainian text, **speech lines only**.
   - `{speaker}_en_vanilla_speech`: vanilla English wav + English text, speech lines only. This is often a **different actor**. Label it as vanilla EN, never as the Ukrainian character.
2. Drop keep-UA, empty text, stage-direction-only, and clips shorter than ~0.4 s.
3. Prefer dry, mid-length dialogue (2–9 s) for the clone window. `--build-speaker` already skips clips under 0.2 s and stops near 42 s.
4. Run `--build-speaker`, not the all-lines concatenator.

Example shape (lab output only):

```bat
D:\glottis\target\release\glottis-cli.exe --build-speaker D:\Stalker2_VoiceMod_Work\v5_cosyvoice\glottis_lab\corpora\pc_uk_speech D:\Stalker2_VoiceMod_Work\v5_cosyvoice\glottis_lab\profiles\pc_uk.glottis D:\Stalker2_VoiceMod_Work\v5_cosyvoice\glottis_lab\banks\pc_uk.gbank --bank-name pc-uk --align-from D:\glottis\banks\studio_male_fullband.gbank --align-passes 2 --optimize-steps 8 --sample-rate 48000
```

`--optimize-steps 8` is enough for a first identity pass. `16` is the README demo value; use it only if the 8-step profile still misses F0 or vowel targets on held-out lines.

Keep the existing bulk profiles as a coarse roster (F0 / tract scatter). Do not drive synthesis from them. They lack measured vowels and a linked bank, so `--load-profile pc_uk.glottis --engine parametric` speaks generic formant speech with Skif’s pitch, not Skif’s mouth.

### Identity checks after clone

Record, per speaker and language:

- median F0 and 10–90% range
- tract length
- vowel table coverage (how many of the speaker vowels have counts)
- whether glottal wavetables were stored
- preview wav of a fixed line: `The Zone is quiet tonight.`

Reject a clone if F0 is an octave off, if the preview is a different sex or age from the dry UA reference, or if the English vanilla clone and the Ukrainian clone are treated as the same person without an ear check. Vanilla EN Skif and Ukrainian Skif are not automatically the same mouth.

Hermann’s bulk UK clone reported F0 147.5 Hz. A one-line English clone in `glottis_vowel_table/hermann_en.glottis` reported 246.98 Hz. That spread is a clone-hygiene problem, not a character trait. Canonical dry UA audio wins over a one-line clone.

### Grafting

Voice Algebra (`--graft-tract`, `--graft-folds`, `--graft-habits`) is useful later if a Ukrainian tract must carry English speaking habits. Do not graft a studio narrator onto Skif. If grafting is tried, graft **within one character**: Ukrainian folds + Ukrainian tract, English pause/rate only after a listen.

## 5. Profile-only speech

`--load-profile ... --engine parametric --text ...` speaks from anatomy, habits, and cloned glottal tables. It is the right tool for:

- confirming a rebuilt profile still sounds like the same person as the dry UA wav
- checking that two NPCs are not the same instrument (the “one Zone mouth” problem)
- generating a cheap contrast reel before any unit-bank work

It is the wrong tool for shipping dialogue. Parametric speech is a physical synthesizer. Even a good clone will read as a vocoder next to ElevenLabs + Seed-VC.

Lab protocol:

1. Render the same sentence from the rebuilt UA profile, parametric only.
2. Play it against `canonical_dry_{speaker}.wav` and one approved English production line.
3. Pass only if a listener can name the character **and** does not describe the clip as synthetic. Expect most parametric clips to fail this bar. That failure is useful: it tells us clone is an identity meter, not a mouth.

`--engine parametric` must be explicit. A profile with a linked `unit_bank=` will otherwise speak from that bank.

Do not pack parametric wavs. Do not loudnorm them into the listen site’s Ready tab.

## 6. Unit banks built from that speaker’s own lines

This is the only Glottis speech path that can meet the quality bar, and only when three things are true:

1. The units come from **that speaker’s own recordings**.
2. Playback uses the companion `.gwav` and **TD-PSOLA**, not WORLD.
3. The language of the bank matches the language being spoken.

### Two different “own lines”

| Bank | Source | Can speak | Identity |
|---|---|---|---|
| `{speaker}_uk` | Ukrainian game lines of that speaker | Ukrainian | The Zone character |
| `{speaker}_en_vanilla` | Vanilla English game lines | English | Often the English dub actor, **not** the Ukrainian character |
| `{speaker}_en_approved` | Approved ElevenLabs → Seed-VC English lines, after a character is finished | English | The shipped VotZ character |

`D:\glottis\banks\skif_en.gbank` is a vanilla English Skif bank. It is valuable for cadence, coverage, and “what vanilla EN Skif sounds like.” It is not Ukrainian Skif. Shipping it as VotZ Skif would replace the character the mod is trying to keep.

`D:\glottis\banks\skif_uk.gbank` is Ukrainian Skif, but it has no `.gwav`, so playback is WORLD vocoder. Rebuild it with the current CLI so the waveform pool is written.

### Corpus rules

Build banks from cleaned corpora, not from the current Skif dumps as-is.

- Speech lines only. Keep-UA stays out of the English speech bank.
- Fill or drop empty transcripts (`skif_uk`: 193 empty; `skif_en`: 6 empty). The builder skips empty text.
- No `lab/` files exist, so pass `--align-from`. For Ukrainian, bootstrap from `studio_male_fullband.gbank` or `studio_female_fullband.gbank` by sex, then let `--align-passes 2` self-align. Ukrainian G2P is in Glottis; still spot-check alignment on 10 lines before trusting the bank.
- After the first successful Ukrainian bank for a male and a female speaker, later Ukrainian banks can `--align-from` that speaker-sex Zone bank instead of a US studio bank.
- `--bank-max-variants 0` (full-corpus contiguous Multisyn) is the right default. Coverage matters more than a small diphone set.
- Write `.gbank` and `.gwav` together. If `.gwav` is missing or does not match, stop. Do not accept WORLD as a substitute.

### Held-out resynthesis before any new English

For each rebuilt bank:

```bat
D:\glottis\target\release\glottis-cli.exe --load-profile ...\pc_uk.glottis --engine diphone --bank ...\pc_uk.gbank --vocoder psola --audit-corpus ...\pc_uk_speech --audit-lines 12 --audit-out ...\audit_pc_uk --sample-rate 48000
```

`--audit-corpus` removes each test line from unit selection, resynthesizes the text, and writes real / copy-synth / WORLD / PSOLA wavs. Listen to PSOLA first.

Pass bar for a **same-language** bank (Ukrainian text from Ukrainian units, or later approved-English text from approved-English units):

- PSOLA is closer to the real line than WORLD.
- No splice clicks, no metallic 2–5 kHz haze, no dropped words.
- The speaker is still identifiable with eyes closed against the dry UA reference.
- Audit grade is not used as a ship vote by itself. Ear wins. Audit FAIL is an automatic hold.

English text spoken from a Ukrainian bank will miss English diphones. Do not use the Ukrainian bank as an English TTS engine.

### When an English unit bank becomes useful

Only after a character’s approved English bank exists:

1. Export the approved wavs + English text into `{speaker}_en_approved`.
2. Build a PSOLA bank from those takes.
3. Use it for **repair and pickup lines**, not for replacing the approved bank wholesale.
4. A pickup line ships only if it matches neighbouring approved lines in identity, noise floor, and loudness.

Until that approved English corpus exists, Glottis English unit speech stays in the lab.

Vanilla EN banks can still be built for cadence measurement: compare vanilla EN duration and pause median with the Ukrainian speaker, then feed those numbers back into ElevenLabs pacing. That is a guide, not a voice.

## 7. Conversion

Glottis `--convert` keeps source timing and re-synthesizes through the target anatomy: YIN pitch, formants, area trajectories, then the physical tract. That preserves acting better than text-to-speech, and it also puts a vocoder in the path. Seed-VC is the approved converter because it keeps more of the delivered waveform.

Use Glottis conversion only as a lab A/B:

| Source | Target profile | Compare against |
|---|---|---|
| ElevenLabs English delivery | rebuilt `{speaker}_uk.glottis` | Seed-VC of the same delivery onto `canonical_dry_{speaker}.wav` |
| Approved finished line | same UA profile | the approved line itself (identity conversion should not wander) |
| Vanilla EN line | UA profile | dry UA reference + approved English line |

Pass bar: converted clip is still the Ukrainian character, words stay intact, and a listener prefers it to Seed-VC **or** cannot hear a vocoder. If Seed-VC wins, Seed-VC stays.

`--copy-synth` is a diagnostic. WORLD copy-synthesis of a Ukrainian line shows the vocoder ceiling. If copy-synth already sounds synthetic, conversion through the same family of DSP will not save it.

`--pipe-convert` is for live mic experiments. It has no role in bank production.

Do not convert combat FX. Those lines stay original Ukrainian wavs.

Existing proofs in `exports/glottis_hermann_test` and `exports/glottis_english_match` should be re-listened under this bar. Converted files matching source duration only proves timing was kept.

## 8. Director and emotion

Director controls that are useful now, on lab renders and as notes for ElevenLabs tags:

- Inline tags: `[pause:…]`, `[breath]`, `[stress]`, `[whisper]`.
- `--emotion` presets: `neutral`, `authority`, `whisper`, `shout`, `exhausted`, `terrified`.
- Biometrics that map to Zone states: `--adrenaline`, `--hydration`, `--clench`, `--congestion`.
- `--mic intimate` vs default, if a close dialogue line needs a drier mouth than a shout.

Use them to **describe** a line, then put the acting into the ElevenLabs prompt. Example: a tired hub line can be tagged exhausted in the lab, then delivered by ElevenLabs with matching style tags, then Seed-VC’d as usual.

Do **not**:

- replace combat shouts, pain, or death with `--emotion shout` / `[grunt]` / `[gasp]`
- run `--emotion singing`, `--gas helium`, syrinx, kargyraa, binaural, or 3D distance on gameplay VO
- apply `--accent slavic` as a substitute for Ukrainian timbre
- let director change loudness so far that the line no longer matches the scene’s other speakers

`--export-track` / `.gtrack` and `--capture-score` / `.mscore` are editing tools for a later pickup-line pass. They are not needed to finish current characters.

Emotion is allowed on Glottis lab speech only after identity is stable. Acting on the wrong mouth is still the wrong mouth.

## 9. Pronunciation

Glottis English G2P plus a 6,254-word exception lexicon already knows `skif`, `stalker`, `zone`, `hermann`, `jupiter`. It does **not** know most Zone names. Spot-check misses include `chornobyl`, `chernobyl`, `pripyat`, `sidorovich`, `korshunov`, `richter`, `strelok`, `faust`, `gonta`, `monolith`, `artifact`, `anomaly`, `sircaa`, `zaton`, `yanov`, `bloodsucker`, `controller`.

Work:

1. Extract proper nouns and creature names from `voice_inventory.csv` English text.
2. Write `v5_cosyvoice/glottis_lab/zone_pronunciation.tsv` with word, IPA-like phone string, and stress.
3. Before any Glottis TTS or alignment, rewrite those tokens to a spelling the G2P already handles, or add them to Glottis later. Until Glottis grows a user lexicon flag, a pre-pass rewrite is enough.
4. Ukrainian G2P is for **aligning Ukrainian corpora**, not for speaking gameplay English.
5. Heteronyms and numbers still need a listen: `read`, `lead`, `2014`, radio call-signs.

Pronunciation failures are cheap to catch and expensive in game. A wrong `Sidorovich` is a redo even if the timbre is perfect.

ElevenLabs remains the pronunciation authority for shipped lines. Glottis G2P is the checker and the aligner.

## 10. QA

Every Glottis lab batch gets the same four checks. Nothing moves toward a pack without them.

### Automatic

- File exists, 48 kHz mono, duration > 0.2 s, peak not clipped.
- `--audit` on the clip; `--compare-ref` when a same-line real wav exists.
- `--audit-corpus` for any new unit bank, 12 held-out lines, `--audit-out` wavs kept.
- Whisper (or the existing Spoken verifier) for dropped content words on any English render that might be heard outside the lab.
- Identity numbers vs the rebuilt UA profile: F0 within about 1 semitone of the dry reference median, no octave jumps.

Audit metrics that matter for the vocoder bar:

- 2–5 kHz spectral flatness (vocoder haze)
- splice spikes per second
- MCD vs the real same-language line
- formant peak-to-valley (muffled vowels)

### Ear

Listen in this order, same headphones, loudness-matched:

1. Dry Ukrainian reference
2. Approved production English line, if one exists
3. Glottis candidate
4. Vanilla English line, as contrast only

Mark:

- **Character** — yes / no
- **Vocoder** — none / slight / obvious
- **Words** — intact / damaged
- **Use** — lab only / repair candidate / reject

A line with obvious vocoder, or a line that sounds like vanilla EN Skif instead of Ukrainian Skif, is a reject even if Whisper passes.

### Scene check

The live finding still holds: two processed voices in one conversation can blur into one Zone mouth. After any Glottis identity change, play a two-hander (Skif + Hermann, Skif + Beard). If the mouths collapse, the candidate fails even if each clip is clean alone.

### What QA does not do

QA does not authorize a pack. Packing stays on the current `zzzzz_` path, and only after the existing ear-review Good marks. This plan does not deploy.

## 11. What Glottis should not replace yet

Leave these on the current path until a later proof beats them on the quality bar:

| Job | Keep using | Why Glottis waits |
|---|---|---|
| English delivery for finished characters | ElevenLabs `eleven_v4` | Parametric and even diphone English from vanilla banks do not yet sound like the character speaking English. |
| Ukrainian timbre on that delivery | Seed-VC onto canonical dry UA | Glottis `--convert` re-synthesizes; vocoder risk is structural. |
| Cleanup and level | wash-clean + loudnorm | Already approved. |
| Combat, pain, death, laughs, true non-verbal | original Ukrainian wav | Director FX would invent a new actor. |
| Game install | `zzzzz_` overrides only | Vanilla paks stay untouched. |
| Lip sync | existing ACL / face retime path | Glottis does not own face animation. |
| Low-visibility NPC fill | current queue, character by character | A vocoder crowd is worse than unfinished text. |
| Studio / CMU banks | alignment bootstrap and contrast | Foreign mouths. |
| Bulk 712-speaker clone dump | coarse F0/tract table only | Incomplete, anatomy-only, polluted by FX, stale CLI. |

Also leave unused, for this mod: GPU FDTD, binaural 3D, gas/material metamaterials, age extremes, singing, live mic pipe, browser studio.

## 12. Order of work

Do these in order. Do not start a later step to “see how it sounds in game.”

### Step 0 — Lab fence

- Create `v5_cosyvoice/glottis_lab/{corpora,profiles,banks,renders,audit}`.
- Pin the 2026-12-24 CLI.
- Copy no Glottis wav into `spoken_all` or `~mods`.

### Step 1 — Clean Skif corpora

- From inventory, write `pc_uk_speech` and `pc_en_vanilla_speech`.
- Resolve empty transcripts.
- Keep a sidecar list of excluded keep-UA sids.
- Repeat later for Hermann and Beard as finished-character references.

### Step 2 — Rebuild identity profiles

- `--build-speaker` for Skif UK first.
- Confirm `.glottis` contains vowels, consonants, pause, source tables, and `unit_bank=`.
- Confirm `.gwav` exists beside the Ukrainian bank.
- Preview parametric speech only as an identity check.

### Step 3 — Ukrainian held-out listen

- `--audit-corpus` + PSOLA on Skif UK.
- Pass: PSOLA resynthesis is recognizably Skif, no vocoder haze.
- Fail: fix alignment / corpus hygiene; do not proceed to English unit speech.

### Step 4 — Pronunciation list

- Zone names and creatures from Skif English text first, then the main cast.
- Rewrite pass for any future Glottis English render.

### Step 5 — Vanilla EN bank as contrast, not identity

- Rebuild Skif vanilla EN speech bank with PSOLA if a cadence/contrast reel is needed.
- Label every render `vanilla-en-actor`.
- Measure pause median and duration vs Ukrainian Skif; feed pacing notes to ElevenLabs if useful.

### Step 6 — Conversion A/B against Seed-VC

- Take 8–12 Hermann or Skif lines that already have ElevenLabs delivery and an approved Seed-VC result.
- Convert the delivery with the rebuilt UA profile.
- Ear-rank against Seed-VC. Seed-VC stays unless Glottis wins cleanly.

### Step 7 — Director notes for delivery

- For the same probe lines, try `[pause]`, `[breath]`, light `--emotion`.
- Translate anything that helps into ElevenLabs tags.
- Do not ship the Glottis render.

### Step 8 — Approved-English unit bank, after a character is finished

- Only for repair/pickups.
- Same PSOLA + held-out + two-hander bar.
- Pack only through the existing override path, after ear-review Good.

### Step 9 — Next speakers

- Main cast with dry UA refs and enough speech lines (Richter, Scar, Strelok, Faust, Sidorovich, Beard, Gonta, Korshunov, Dalin, Kalyna).
- Then named bandits.
- Generic `general_*` speakers wait until their wavs resolve.
- Speakers with fewer than ~8 clean speech lines get a clone fingerprint only. No unit bank.

## 13. Per-character recipe

For each speaker that reaches Step 9:

1. Speech-only UK corpus from that speaker’s own Ukrainian lines.
2. `--build-speaker` → `{speaker}_uk.glottis` + `{speaker}_uk.gbank` + `.gwav`.
3. Parametric preview vs `canonical_dry_{speaker}.wav` if it exists, else vs a dry UK concat of 3–6 mid lines.
4. PSOLA held-out audit in Ukrainian.
5. Production English stays ElevenLabs → Seed-VC (or the character’s already approved variant) → wash-clean → loudnorm.
6. Optional: Glottis conversion A/B on a handful of lines.
7. After the English bank is approved, optional `{speaker}_en_approved` PSOLA bank for pickups.
8. Combat / FX unchanged.

Sticky identity: one profile and one bank per speaker id. Do not clone Skif onto dialogue partners. NPC contrast is the point.

## 14. Practical risks

- **Wrong actor.** Vanilla English banks and `--accent uk` (RP) both pull away from Ukrainian Skif.
- **Vocoder.** WORLD, copy-synth, parametric, and physical convert all fail the player bar until a listen says otherwise. PSOLA on the speaker’s own units is the only speech path worth promoting.
- **Polluted clone.** All-lines concatenations include keep-UA, empty text, and mis-tagged speech. Rebuild from inventory.
- **Foreign bank auto-load.** Missing `--engine` / `--bank` discipline will silently speak CMU or studio voices.
- **Stale CLI.** The work-tree `_bin` copy is older than the banks built on 2026-12-24.
- **Alignment without labs.** Empty or wrong transcripts become missing or smeared units.
- **Same-mouth cast.** A shared Glottis family can recreate the Chatterbox blur. Keep per-speaker banks; do not share Skif’s profile.
- **Keep-rule leaks.** Some `combat_or_vocal_fx` rows still contain spoken English. Inventory stays the source of truth, with a listen on the exceptions.

## 15. Done means

Glottis is incorporated when:

- Priority speakers have rebuilt UA profiles and PSOLA banks from their own speech lines.
- Those banks pass a held-out Ukrainian listen without vocoder haze.
- Zone pronunciation is listed and checked.
- Conversion has been A/B’d against Seed-VC and either adopted for a named character or left in the lab.
- Production speech is still ElevenLabs delivery, Ukrainian timbre, wash-clean, loudnorm, `zzzzz_` packs.
- Combat and vocal FX are still original Ukrainian.
- No vanilla pak has been modified.
- No Glottis wav has been treated as finished VO unless it passed the character-not-vocoder bar.

Until then, Glottis is the measuring instrument and the repair bench. The shipped mouth stays the approved production path.
