# Voices of the Zone

Private listen / docs site for the S.T.A.L.K.E.R. 2 Ukrainian→English voice mod.

Ukrainian performances kept for timbre. English rebuilt to sound like the Zone — not a Cockney, Scottish, or American casting call.

| Path | What |
|------|------|
| [index.html](index.html) | Briefing |
| [characters.html](characters.html) | Character list |
| [characters/](characters/) | One page per character (Skif, bandits, …) |
| [voice-guide.html](voice-guide.html) | Living quality bible (pauses, pronunciation, symptom→check) |
| [docs/VOICE_GUIDE.md](docs/VOICE_GUIDE.md) | Same guide as markdown — source of truth for `speak_all.py` |
| [field-notes.html](field-notes.html) | Wins, failures, method |
| [progress/index.html](progress/index.html) | Field samples overview |
| [assets/](assets/) | Zone UI + Chernobyl hero |

```bat
python build_character_progress.py --push
```
