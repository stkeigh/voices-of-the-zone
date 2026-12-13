# Can we play sounds off GitHub?

**Confirmed bonus:** embedded sample MP3s (base64 `data:audio/mpeg` inside the HTML) **do play** once you have the page open — including flows that pull the HTML out of this private repo. The audio rides inside the document, so the browser never has to authenticate a separate `raw.githubusercontent.com` file.

What still fails on a private repo: `<audio src="https://raw.githubusercontent.com/.../file.mp3">` without a token. Browsers cannot attach GitHub auth to that request.

## What we use

| Approach | Private? | Plays? | Notes |
|----------|----------|--------|--------|
| **Base64 MP3 inside HTML** (`progress/index.html` samples) | Yes | **Yes — works from GitHub HTML** | Preferred for a few lines per character; page grows with each embed |
| **Relative `audio/*.mp3` + local HTML** | Yes | After clone/ZIP | Fine for more samples; needs files next to the page |
| **Local `listen_server.py`** | Yes | Yes | Full work-tree wavs; not on GitHub |
| **GitHub Pages** | Content becomes public | Yes | Avoid for this private listen repo |
| **Token in a public URL / proxy** | Leaky | Yes | Don’t |

## Practical workflow

1. Docs + progress stay on [stalker2-voice-listen](https://github.com/OctoKeights/stalker2-voice-listen).
2. `build_character_progress.py` embeds a small set of sample MP3s per priority character.
3. Open the HTML (from GitHub download, clone, or any viewer that loads the file) → play samples.
4. Full Spoken wav trees stay on `D:\Stalker2_VoiceMod_Work` only.

We do **not** commit thousands of game wavs to GitHub.
