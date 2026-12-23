# Glottis code review

Deep review of the Glottis repository at `D:\glottis`. Glottis source was not edited. This report covers committed `HEAD` and the uncommitted working tree, and labels which is which.

Production rule used throughout: recordings may build a profile; speaking a line should use the profile and text. A loaded profile must not silently use a foreign speaker bank.

## Snapshot

| Item | Value |
| :--- | :--- |
| Repository | `D:\glottis` |
| Branch | `main`, tracking `origin/main` |
| Committed `HEAD` | `6670aca2941d021c7fa11f681980e68f8244a8d7` — *Keep high sibilant peaks from saturating speaker identity.* (2026-12-22) |
| Working tree | Dirty. Eight modified crate files, two untracked core modules, plus local banks, profiles, corpora, and samples |
| Review date | 2026-12-24 |
| Runtime used for measurements | `D:\glottis\target\release\glottis-cli.exe` built 2026-12-24 02:36, matching the working tree |

`HEAD` is the last committed engine. The working tree is what currently runs on this machine.

### What `HEAD` contains

Committed crates:

- `D:\glottis\crates\glottis-core` — CPU speech engine, clone, profile, formant synth, diphone banks, WORLD vocoder, director
- `D:\glottis\crates\glottis-cli` — command-line speak, clone, bank build, convert
- `D:\glottis\crates\glottis-gpu` — optional `wgpu` waveguide, 2D FDTD, anatomy fitter
- `D:\glottis\crates\glottis-wasm` — parametric `WasmEngine`

Committed docs: `D:\glottis\README.md`, `D:\glottis\docs\SPEC.md`, `D:\glottis\docs\PLAN.md`. Those docs still describe an earlier, smaller engine than the code.

`HEAD` `glottis-core` modules are listed in `D:\glottis\crates\glottis-core\src\lib.rs` at that commit. `audit` and `psola` are absent from `HEAD`.

`.gitignore` excludes `*.wav` and `*.gbank`, so a clean `HEAD` checkout has no speaker banks, profiles, or corpus audio.

### What the working tree adds or changes

Modified tracked files:

| File | Working-tree change |
| :--- | :--- |
| `D:\glottis\crates\glottis-cli\src\main.rs` | `--build-speaker`, `--vocoder`, `--audit*`, linked `unit_bank`, `.gwav` PSOLA speak path, auto foreign-bank bootstrap for transcript alignment |
| `D:\glottis\crates\glottis-core\src\voice_profile.rs` | `unit_bank=` text key and optional embedded `units_gbank_v1` payload |
| `D:\glottis\crates\glottis-core\src\diphone.rs` | Ukrainian/English forced-align tokens, PCM harvest, held-out utterance exclusion, own-speaker F0 anchor, stronger contiguous bonus (`-6.8`, was `-3.4` at `HEAD`) |
| `D:\glottis\crates\glottis-core\src\text.rs` | Ukrainian Cyrillic G2P, function words, mixed-script utterances |
| `D:\glottis\crates\glottis-core\src\synth.rs` | `synthesize_with_diphone_bank_psola` |
| `D:\glottis\crates\glottis-core\src\vocoder.rs` | Skip bank recolor when source and target names match |
| `D:\glottis\crates\glottis-core\src\lib.rs` | Export `audit`, `psola`, extra align helpers |
| `D:\glottis\crates\glottis-core\src\clone.rs` | Rename only in `measure_speaker_pause_s` |

Untracked source:

- `D:\glottis\crates\glottis-core\src\psola.rs` — `.gwav` waveform pool, TD-PSOLA / WSOLA
- `D:\glottis\crates\glottis-core\src\audit.rs` — MCD / F0 / splice auditor

Untracked local assets (not in git):

- Profiles: `D:\glottis\profiles\*.glottis`
- Banks: `D:\glottis\banks\*.gbank`, plus `D:\glottis\banks\skif_en.gwav`
- Corpora: `D:\glottis\corpora\skif_en` (3092 wav+txt), `D:\glottis\corpora\skif_uk` (3009 wav+txt). Neither corpus has `lab/` alignments
- Demo samples under `D:\glottis\samples\`

`HEAD` already has clone, `.glottis` profiles, parametric formant speech, Multisyn `.gbank` WORLD synthesis, director tags, GPU fit/FDTD, and WASM parametric TTS. The working tree is the current attempt to speak Skif from his own bank, including real-waveform PSOLA and Ukrainian text.

## Production-rule verdict

Recordings are used to build profiles and banks. After that, a speak call should need only the profile and the line text.

| Speak request | `HEAD` | Working tree | Rule |
| :--- | :--- | :--- | :--- |
| `--load-profile speaker.glottis --text "..."` with default `--engine auto` | Speaks from the profile. Does not auto-pick `banks/studio_*` or `banks/us_*` | Same, unless the profile stores `unit_bank=` pointing at that speaker's own bank | Holds |
| `--load-profile profiles/skif_en.glottis --text "..."` | Profile has no `unit_bank` at `HEAD` format; speaks parametric clone | Loads `D:\glottis\banks\skif_en.gbank` and, because `skif_en.gwav` exists, PSOLA | Holds if the linked bank is Skif's own. The link is an absolute `D:\` path |
| `--load-profile profiles/us_male.glottis --engine diphone --text "..."` with no `--bank` | Falls through to `studio_male_fullband.gbank` / `us_male_rms.gbank` | Same foreign fallback. Confirmed at runtime: `libritts-r-251` | Breaks. Silent foreign bank |
| `--load-profile ... --bank banks/us_male_rms.gbank` | Uses the named bank, even if it is another speaker | Same. CLI tests treat this as allowed | Explicit, not silent. Still a footgun: no identity check |
| `--profile male --text "..."` with banks present | Auto-discovers `studio_male_fullband.gbank` | Same. Confirmed: `neutral-male [diphone:libritts-r-251]` | Preset path, not a loaded profile. Still speaks a foreign actor |
| `--clone ref.wav --text "..."` default auto | Parametric clone. No auto foreign bank | Same | Holds |
| `--build-speaker` / `--build-bank` with `txt/` | `HEAD` `--build-bank` needs `--align-from` for transcripts | Auto-picks a same-sex studio/CMU bank as the aligner model | Allowed at build time. Alignment quality then depends on a foreign acoustic model |

The default loaded-profile auto path currently respects the rule. The hole is `--engine diphone` without `--bank`: a loaded profile with no `unit_bank` silently receives LibriTTS or CMU units. Explicit `--bank` can also attach a foreign bank with no check that `bank.meta.name` matches the profile.

Working-tree `skif_en.glottis` stores `unit_bank=D:\glottis\banks\skif_en.gbank`. That is Skif's own bank. It is also a machine-local absolute path, so the profile is not portable.

## Architecture

Glottis is a zero-dependency Rust workspace (`#![forbid(unsafe_code)]`) with three speak engines:

1. **Parametric formant / waveguide.** Text → G2P → prosody → LF / two-mass / continuum source → Klatt-style formant tract (default) or Kelly–Lochbaum waveguide. Driven by `SpeakerProfile` plus optional cloned wavetables, vowel table, and fricative table.
2. **Multisyn unit selection.** Text → diphone targets → Viterbi selection over a `.gbank` of 5 ms WORLD frames → WORLD vocoder, or (working tree) TD-PSOLA from a companion `.gwav`.
3. **Copy / convert.** `--copy-synth` resynthesizes a recording through WORLD. `--convert` maps a source recording onto a target anatomy. These paths read audio at speak time and sit outside the profile+text production rule.

Default CLI tract is formant (`--tract formant`). Default source is LF (`--glottis lf`). GPU is optional and is not on the default speak path.

`HEAD` README still advertises auto-discovery of studio banks for `--profile elena`. That demo path concatenates a built-in character label onto a foreign LibriTTS/CMU speaker.

## Clone

Primary files:

- `D:\glottis\crates\glottis-core\src\clone.rs`
- CLI: `resolve_cloned_profile` in `D:\glottis\crates\glottis-cli\src\main.rs`
- Working-tree corpus clone: `run_build_speaker` in the same CLI file

### What works

`clone_voice_from_samples` measures a reference WAV and fills a `SpeakerProfile`:

- YIN F0, jitter, shimmer, harmonicity, speaking rate
- QCP-WLP formants F1–F4 at 16 kHz analysis
- Tract length from F3/F4 with an F0 prior
- LTAS tilt → Fant `Rd`, differential 8-band timbre EQ
- Effort-indexed glottal wavetables and a residual manifold
- `vot_scale` from voice-onset timing (`measure_speaker_vot_scale`)
- Optional `--optimize-steps` synthesis-by-analysis on `/a i u/`
- Optional `--gpu-fit` anatomy search

CLI clone also stores speaker identity that speaking later reads from the profile:

- `measure_speaker_vowels` → `vowel_*` keys
- `measure_speaker_consonants` → `cons_*` keys
- `measure_speaker_pause_s` → `pause_median_s`
- `apply_measured_identity` writes vowel-space, tongue fronting, sibilant sharpness, incisor gap

Short or silent input falls back to `SpeakerProfile::neutral_male()` with the requested name. That fallback is male even for a female reference.

### What is incomplete

Clone estimates anatomy from global statistics. Many profile fields stay at `neutral_male` defaults: `piriform_asymmetry_cm=0.34`, `vallecula_depth_cm=1.30`, `palatal_vault=0`, `larynx_height=0`, `nasal_coupling_bias=0`, `glottal_skew_bias=0`. Saved Skif and US-male profiles show those defaults.

`measure_speaker_vowels` assigns voiced frames to the nearest canonical English vowel after an F3 tract scale. It does not use the transcript. Bandwidths are written as `0.00`. `SpeakerVowelTable::apply_to_resolved` treats bandwidth `<= 20` as “keep the renderer default”, so stored vowels move F1–F4 and leave bandwidths generic.

`measure_speaker_consonants` is also transcript-free. Peaks are taken on a 400 Hz grid from 1600 Hz. Saved profiles show `/f/` and often `/th/` stuck at `1600.00`, the first band.

Speaking F0 range is capped at 8.4 semitones even when the clone report keeps the measured span. That is a deliberate conversational cap, and it also flattens shouted or highly acted lines.

`--build-speaker` clones from at most the first 42 seconds of corpus clips, with 250 ms of inserted silence between clips. `measure_speaker_pause_s` keeps internal gaps from 60 ms to 700 ms, so those inserts can enter the stored pause median. `skif_uk.glottis` stores `pause_median_s=0.505`. `skif_en.glottis` stores `0.100`.

Clone analysis for LPC/F0 downsamples to 16 kHz. High-band identity then depends on the separate consonant pass at the original sample rate.

GPU fit (`D:\glottis\crates\glottis-gpu\src\fitter.rs`) scores waveguide impulse F1–F3 and LTAS. It does not score running speech, unit selection, or held-out MCD.

## Profile format

Primary files:

- `D:\glottis\crates\glottis-core\src\profile.rs` — `SpeakerProfile`, `Anatomy`, `SpeakingHabits`
- `D:\glottis\crates\glottis-core\src\voice_profile.rs` — `VoiceProfile`
- `D:\glottis\crates\glottis-core\src\vowel_table.rs`
- `D:\glottis\crates\glottis-core\src\consonant_table.rs`

`HEAD` `VoiceProfile` is UTF-8 `key=value` text: anatomy, habits, optional vowel table, consonant table, pause median, optional cloned source (`source_version=1` wavetables and manifold). Load uses `read_to_string`.

Working tree adds:

- `unit_bank=<path>` — speaker-owned `.gbank` path
- optional binary trailer `units_gbank_v1=<len>` plus a `.gbank` payload
- load reads bytes so the trailer can follow the text

`from_profile_text` still sets `units: None`. Embedded units appear only through `from_profile_bytes` / `load_from_file`.

Saved local profiles:

| File | Name | `unit_bank` | Role |
| :--- | :--- | :--- | :--- |
| `profiles/skif_en.glottis` | `skif-en` | `D:\glottis\banks\skif_en.gbank` | Working-tree Skif English |
| `profiles/skif_uk.glottis` | `skif-uk` | `D:\glottis\banks\skif_uk.gbank` | Working-tree Skif Ukrainian |
| `profiles/us_male.glottis` | `clone:human_us_m` | none | Parametric clone |
| `profiles/us_female.glottis` | `clone:human_us_f` | none | Parametric clone |
| `profiles/uk_female.glottis` | `clone:human_uk_f_speech` | none | Parametric clone |
| `profiles/studio_baritone_m.glottis` | `clone:ref_studio_251_m` | none | Clone of studio male; bank `studio_male_fullband.gbank` is not linked |
| `profiles/studio_narrator_f.glottis` | `clone:ref_studio_7976_f` | none | Clone of studio female; bank not linked |

`HEAD` comment on `voice_profile.rs`: “Voice files are used only while a profile is built. Speaking later reads this file alone.” Working tree weakens that: speaking may also open the linked `.gbank` and `.gwav`. Those files are derived speaker inventory, not the original `wav/` tree, but they are still extra files beside the `.glottis`.

`--save-profile` on the working-tree CLI writes vowels, consonants, pause, wavetables, `unit_bank`, and embedded units when present. A `--clone --save-profile` run still writes no unit bank, which is correct for a single reference WAV.

Missing keys inherit `neutral_male` defaults (`SpeakerProfile::from_profile_text`). A truncated profile can silently become a male default with a few overwritten fields.

## Parametric formant speech

Primary files:

- `D:\glottis\crates\glottis-core\src\text.rs` — English G2P, working-tree Ukrainian G2P, director tags
- `D:\glottis\crates\glottis-core\src\nlp.rs` — POS, discourse, affective lexicon
- `D:\glottis\crates\glottis-core\src\prosody.rs` — durations, breaths, schedule
- `D:\glottis\crates\glottis-core\src\qta.rs` — pitch targets
- `D:\glottis\crates\glottis-core\src\formant.rs` — default tract
- `D:\glottis\crates\glottis-core\src\lf_glottis.rs`, `glottis.rs` — sources
- `D:\glottis\crates\glottis-core\src\tract.rs` — waveguide
- `D:\glottis\crates\glottis-core\src\synth.rs` — `Synthesizer::synthesize_full`

### What works

This is the path that actually consumes a loaded clone profile: wavetable bank, manifold, vowel table, consonant table, pause median, VOT scale, timbre EQ, director, biometrics, accent.

`--engine parametric` on `skif_en.glottis` spoke without opening a bank. `--load-profile us_male.glottis` did the same, because that profile has no `unit_bank`.

English G2P has a built-in lexicon plus letter-to-sound fallback. Inline tags cover stress, whisper, breath, pause, emotion, pitch curves, and several biometric controls.

### What is incomplete

Parametric speech is intelligible as a synthetic voice and still far from the actor. Same-line audit of Skif English *Who said I'm a good man?* against the real WAV:

- Parametric: MCD 24.47 dB, F0 RMSE 367 cents, V/UV disagreement 17.9%, score 32 FAIL
- Real self-audit: MCD 0, score 100 PASS

The long-term spectrum comparison (`--compare-ref`) printed “All tracked spectral … metrics sit close to reference” for that same parametric clip, while LTAS RMSE was 4.66 dB and several bands moved by 5–10 dB. LTAS closeness is a weak stand-in for sounding like the actor.

Speaker vowel offsets are clamped to ±24% of the canonical resolved formant. A strongly individual vowel cannot fully land on the measured target.

Ukrainian G2P exists only in the working tree. `HEAD` `text.rs` has no Cyrillic path. Working-tree Ukrainian mapping is letter-based:

- no Ukrainian lexicon and no lexical stress (`primary = vowel_count - 2`)
- `о` → English `Aw`, `у` → `Oo`
- `г` and `х` both → `H`
- `ь` is dropped, so palatalization is lost
- `щ` → `Sh T Sh`

That phone set then drives both parametric speech and diphone alignment.

Reference-free `--audit` on a novel parametric Skif line scored 100 PASS. The same engine, compared with a real actor line, failed. Clean synthetic metrics are not character match.

## Diphone / Multisyn banks

Primary files:

- `D:\glottis\crates\glottis-core\src\diphone.rs`
- `D:\glottis\crates\glottis-core\src\acoustic_frame.rs`
- Working tree: `D:\glottis\crates\glottis-core\src\psola.rs`
- CLI build: `build_bank_from_corpus`, `run_build_bank`, working-tree `run_build_speaker`

Format: `.gbank` v2, magic `GLOTBANK`, 5 ms frames, 40 MCEP + 5 AP + F0 + energy, 41 ARPABET symbols, 1681 pair buckets. Local banks:

| Bank | Meta name | Rate | Pairs (runtime) | Units (runtime) | Companion `.gwav` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `banks/skif_en.gbank` | `skif-en` | 32 kHz | 1141 / 1681 | 46104 | yes, `skif_en.gwav` (278 MB) |
| `banks/skif_uk.gbank` | `skif-uk` | 32 kHz | 598 / 1681 | 45919 | no |
| `banks/studio_male_fullband.gbank` | `libritts-r-251` | 32 kHz | 966 | 12955 | no |
| `banks/studio_female_fullband.gbank` | studio female | 32 kHz | — | — | no |
| `banks/us_male_rms.gbank` | `cmu-us-rms` | 16 kHz class | — | — | no |
| `banks/us_female_slt.gbank` | CMU SLT | 16 kHz class | — | — | no |

### What works

Bank build accepts `wav/` + `.lab`/`.TextGrid`, or `wav/` + `txt/` with forced alignment. Working-tree two-pass self-alignment can bootstrap from a foreign bank, then realign with the speaker's own pass-1 bank. Harvest keeps the speaker's own frames. Forced alignment does not copy foreign units into the new bank.

Unit selection prefers contiguous runs from the same recording. On the in-corpus line *Who said I'm a good man?*, Skif English selection reported 13/14 contiguous joins, max run 10. That is phrase retrieval when the line, or a long matching span, is in the bank.

Working-tree PSOLA plays the harvested PCM when `.gwav` matches the bank. That is the closest current path to the actor's recorded timbre.

`--audit-corpus` excludes the held-out utterance from selection, which is the honest test.

### What is incomplete

Skif corpora have transcripts and no gold alignments. Alignment is an HMM over English ARPABET symbols. Ukrainian audio is forced through the English diphone inventory after the working-tree G2P. Coverage for `skif-uk` is 598 pairs versus 1141 for `skif-en`.

Fallback can substitute phones or bridge through schwa/pause. Novel English *The quiet wind moved through the empty depot after midnight* selected only 56% contiguous joins, max run 5, and the auditor flagged 4.02 in-vowel splices per second.

`HEAD` has no `.gwav` path. `HEAD` diphone speech is WORLD resynthesis of selected frames.

Working-tree speak does not check that `bank.meta.name` equals the profile name before rendering. Own-speaker F0 anchoring in `synthesize_diphone_track` does check `meta.name == profile.name` or `clone:` prefix. A mismatched bank still speaks.

`skif_uk` has a bank and no `.gwav`, so auto vocoder falls back to WORLD. Runtime label: `skif-uk [diphone:skif-uk]`.

`--build-speaker` writes `unit_bank` as the output path given on the command line. Absolute paths make profiles machine-local. Relative paths would still need a resolve rule that cannot wander into `studio_*` banks.

## Vocoder

Primary file: `D:\glottis\crates\glottis-core\src\vocoder.rs`

WORLD-style CheapTrick + D4C analysis, Bark cepstrum, Fant VTLN warp, pitch-synchronous resynthesis, 16 kHz and 32 kHz cores, optional syrinx / overtone / kargyraa color.

### What works

Copy-synthesis of the same recording is the quality ceiling of this vocoder. Working-tree `--audit-corpus` on three held-out Skif English lines:

| System | Mean MCD | F0 RMSE | V/UV error | Score |
| :--- | :--- | :--- | :--- | :--- |
| WORLD copy-synth of the real line | 5.51 dB | 250 cents | 13.4% | 93 |
| Unit bank + WORLD, held-out | 23.62 dB | 761 cents | 30.8% | 26 |
| Unit bank + PSOLA, held-out | 23.37 dB | 788 cents | 33.1% | 27 |

The analyzer/resynthesizer can stay near a real clip. Speaking a held-out line from selected units does not.

Working-tree vocoder skips Rd/twang/chest/EQ/breath recolor when `source.name` matches `target.name` or `clone:` + source name. That keeps an own-speaker bank from being painted twice. `HEAD` always applied target sculpting except for names starting with `copy:` or equal to `copy-ref`.

### What is incomplete

WORLD output on the in-corpus Skif line had 2–5 kHz flatness 0.332 versus 0.233 on the real recording, and the auditor called the texture buzzy/hazy. PSOLA on that same in-corpus line was closer (MCD 6.78 dB) because selection could reuse a long original span. Held-out PSOLA MCD stayed near 23 dB, so waveform playback does not by itself solve novel-line selection, timing, and pitch.

Vocoder analysis for banks is 32 kHz even when source WAVs are 48 kHz. Output can be 48 kHz after upsampling. Air above 16 kHz is reconstructed, not stored.

`--copy-synth` is a useful diagnostic. It is not a profile+text speak path.

## Director and emotion

Primary files:

- `D:\glottis\crates\glottis-core\src\director.rs`
- `D:\glottis\crates\glottis-core\src\nlp.rs` (`AffectiveTone`)
- CLI `--emotion`, inline `[emotion:…]`, `[whisper]`, `[shout]`-style tags

Presets: neutral, authority, whisper, shout, exhausted, terrified, singing. Each maps to larynx, twang, false-fold, effort, tremor, precision, mic distance, tension, nasality.

### What works

Parametric `synthesize_full` applies `DirectorTrack` over the utterance, including whisper, singing F0 lock, and biometric overlays.

WORLD diphone synthesis applies a reduced director: utterance-level profile morph, per-frame whisper (unvoice + flatten AP), effort gain, and singing F0 overwrite. That is in `Synthesizer::synthesize_diphone_pipeline`.

### What is incomplete

Working-tree default speak for `skif_en` is PSOLA. `synthesize_with_diphone_bank_psola` takes utterance, bank, pool, profile habits, sample rate, and seed. It does not take director, emotion, biometrics, or accent. Runtime check: `--emotion shout` produced a WAV whose SHA-256 matched the neutral PSOLA render of the same line.

NLP affective coloring is English-lexicon based. Ukrainian lines get little of that acting model.

Emotion presets are generic physical offsets. They are not measured from the actor's shouted, whispered, or exhausted takes. A character profile currently stores one cloned source, not a bank of acted registers.

## CLI speak path

File: `D:\glottis\crates\glottis-cli\src\main.rs`

Working-tree speak flow:

1. Resolve profile: `--load-profile`, else `--clone`, else `--graft` / `--profile`
2. Optional save
3. Build `Synthesizer` with vowel and consonant tables, manifold
4. `text_to_utterance` + `scale_pauses_to_speaker`
5. `resolve_diphone_bank_path`
6. If a bank is active: PSOLA when `--vocoder auto` and a matching `.gwav` exists; else WORLD diphone
7. Else parametric `synthesize_full` with cloned wavetables

`HEAD` speak flow is the same without steps that mention `unit_bank`, PSOLA, or audit. `HEAD` auto mode still skips foreign banks when `--load-profile` or `--clone` is set. `HEAD` `--engine diphone` without `--bank` still searches studio/CMU banks even for a loaded profile.

Bank resolve order in the working tree:

1. `--engine parametric` → no bank
2. explicit `--bank` → that path, identity unchecked
3. profile `unit_bank` if the file exists
4. auto + (`--load-profile` or `--clone` or non-default glottis/tract or morph) → no bank
5. else search `studio_*` then `us_*` by F0/tract sex guess

`--engine diphone` skips the auto guard in step 4. That is the silent foreign-bank path.

Other CLI modes that read recordings at runtime: `--clone`, `--convert`, `--pipe-convert`, `--copy-synth`, `--build-bank`, `--build-speaker`, `--audit-corpus`, `--compare-ref`. Those are build, convert, or diagnostic modes. Production line reading should stay on `--load-profile` + `--text`.

Default output is 16-bit WAV at 44.1 kHz unless `--sample-rate` is set. Review renders used 48 kHz to sit beside the 48 kHz corpus.

## GPU crate

Files:

- `D:\glottis\crates\glottis-gpu\src\lib.rs`
- `D:\glottis\crates\glottis-gpu\src\fitter.rs`
- `D:\glottis\crates\glottis-gpu\src\multimodal.rs`
- `D:\glottis\crates\glottis-gpu\src\shaders\waveguide_1d.wgsl`
- `D:\glottis\crates\glottis-gpu\src\shaders\fdtd_2d.wgsl`

Default features are empty. `wgpu` is optional. CLI GPU needs `--features gpu`.

GPU work is anatomy fitting, 1D waveguide batching, 2D FDTD track render, and a 3-mode multimodal probe. Default character speak does not use this crate. `--fdtd-2d` renders a parametric track, not a diphone/PSOLA line. FDTD can change tract color; it does not close the gap to recorded acting.

CPU fallback exists when no adapter is available. `HEAD` and the working tree share this crate; GPU sources are unmodified in the working tree.

## WASM crate

File: `D:\glottis\crates\glottis-wasm\src\lib.rs`

`WasmEngine` speaks parametric text, streams chunks, clones from WAV bytes, and applies director/biometric/spatial settings.

Gaps versus the CLI production path:

- no `VoiceProfile` load, no vowel/consonant tables, no `unit_bank`, no diphone, no PSOLA
- `clone_from_wav_bytes` stores `SpeakerProfile` text and a manifold, then `synthesize_text` passes `None` for the wavetable bank
- `apply_profile` clears `cloned_manifold` before clone re-sets it; a later preset switch drops clone state
- docs on `synthesize_text` still say “English text”; working-tree core G2P can accept Cyrillic if the WASM build includes that `text.rs`

The browser studio `D:\glottis\web\index.html` is a separate JS waveguide demo. It is outside the four crates requested here, and it is not the profile+text production speaker.

## Quality versus real recordings

Measurements used the working-tree release CLI. Corpus lines are Skif game VO at 48 kHz.

### Same line, and why that number can look better than it is

Line: *Who said I'm a good man?*  
Real file: `corpora/skif_en/wav/VO_EN_E03_MQ06_Main_Iskra_5_pc_FR856.wav` (3.00 s)

| Render | Duration | MCD | F0 RMSE | Audit |
| :--- | :--- | :--- | :--- | :--- |
| Real vs itself | 3.00 s | 0.00 dB | 0 cents | PASS 100 |
| Skif EN PSOLA | 2.07 s | 6.78 dB | 310 cents | WARN 78 |
| Skif EN WORLD | 2.16 s | 9.53 dB | 347 cents | FAIL 46 |
| Skif EN parametric | 2.21 s | 24.47 dB | 367 cents | FAIL 32 |

PSOLA reported 93% contiguous joins on that line. The line is in the corpus, and selection was not held out. That MCD is an upper bound for “can replay a known line from this bank”, not the novel-line score.

Active-speech duty cycle on the real clip was 40.67%. Synth clips sat at 72–84%. Pause structure and acting timing still differ even when the spectrum is close.

### Held-out lines: the honest novel-line test

`--audit-corpus corpora/skif_en --audit-lines 3` with `skif_en.glottis`:

- Copy-synth ceiling mean MCD 5.51 dB, score 93
- Held-out WORLD mean MCD 23.62 dB, score 26
- Held-out PSOLA mean MCD 23.37 dB, score 27
- Worst line *Atten-hut!*: PSOLA MCD 26.19 dB, median pitch −12.11 st from the actor, V/UV disagreement 55%

Held-out PSOLA did not beat WORLD on MCD. Waveform playback helps when selection finds the right long span. On unseen lines, selection, alignment, duration, and pitch dominate.

### Novel text with no reference WAV

*The quiet wind moved through the empty depot after midnight.*

- PSOLA: 56% contiguous, splice rate 4.02/s, FAIL on splices and pitch breaks
- Parametric: reference-free audit PASS 100, which only means the synthetic clip avoided the auditor's defect thresholds

### Ukrainian

Real: `corpora/skif_uk/wav/12317.wav`, text *Так. Забирай. Наступного разу не губи.* (3.46 s)  
Synth from `skif_uk.glottis`: 4.99 s, WORLD (no `.gwav`), 72% contiguous, MCD 12.32 dB, V/UV 29.4%, score 28 FAIL. The line is in the corpus, so this is again not held-out. Duration is 1.36× active speech. Pair coverage is thinner than English.

### What a listener still hears versus the actor

From the code and the measurements:

- Parametric clone speech keeps a synthetic source/tract texture. MCD versus the actor stays around 24 dB.
- WORLD unit speech keeps vocoder haze and pitch/timing error.
- PSOLA can sound closer on lines the bank already contains. Novel lines splice, and held-out MCD stays around 23 dB.
- Emotion on the default Skif English path currently does nothing.
- Ukrainian pronunciation, stress, and coverage lag English.
- Forensic LTAS “close to reference” messages overstate character match.

Copy-synth at ~5.5 dB MCD shows the recordings and the vocoder are usable. The remaining gap is text planning, alignment, unit selection, prosody, and acted delivery.

## What works

- Safe, dependency-free CPU core with a real clone → `.glottis` → parametric speak loop.
- Profiles store anatomy, habits, wavetables, manifold, vowel targets, fricative peaks, pause, and VOT.
- Default `--load-profile` + `--text` + `--engine auto` does not auto-attach studio/CMU banks.
- Working-tree Skif English profile speaks from Skif's own `.gbank` / `.gwav`.
- Multisyn build, Viterbi selection, contiguous-run stitching, and WORLD analysis/resynthesis are implemented and runnable.
- Working-tree PSOLA can play the speaker's harvested PCM.
- Working-tree auditor can score MCD, F0, voicing, duration, and splices against a real line, including held-out corpus mode.
- Director, biometrics, accents, and spatialization exist on the parametric path.
- GPU fit and FDTD exist as optional extras.
- WASM can clone and speak parametrically in-process.

## What is incomplete

- `HEAD` cannot speak Skif from a linked own bank; that contract is working-tree only, and those files are uncommitted.
- `--engine diphone` on a loaded profile without `unit_bank` silently uses a foreign studio/CMU bank.
- `--bank` can override a loaded profile with another speaker; no identity check.
- Preset `--profile male` auto-uses LibriTTS 251 when banks are present.
- Profiles are not fully self-contained: Skif speak needs `.gbank` and, for PSOLA, `.gwav`.
- `skif_uk` has no `.gwav`.
- `HEAD` has no Ukrainian G2P. Working-tree Ukrainian G2P has no lexicon, stress, or palatalization.
- Forced alignment of game VO uses transcripts plus an English phone set; corpora have no gold labs.
- Vowel bandwidths are unmeasured. Fricative peaks are unsupervised and floor at 1600 Hz.
- Clone uses a short prefix of a large corpus and can absorb inter-clip silence into pause stats.
- PSOLA ignores director/emotion.
- Held-out novel-line MCD is about 23 dB versus about 5.5 dB copy-synth.
- WASM and GPU are off the production character speak path.
- README / SPEC / PLAN lag the code.
- Local banks, profiles, and corpora are gitignored or untracked, so `HEAD` alone cannot reproduce the Skif speak path.

## Ranked improvements for natural character voices

Ranked for the production rule and for closing the gap to real actor recordings.

1. **Seal the loaded-profile speak contract.** Speaking a line takes profile + text. If the profile has its own units, use only those. If it has none, speak parametrically from the profile. `--engine diphone` without an own bank should fail, not search `studio_*` / `us_*`. Explicit `--bank` should refuse a bank whose `meta.name` does not match the profile unless a deliberate convert flag is set. Apply the same rule in `HEAD` and in the working tree.

2. **Make each character profile self-contained and relocatable.** Store a relative own-bank path or embed units. Ship `skif_uk.gwav` beside `skif_uk.gbank` if PSOLA is the intended Ukrainian path. Speaking must not need the original `wav/` or `txt/` trees.

3. **Gate quality on held-out actor lines.** Use `--audit-corpus` MCD, F0, V/UV, duration, and splices as the acceptance test. Treat LTAS “close to reference” and reference-free PASS as secondary. Copy-synth is the ceiling; TTS must be scored against that ceiling.

4. **Fix alignment and coverage for game VO.** Prefer gold or carefully checked alignments over a foreign bootstrap. Raise held-out contiguous coverage. Ukrainian needs a real phone set, lexicon, and stress, then a bank whose pair coverage is closer to the English Skif bank.

5. **Put acting on the path that actually speaks.** PSOLA must honor director, emotion, whisper, and pause. Longer term, store acted registers from the actor's own takes rather than generic shout/whisper offsets.

6. **Repair clone identity that speaking actually uses.** Measure formant bandwidths. Measure fricatives from aligned phones, not free spectral peaks. Clone from more than the first 42 seconds. Keep inserted clip gaps out of `pause_median_s`. Stop leaving piriform, vallecula, vault, and larynx at male defaults when the recording can support an estimate.

7. **Match actor timing and pitch on novel lines.** Held-out F0 RMSE around 760–790 cents and duration/duty-cycle errors are audible. Unit selection needs phrase-level targets from the actor's prosody, not only a generic qTA contour scaled by 0.78.

8. **Keep parametric speech as the fallback, and score it against recordings.** It is the only path that currently uses the full clone profile when no own bank exists. It is also the path farthest from the actor (MCD ~24 dB on the sampled line). Vowel-table clamps and generic bandwidths limit how far stored formants can move the voice.

9. **Bring WASM up to the same profile contract** if browser or tool speak is required: load `VoiceProfile`, apply vowel/consonant tables and wavetables, and refuse foreign banks.

10. **Leave GPU fit/FDTD off the critical path** until held-out MCD moves. They refine tract spectra. They do not supply the actor's units, timing, or pronunciation.

## File index

| Path | Role in this review |
| :--- | :--- |
| `D:\glottis\crates\glottis-core\src\clone.rs` | Clone, vowel/consonant/pause/VOT measurement |
| `D:\glottis\crates\glottis-core\src\profile.rs` | Anatomy, habits, `.glottis` scalar text |
| `D:\glottis\crates\glottis-core\src\voice_profile.rs` | Full profile, working-tree `unit_bank` / embedded units |
| `D:\glottis\crates\glottis-core\src\vowel_table.rs` | Stored vowel apply, ±24% clamp |
| `D:\glottis\crates\glottis-core\src\consonant_table.rs` | Stored fricative apply |
| `D:\glottis\crates\glottis-core\src\text.rs` | G2P, working-tree Ukrainian |
| `D:\glottis\crates\glottis-core\src\synth.rs` | Parametric, WORLD diphone, working-tree PSOLA entry |
| `D:\glottis\crates\glottis-core\src\formant.rs` | Default parametric tract |
| `D:\glottis\crates\glottis-core\src\diphone.rs` | `.gbank`, selection, alignment |
| `D:\glottis\crates\glottis-core\src\vocoder.rs` | WORLD analysis/resynthesis, VTLN |
| `D:\glottis\crates\glottis-core\src\psola.rs` | Working tree only: `.gwav` PSOLA |
| `D:\glottis\crates\glottis-core\src\audit.rs` | Working tree only: quality auditor |
| `D:\glottis\crates\glottis-core\src\director.rs` | Emotion presets |
| `D:\glottis\crates\glottis-cli\src\main.rs` | Speak, clone, bank build, bank resolve |
| `D:\glottis\crates\glottis-gpu\src\*.rs` | Optional GPU fit / FDTD |
| `D:\glottis\crates\glottis-wasm\src\lib.rs` | Parametric WASM engine |
| `D:\glottis\profiles\skif_en.glottis` | Working-tree Skif English profile |
| `D:\glottis\profiles\skif_uk.glottis` | Working-tree Skif Ukrainian profile |
| `D:\glottis\banks\skif_en.gbank` | Skif English units |
| `D:\glottis\banks\skif_en.gwav` | Skif English PCM pool |
| `D:\glottis\banks\skif_uk.gbank` | Skif Ukrainian units |
| `D:\glottis\corpora\skif_en`, `skif_uk` | Local build corpora |

## Review limits

Glottis code was not edited, committed, or pushed. Measurements used the existing working-tree release binary and local corpora. `HEAD` behavior for bank resolve and missing modules was read from `git show HEAD:...`. The workspace test suite was not re-run for this review. Listening notes are inferred from auditor metrics, selection stats, and code paths.
