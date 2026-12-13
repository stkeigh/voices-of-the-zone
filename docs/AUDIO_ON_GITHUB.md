# Can we play sounds off GitHub?

**Private repo:** a browser `<audio src="https://raw.githubusercontent.com/...">` **cannot** authenticate. Raw URLs for private files need a token; putting a token in HTML leaks the repo. So github.com’s file browser / Raw button is fine for *download*, not for a secure in-browser player shared as a link.

## What we use instead

| Approach | Private? | Plays in browser? | Notes |
|----------|----------|-------------------|--------|
| **Base64 MP3 inside HTML** (current sample `index.html`) | Yes | Yes after download/open | File gets large; good for a few lines per character |
| **Relative `audio/*.mp3` + local HTML** | Yes | Yes after `git clone` or ZIP | Best for progress page samples; open `progress/index.html` from disk |
| **Local `listen_server.py`** | Yes | Yes | Serves work-tree wavs; not on GitHub |
| **GitHub Pages** | No (content is public if enabled) | Yes | Avoid for this private listen repo |
| **Token proxy (Cloudflare Worker, etc.)** | Sort of | Yes | Anyone with the proxy URL can hear; still a public pipe |

## Practical workflow

1. Progress + docs stay on [stalker2-voice-listen](https://github.com/OctoKeights/stalker2-voice-listen).
2. `build_character_progress.py` embeds a **small set of sample MP3s** per priority character into the progress page (and/or writes `progress/audio/`).
3. Clone or Download ZIP → open `progress/index.html` → play.
4. Full Spoken wav trees stay on `D:\Stalker2_VoiceMod_Work` only.

We do **not** commit thousands of game wavs to GitHub.
