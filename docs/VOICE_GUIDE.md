# Voices of the Zone — Voice Guide

**Canonical reference for synthesis + review.**  
Code path: `v5_cosyvoice/speak_all.py` loads these rules as constants / rewrites.  
When a line sounds wrong, use the **Symptom → check** table below before changing knobs.

Last updated: 2026-12-15 ~00:40 Australia/Brisbane

**Spoken baseline (Skif re-run):** Experimental `en_delivery_bias_v1` promoted — `EXAG≈0.46`, `SHORT_LINE_EXAG≈0.28`, `CFG≈0.37`, tighter EN cadence match, seed offset `+7777`. UA timbre lock unchanged.

**Casting / identity:** Same TTS family + similar UA lock across Skif and NPCs makes dialogue partners hard to tell apart (speaker segregation). Skif should stay a signature anchor; NPCs need contrast (register, mic distance, energy, or another TTS family). See PROJECT.md § Findings.

---

## 1. Goals (pass / fail)

A Spoken line is good when:

1. **Timbre** sounds like the Ukrainian character (Zone voice), not a UK/US casting swap.
2. **Words** are complete — no chewed first consonant, no cut-off last word, **no lead-in filler** (“Eh…”, “Uh…”, “Glow.”).
3. **Pace** feels like natural English; not UA pause holes, not glued rush.
4. **Sentence endings** breathe briefly after `.` / `?` / `!` (about half a second to one second).
5. **Names / Zone terms** use the pronunciation table — display spelling can stay vanilla.
6. **Short lines** (1–2 words: *Hello.*, *Got it.*) still sound natural — not thin, shouted, or garbled.

Fail any of those → do not mark the character done; redo the sid.

**Listen > Whisper.** ASR can report the right words while the take still sounds terrible (especially one-word greetings). Always ear-check short lines.

---

## 2. Pronunciation (spoken spelling)

Display text on the listen site stays vanilla. TTS + Whisper verify use the spoken form.

| Written | Spoken | Notes |
|---------|--------|--------|
| SIRCAA | **SIRCA** | Drop the trailing “AA” syllable. |

Add new rows here **and** in `speak_all._PRONOUNCE` together. Never change only one side.

---

## 3. Pausing (reading guide → pipeline)

Pitch rise/drop is **not** controllable in Chatterbox. We approximate with **gap length** after sentence chunks and by not crushing natural breaths.

### After a period (`.`)

- **Length:** clear brief breath — roughly **0.5–1 s** (pipeline: `PERIOD_GAP_S ≈ 0.70`).
- Slightly longer (toward **1–2 s**) only when the next sentence is a clear topic shift — do **not** make this the default.
- Stretch the final word slightly in performance when possible; never invent 2–4 s dead air.

### After a question mark (`?`)

- **Length:** roughly **0.5–1 s** (pipeline: `QUESTION_GAP_S ≈ 0.60`).
- Gives the listener a beat to register the question.

### After `!`

- Similar short breath (`EXCLAIM_GAP_S ≈ 0.55`).

### Quick tips (natural flow)

- **Don’t drag pauses:** 2–4 s in normal reading sounds hesitant / choppy.
- **Reset breath** at sentence endings so the model doesn’t run out of air mid-thought.
- **Internal mid-clause holes** from the model: crush only absurd gaps (`MAX_INTERNAL_GAP_S ≈ 1.2`); when crushing, keep ~0.55 s breath.

### What we do **not** do

- Match Ukrainian file length (leaks UA pauses into English).
- Lock speaker to English vanilla (pulls wrong casting).
- Expect pitch contours from TTS — review for gap + wording only.
- Trust the **first seed** on a short / filler-prone line — force alternate seeds on redo.

---

## 4. Edges, fillers & delivery

| Symptom | Likely cause | Fix / check |
|---------|----------------|-------------|
| Half the first word missing | Aggressive trim / player starts hot | `trim_and_pad` pad ≥ ~95 ms; `EDGE_LEAD_MS`; softer thresh (~−48 dB) |
| Last word incomplete / cut | Token budget too tight; EN cadence shorter than words need | `cadence_with_word_floor`; raise `max_steps` headroom; `EDGE_TAIL_MS` |
| Words glued across sentences | Gaps crushed too hard | Raise `MAX_INTERNAL_GAP_S`; use `gap_after_phrase` in `assemble` |
| Mid-sentence empty hole | Old UA length-lock / line-local UA silence | Confirm lock is `canonical_dry_{speaker}.wav`; no UA duration lock |
| Sounds hesitant / stop-start | Gaps too long (2–4 s) | Lower period/question gaps; don’t pad topic-shift by default |
| Question rise too sharp / cringy “me?” | Chatterbox exaggeration (expressiveness) | Redo with `redo_spoken_sids.py SID --exag-scale 0.5` (≈ half intensity). True pitch isn’t editable |
| Lead-in junk: “Eh…”, “Uh…”, “Glow.” | Model false start; Whisper still may score content words OK | `leading_filler` / `score_take(..., hyp=)`; multi-seed until hyp is clean (`_tmp_redo_clean_starts.py` pattern) |
| Short *Hello* thin / shouted / garbled | Default exag too hot for 1–2 word lines | Soft exag **≈ 0.28** (`SHORT_LINE_EXAG`); multi-seed; prefer **~0.5–0.85 s** active speech |
| Whisper says correct text but take sounds bad | ASR ≠ quality | Ear-check; don’t keep on transcript alone |
| Wrong accent / casting | EN speaker lock | Timbre must stay UA profile |
| SIRCAA said as “sir-cah-ah” | Missing pronounce rewrite | Confirm `prep_english_text` → SIRCA; redo sid |
| Whisper “missing” a name | ASR miss, not always a bad take | Listen; names often false alarms |
| Pain / laugh invented by TTS | Should have kept UA | `should_keep_uk_original` / combat stems |

### Short lines (1–2 words)

Preview finding (Skif `#273` *Hello.*): default exaggeration often produces a clipped or weird greeting even when Whisper prints `Hello.`

Rules:

1. Use **softer exaggeration** (`SHORT_LINE_EXAG ≈ 0.28`) when `n_words ≤ 2`.
2. Prefer active speech in **~0.50–0.85 s** — under ~0.4 s usually sounds chopped.
3. Reject lead-in fillers and false starts (`Glow.`, `Quakello?`, doubled `Hello. Hello.`).
4. Sample **several seeds**; keep the best scored clean take — do not stop on the first ASR match.

### Lead-in fillers

Reject / retry when Whisper hyp starts with filler-like noise (case-insensitive): `eh` / `ehh`, `uh`, `um`, `erm`, `ah`, `oh`, `hmm`, `mm`, `ngh`, `grr`, `glow`.

Pipeline: `speak_all.leading_filler` + `score_take` puts filler ahead of cadence error so retries prefer a clean start.

---

## 5. Cadence (EN soft guide)

1. If vanilla `_en.wav` exists → use its **active speech** duration as a soft target.
2. Apply a **word-count floor** so a truncated EN ref cannot starve the take.
3. Score takes: **no lead-in filler** → complete wording → sane length → closeness to cadence.
4. Never paste Ukrainian silence structure into English.

---

## 6. Pipeline map (where the guide lives in code)

| Stage | Module / function | Guide section |
|-------|-------------------|---------------|
| Text prep | `prep_english_text`, `_PRONOUNCE` | §2 Pronunciation; ellipsis → period |
| Chunking | `english_chunks` | §3 sentence boundaries for pauses |
| Token budget | `bounds_for_english`, `cadence_with_word_floor` | §5 Cadence; §4 endings |
| Generate | `generate_phrases` (+ soft `SHORT_LINE_EXAG` when ≤2 words) | §1 wording; §4 short lines |
| Glue | `assemble` + `gap_after_phrase` | §3 Pausing |
| Gap crush | `compress_internal_gaps` | §3 tips / mid-clause holes |
| Edges | `protect_edges`, `trim_and_pad` | §4 clipping |
| Verify | Whisper + `leading_filler` + `score_take` | §1 + §4 fillers / ASR notes |
| Keep UA | `should_keep_uk_original` | Non-speech policy |
| Soft redo | `redo_spoken_sids.py --exag-scale 0.5` / `--exag` | §4 sharp rises / short lines |
| Clean-start pool | multi-seed + filler reject | §4 lead-in junk / short lines |
| Archive | `reset_speaker_run.py` | §8 new runs |

Constants live at the top of `speak_all.py` and must stay aligned with this document.

---

## 7. Review checklist (per line / per character)

Listen with the line text open:

- [ ] First phoneme audible (no clipped onset, no “Eh/Uh/Glow” lead-in)
- [ ] Last word finishes
- [ ] Brief breath after `.` / `?` — not glued, not a long stall
- [ ] No mid-clause dead air
- [ ] Timbre still Zone / UA character
- [ ] Pronunciations match §2
- [ ] Short 1–2 word lines sound natural (not thin / shouted)
- [ ] Question endings not shrieky (soften exag if needed)
- [ ] Non-speech lines still Ukrainian originals

If several lines share one symptom → fix the **guide/code rule**, then batch-redo those sids. Do not one-off-edit wavs.

---

## 8. When rules change / starting a new run

1. Update **this file** first (symptoms + tables).
2. Mirror numbers / rewrites in `speak_all.py` (`EXAG`, gaps, `_PRONOUNCE`, `SHORT_LINE_EXAG`, filler regex).
3. **Remove old attempts from the ready pool** before regenerating a character — otherwise the listen site still plays stale takes and reviewers get the wrong idea:
   ```bat
   ..\venv\Scripts\python.exe reset_speaker_run.py --speakers pc --push
   :: preview keep (Skif first-pass OK set, Dec 2026):
   ..\venv\Scripts\python.exe reset_speaker_run.py --speakers pc --keep 273,276,289,294,297,62492 --push
   ```
   Wavs move to `spoken_all/_runs_archive/<stamp>_<speaker>/` (not deleted). Site lines go back to **queued** until re-spoken.
4. Rebuild / push listen site (the reset script does this when `--push` is set). Preview page: `preview.html` (ready Skif cards only).
5. Regenerate:
   ```bat
   ..\venv\Scripts\python.exe speak_all.py --priority-file github_listen\characters.json --priority-group skif
   ```
   `speak_all` rebuilds + **pushes** the listen site every `INDEX_EVERY` (~25) new lines. For a live run that started before that, also leave a watcher up:
   ```bat
   ..\venv\Scripts\python.exe watch_push_listen.py --speaker pc --every 20 --immediate
   ```
6. Note the date at the top of this guide.

---

## Sources (pause craft)

Human reading cues adapted for TTS gap control:

- Period / question pause lengths and “don’t drag 2–4 s” — adult literacy / presentation pause practice.
- Pitch cues documented for humans; **not** applied in Chatterbox (gaps only).

## Related tooling reviewed

**[WindChimeEcho/read-bridge](https://github.com/WindChimeEcho/read-bridge)** (language-learning reader):

- **Not a TTS quality stack.** Playback is Web Speech / Android system TTS / stub Volcengine — no neural VO pipeline, no pause craft, no pronunciation lexicon we can lift into Chatterbox.
- **Worth borrowing:** English sentence boundary detection via [`sbd`](https://www.npmjs.com/package/sbd) so abbreviations (`Dr.`, `p.m.`, `Capt.`) don’t fake a sentence end and inject a period-gap. Mirrored in `speak_all.english_chunks` with abbreviation protection.
- **Not worth adopting:** their AI “sentence analysis” prompts (reading comprehension), UI reader chrome, or swapping our engine for system TTS.
