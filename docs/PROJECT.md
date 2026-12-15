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

Promoted 2026-12-15 from Experimental Skif probe (`en_delivery_bias_v1`) — full Skif re-run.

| Knob | Value / rule |
|------|----------------|
| Engine | Chatterbox |
| Timbre | Canonical dry **UA** profile per speaker (never EN lock) |
| Cadence | Trust vanilla **EN** active duration tightly (discard only &lt;0.25s refs) |
| Exag / CFG | `EXAG≈0.46`, short-line `≈0.28`, `CFG≈0.37` |
| Seed | `sid + 7777` (fresh bank vs prior Spoken) |
| English length | Not matched to UA (that leaked pauses). EN duration as delivery guide |
| Sentence pauses | After `.` ~0.7s; after `?` ~0.6s; after `!` ~0.55s. Avoid 2–4s (sounds hesitant). Pitch drop/rise is not controllable in Chatterbox — we use gap length only |
| Edge protect | Lead/tail silence + softer trim so first/last consonants aren't clipped |
| Internal gaps | Only crush holes longer than ~1.2s; keep ~0.55s breath when crushing |
| Pronunciation | `SIRCAA` spoken as **SIRCA** (display text unchanged) |
| Non-speech | Copy `uk_orig_wav` unchanged |
| Verify | Whisper content-word check; retry on drops or far EN cadence (tighter 0.70–1.45×) |
| Quality bible | **[VOICE_GUIDE.md](VOICE_GUIDE.md)** — pass/fail, pauses, pronunciations, symptom→check. Pipeline constants must match. |

## Character plan

See [CHARACTERS.md](CHARACTERS.md). Site UI: [`../index.html`](../index.html) (briefing), [`../characters.html`](../characters.html) (roster), [`../voice-guide.html`](../voice-guide.html) (quality rules), [`../progress/index.html`](../progress/index.html) (samples).

## Findings (playtest + design)

Captured / updated 2026-12-15 (Australia/Brisbane).

### Experimental delivery → Spoken baseline (done)

- Small Skif probe (`en_delivery_bias_v1`: UA timbre lock, tighter vanilla EN cadence, calmer exag/CFG) sounded **far superior** to the first Spoken bank.
- Promoted into `speak_all.py` and ran a full Skif re-synth (`EXAG≈0.46`, short `≈0.28`, `CFG≈0.37`, seed `+7777`). Ear feedback: new takes are **almost flawless**.
- Parallel Experimental folder remains for A/B; main VotZ column is the promoted recipe.

### Speaker identity / “uncanny” same-conversation blur (live finding)

- In-game: when **two VotZ / same-family voices** share a scene (or Skif talks to another similarly processed mouth), it is hard to tell **who** is speaking even though the English is clear.
- Theory: cocktail-party / **speaker segregation** — the brain tracks dialogue by pitch centre, chest vs head, roughness, pace, mic distance. Same TTS family + same UA-accent lock + similar energy → one “Zone mouth.” Clear words + muddy identity = uncanny.
- Casting rule (film/dubbing): **lead needs a signature; supporting cast needs contrast.** Same accent *family* is fine; same *instrument* is not.
- Practical directions (later):
  - **Skif as anchor** — slightly different register, closer/drier mic feel, steadier cadence than NPCs.
  - **NPCs spread out** — raspier/older/lighter/faster/more nasal, still English; don’t clone Skif’s profile onto partners.
  - Keep some **vanilla EN** (and other accent banks) in the mix for contrast.
  - Consider **other TTS families** for NPC strata so the cast doesn’t all share Chatterbox’s mouth shape (see below).

### TTS families on this machine (mix candidates)

| Family | Where | Role idea |
|--------|--------|-----------|
| **Chatterbox** | `venv` + current Spoken | Skif / VotZ spine (proven) |
| **CosyVoice3** | `venv_cosyvoice`, `models/cosyvoice3`, earlier v5 path | Alternate UA-accent EN colour for some NPCs |
| **Qwen3-TTS** | `venv_qwen3tts` (`qwen_tts`) | Another neural family for contrast |
| **Seed-VC** | `models/seed-vc`, `third_party/seed-vc` | Voice-convert / mesh experiments (delivery → timbre) |
| Vanilla game EN | shipped banks | Diaspora / foreign guns — no TTS |

Still English-only in ear. Goal of mixing families is **identity separation**, not language mix.

### Skif-anchor signature (probe ran 2026-12-15)

- `speak_skif_anchor.py` → `spoken_all/experimental/{sid}_pc_anchor.wav` + Experimental tab (`method: skif_anchor_v1`).
- Recipe: steadier cadence (calmer exag), **−1.2 semitone** register, closer/drier mic EQ (HP + mud cut + presence). Spoken bank untouched.
- Probe sids: `273, 276, 289, 294, 297, 62492`. Ear A/B vs current VotZ on Experimental.
- Later: NPC strata on other TTS families / accent banks so dialogue partners don’t share Skif’s instrument.

## Later (design notes)

Captured 2026-12-14; amended 2026-12-15 (Australia/Brisbane).

### World / immersion

- Heart of Chornobyl is ~20 years after Call of Pripyat → plausible **international diaspora** in the Zone (volunteers, mercs, deserters, fortune-seekers), similar gravity to real-world foreign fighters but with artifacts instead of a front.
- **One language in the ear:** everyone speaks **English**. No mixing Ukrainian/Russian/other languages into spoken gameplay lines — realistic multilingual would break immersion for an English playthrough.
- Variety = **who** is speaking English (accent / voice bank / TTS family), not which language they use.

### Voice mix

- Keep **Voices of the Zone** (authentic Ukrainian-accent English) as the local/diaspora spine.
- Also keep **shipped vanilla English** in the mix so the Zone doesn’t sound monoculture.
- Goal: more diversity than one casting department — including **not** giving every NPC Skif’s mouth.

### Bandits (accent palette ideas)

- **Russian** — core bandit flavour; heavy, familiar.
- **Ukrainian (VotZ)** — locals who went wrong / stayed in the war economy.
- **Albanian / Balkan** — one colour in the gang, not the whole faction.
- Also plausible: Romanian/Moldovan, Polish/Baltic, light Caucasus colour (easy to overcook), plus some **vanilla EN** imports.
- Usually avoid as bandit defaults: soft RP, bright American sitcom, idealist/scientist mouths (save for other factions).

### Sticky accent at spawn

- When an NPC bandit is **created**, roll (or assign) an accent **once**; that NPC keeps it for every line for their lifetime.
- **Never** re-roll accent per line.
- Ideal: shared line set across diaspora banks (same English text, different mouth). Optional later: paraphrase twins (same meaning, different wording) for extra variety — higher synth/QA/lip-sync cost; **same-line + accent first**.
- Practical near-term without deep game hooks: the game already has several bandit speakers (`general_bandits`, `gen_bandits_…`) — assign each speaker a fixed accent so different spawns already feel mixed. True per-instance random among banks needs runtime selection on top of file overrides.

### Listen site / repo (decided for now)

- Keep the listen repo **private** with full compare audio as today.
- Discussed public samples-only URL; **not doing that** for now.

### Ear review on character pages (live)

- Each character line inventory has an **Ear review** column: Good / Needs redo + optional comment.
- **Owner unlock** (passphrase) enables the dropdowns; everyone else sees read-only badges only.
- Marks save in the browser; **Download reviews.json** → drop into `reviews/{speaker}.json` (e.g. `pc.json`) then rebuild/push.
- Line tabs: **Ready** · **Good** (approved VotZ — kept) · **Experimental** (parallel upgrades only) · **Needs redo** · Pending · Keep UA · All.
- Marking Good does **not** replace the take and does **not** move it into Experimental.
- After regenerating audio: unlock → **Clear Needs redo** drops redo marks + comments (Good stays) so you can re-listen and mark Good / redo again.
- **In-game VO (now):** `pack_spoken_to_game.py --speaker pc --all-ready --deploy` → `~mods/zzzzz_VotZ_Skif_VO_*` (bulk dump of Spoken Skif). **Later:** `--only-good` once ear-review Good marks are downloaded — only all-clear lines in the pack.
- **Experimental mesh:** first probe built (`speak_experimental.py` / `reviews/pc.experimental.json`); recipe promoted to Spoken. Further probes (Skif-anchor signature, other TTS families) stay parallel — never overwrite Good/Spoken until approved.

## Playing audio from GitHub

See [AUDIO_ON_GITHUB.md](AUDIO_ON_GITHUB.md). Short answer: **not securely from github.com’s file UI on a private repo.** We embed small MP3 samples in HTML and/or use relative `audio/` paths after clone; full trees stay off GitHub.

## Repo hygiene

- Push: docs, progress JSON/HTML, small embedded/sample MP3s only.
- Never commit: AES keys, full wav trees, models, vanilla paks, GOG paths with secrets.
