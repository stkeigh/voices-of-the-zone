# S.T.A.L.K.E.R. 2 — Ukrainian → English voice mod

**Voices of the Zone** — private work log for the Spoken English rebuild. Goal: keep Ukrainian **timbre and character**, speak natural English (not a Cockney, Scottish, or American casting call), and rebuild lip sync to the English audio. Everything stays local (no cloud migration). Vanilla GOG paks are never modified; we ship `zzzz_` override packs only.

## What we are doing

1. **Inventory** every voice line (`voice_inventory.csv`) and mark keep-UA vs synthesize.
2. **Synthesize** speech with Chatterbox locked to a **canonical dry Ukrainian profile** for timbre (not the line’s own UA timing).
3. **Keep Ukrainian originals** for non-speech: pain, effort, death, laughs, empty stage directions, true `manifest_non_verbal` with no spoken words.
4. **Exception:** `manifest_non_verbal` / stage-direction / laugh lines that still contain real speech → synthesize.
5. Work **character by character**, starting with **Skif (`pc`)** then **heavily English bandits**.
6. **Lip sync:** reuse Unreal face assets where timing fits; new ACL face anims when English length does not match.
7. Docs + per-character progress live in this private GitHub repo: [Voices of the Zone](https://github.com/OctoKeights/Voices-Of-The-Zone).

## Wins

- **Timbre lock works.** Chatterbox + Ukrainian reference keeps Zone-sounding voices — not Cockney, Scottish, or American casting.
- **Natural English flow** (after dropping UA length/pause lock) fixed the mid-sentence stops and choppy Faust-style phrasing.
- **Keep-UA for grunts** stopped the model inventing fake pain voices (e.g. sid 56496).
- **Inventory + skip rules** make the scope honest: ~26k lines, only speech gets TTS.
- **Private listen page** with embedded MP3 samples for A/B without exposing the game install.
- **Lip-sync probe path** (ACL / face retime) is in place for when English duration diverges.

## Failures / dead ends (kept so we do not repeat them)

- **UA length lock / phrase stretching** leaked Ukrainian pauses into English → robotic mid-clause holes. Abandoned. (EN cadence guide is different: same language, soft duration only.)
- **Line-local UA reference** for lock leaked that line’s silence pattern; switched to `canonical_dry_{speaker}.wav` profiles.
- **Broad “combat” stem matching** wrongly kept spoken banter (“Taken cover!”). Tightened to real grunt/pain stems only.
- **Copying English vanilla grunts** for non-speech — wrong actor. Always Ukrainian original for keep lines.
- **Bulk “Spoken all” without character focus** burned GPU time on low-visibility lines while Skif was barely started.
- **GitHub Pages on a private repo** is a poor fit for private audio (content becomes public if Pages is enabled; free plans often block private Pages).

## Current method (Spoken)

| Knob | Value / rule |
|------|----------------|
| Engine | Chatterbox |
| Timbre | Canonical dry **UA** profile per speaker (never EN lock) |
| Cadence | Soft guide from vanilla **EN** active duration when `_en.wav` exists, with a word-count floor so short EN refs don't truncate endings |
| English length | Not matched to UA (that leaked pauses). EN duration only as a soft budget |
| Sentence pauses | After `.` ~0.7s; after `?` ~0.6s; after `!` ~0.55s. Avoid 2–4s (sounds hesitant). Pitch drop/rise is not controllable in Chatterbox — we use gap length only |
| Edge protect | Lead/tail silence + softer trim so first/last consonants aren't clipped |
| Internal gaps | Only crush holes longer than ~1.2s; keep ~0.55s breath when crushing |
| Pronunciation | `SIRCAA` spoken as **SIRCA** (display text unchanged) |
| Non-speech | Copy `uk_orig_wav` unchanged |
| Verify | Whisper content-word check; retry on drops or far EN cadence |
| Quality bible | **[VOICE_GUIDE.md](VOICE_GUIDE.md)** — pass/fail, pauses, pronunciations, symptom→check. Pipeline constants must match. |

## Character plan

See [CHARACTERS.md](CHARACTERS.md). Site UI: [`../index.html`](../index.html) (briefing), [`../characters.html`](../characters.html) (roster), [`../voice-guide.html`](../voice-guide.html) (quality rules), [`../progress/index.html`](../progress/index.html) (samples).

## Playing audio from GitHub

See [AUDIO_ON_GITHUB.md](AUDIO_ON_GITHUB.md). Short answer: **not securely from github.com’s file UI on a private repo.** We embed small MP3 samples in HTML and/or use relative `audio/` paths after clone; full trees stay off GitHub.

## Repo hygiene

- Push: docs, progress JSON/HTML, small embedded/sample MP3s only.
- Never commit: AES keys, full wav trees, models, vanilla paks, GOG paths with secrets.
