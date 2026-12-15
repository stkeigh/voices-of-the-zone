# Character-by-character plan

We stopped the unbounded “speak everything” pass. Quality feedback is clearer when one voice is finished and reviewable.

## Priority

| Order | Group | Speakers | Why |
|------:|-------|----------|-----|
| 1 | **Skif** | `pc` | Player hears this constantly |
| 2 | **Main characters** | Richter, Scar, Strelok, Strider, Faust, Sidorovich, Beard, Gonta, Korshunov, Dalin, Kalyna, … | Story / hub cast — each has a Skif-style listen page |
| 3 | **Heavily English bandits** | `general_bandits`, `gen_bandits_84696429`–`33`, `bandits`, `bandit_svory` | Vanilla EN bandit pool; high contact early game |
| 4 | **Named bandits** | `sram`, `bespredel`, `sultan`, `varan`, … | Named / quest bandits |
| later | Everyone else | — | After Skif + main + bandits are solid |

**Later (bandit diaspora accents):** mix Russian / Ukrainian (VotZ) / Albanian–Balkan / some vanilla EN — English only; sticky accent at NPC creation. Full write-up: [PROJECT.md § Later](PROJECT.md#later-design-notes--not-building-yet).

Machine list: [`../characters.json`](../characters.json).

## Skip rules (all characters)

**Keep Ukrainian (no TTS)**

- Combat / vocal FX stems (wounded grunt, death, hit react, effort, cough, laugh, …)
- Stage-direction or laugh-only lines with **no** remaining spoken letters
- Empty text
- Short pain / reaction / exclamation lines
- `manifest_non_verbal` when there is **no** speech content

**Still synthesize**

- Any line with real spoken English, even if the manifest marked `is_non_verbal` or the text has stage directions *plus* dialogue

## How to run one group

```bat
cd /d D:\Stalker2_VoiceMod_Work\v5_cosyvoice
..\venv\Scripts\python.exe speak_all.py --priority-file github_listen\characters.json --priority-group skif
..\venv\Scripts\python.exe speak_all.py --priority-file github_listen\characters.json --priority-group english_bandits
```

Or: `--speakers pc` / `--speakers general_bandits,gen_bandits_84696429,...`

### Starting a new quality run (important)

Archive old Spoken wavs for that speaker **first** so the listen site does not keep playing stale takes:

```bat
..\venv\Scripts\python.exe reset_speaker_run.py --speakers pc --push
```

Optional `--keep sid1,sid2` leaves preview lines in place. Archives land under `spoken_all/_runs_archive/`.

After new wavs land, refresh + push:

```bat
..\venv\Scripts\python.exe build_character_progress.py --push
```

## Character page heroes

Drop a still into `github_listen/assets/characters/{speaker_id}.jpg` (also `.webp` / `.png`).  
On rebuild, that character’s page header uses it instead of the default Zone plant shot — same full-bleed treatment as the briefing hero.

Example: `viktoria_doroznuk.jpg` → Viktoria Dorozhnyuk’s page.

## Live progress

Open [`../progress/index.html`](../progress/index.html) (clone the repo or download the folder). The page reads `progress.json` next to it and lists each priority character: done / pending / keep-UA / samples ready to play. Rebuild after each Spoken batch so “newly available” lines show up with audio.
