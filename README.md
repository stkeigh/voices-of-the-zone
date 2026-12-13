# ZONE VOICES — stalker2-voice-listen

Private listen / docs site for the S.T.A.L.K.E.R. 2 Ukrainian→English voice mod.

**Open locally** (clone or Download ZIP) — GitHub will not stream private audio in-page.

| Path | What |
|------|------|
| [index.html](index.html) | Briefing — what the project does |
| [characters.html](characters.html) | Operative roster — character completion |
| [progress/index.html](progress/index.html) | Field samples + full line lists |
| [assets/zone.css](assets/zone.css) | Zone UI |
| [docs/PROJECT.md](docs/PROJECT.md) | Wins, failures, method |
| [docs/CHARACTERS.md](docs/CHARACTERS.md) | Skif → bandits plan |
| [docs/AUDIO_ON_GITHUB.md](docs/AUDIO_ON_GITHUB.md) | Why audio is embedded / relative |

Rebuild from the work tree:

```bat
python build_character_progress.py --push
```
