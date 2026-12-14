# Can we play sounds off GitHub?

**Confirmed bonus:** embedded sample MP3s (base64 `data:audio/mpeg` inside the HTML) **do play** once you have the page open — including flows that pull the HTML out of this private repo. The audio rides inside the document, so the browser never has to authenticate a separate `raw.githubusercontent.com` file.

What still fails on a private repo: `<audio src="https://raw.githubusercontent.com/.../file.mp3">` without a token. Browsers cannot attach GitHub auth to that request.

## What we use

| Approach | Private? | Plays? | Notes |
|----------|----------|--------|--------|
| **Base64 MP3 inside HTML** (hero samples) | Yes | **Yes — works from GitHub HTML** | A few lines per character only |
| **Relative `characters/<id>/audio/*.mp3`** | Yes | After clone/ZIP / local open | **UK + English vanilla + Voices of the Zone** compare players on character pages |
| **Local `listen_server.py`** | Yes | Yes | Full work-tree wavs; not on GitHub |
| **GitHub Pages** | Content becomes public | Yes | Avoid for this private listen repo |
| **Token in a public URL / proxy** | Leaky | Yes | Don’t |

## Practical workflow

1. Docs + progress stay on [Voices of the Zone](https://github.com/OctoKeights/Voices-Of-The-Zone).
2. `build_character_progress.py` embeds a small set of sample MP3s per priority character, and ships compact compare MP3s (`{sid}.uk.mp3`, `{sid}.en.mp3`, `{sid}.votz.mp3`) next to each character page.
3. Clone or open the HTML locally → play the three-way compare on each line.
4. Full Spoken / game wav trees stay on `D:\Stalker2_VoiceMod_Work` only.

We do **not** commit thousands of raw game wavs to GitHub — only the small review MP3s.
