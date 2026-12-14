# Ear reviews

Per-speaker JSON from the character page **Unlock review** flow.

## Workflow

1. Open a character page (e.g. `characters/pc.html`) from your local listen clone.
2. Click **Unlock review** and enter the owner passphrase.
3. Scroll the line list: set **Good** or **Needs redo**, add an optional comment.
4. Marks auto-save in the browser (`localStorage`). Click **Download reviews.json**.
5. Save the file here as `{speaker_id}.json` (e.g. `pc.json`).
6. Rebuild / push the listen site so committed marks show as read-only badges for anyone with repo access.

Without the passphrase, the page stays **read-only** (badges only — no dropdowns).

## Schema

```json
{
  "speaker_id": "pc",
  "updated": "2026-12-14T12:00:00+00:00",
  "lines": {
    "273": { "verdict": "good", "comment": "", "updated": "..." },
    "51543": { "verdict": "redo", "comment": "soft start", "updated": "..." }
  }
}
```

`verdict` is `good` or `redo`. Pipeline can list redo sids from these files later.

## Experimental (separate from Good)

`{speaker}.experimental.json` holds **parallel** upgraded takes (e.g. vanilla Skif delivery × VotZ timbre).  
Marking a line **Good** does **not** move it here and does **not** replace the approved VotZ take. Experimental stays empty until mesh probes exist; then those sids appear under the **Experimental** tab only.
