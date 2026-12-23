# Review library index

Review date: 2026-12-24 (Australia/Brisbane).

This library is the working record for the voice-mod review. Game banks were not changed. Reports disagree in places; those disagreements are left visible.

## Start here

1. [Process reevaluation](process/01_process_reevaluation.md) — which production recipe currently sounds most like the character.
2. [Glottis incorporation plan](glottis/02_incorporation_plan.md) — where Glottis can help without replacing a finished voice too early.
3. [Voice pipeline review](code/01_voice_pipeline.md) — code risks that can overwrite or mis-pack approved audio.
4. [Listen site and lip sync](code/02_listen_and_lipsync.md) — listen-site rule breaks and unsafe face matching.
5. [Glottis code review](glottis/01_glottis_code_review.md) — engine gaps versus real recordings.

## Speaker dossiers

- [Speaker roster](speaker_roster.csv) — all 720 inventory speaker ids.
- [Skif’s circle](speakers/00_skif_circle.md)
- [Science and Ward](speakers/00_science_and_ward.md)
- [Bandits and loners](speakers/00_bandits_and_loners.md)
- [Faction pools](speakers/factions/pool_index.md)
- [Remaining speakers](speakers/remaining/INDEX.md)

Deep dossiers live beside those notes as `speakers/<speaker_id>.md`. Compact profiles for everyone else live under `speakers/remaining/`.

## Findings that need a decision

- The three approved voices were made by three different recipes. The process report ranks Beard’s ElevenLabs clone plus light DSP as the best current path. The incorporation plan still describes Seed-VC as the finished-character path used for Hermann.
- Skif’s installed Chatterbox bank is incomplete against the spoken inventory.
- Keep-UA rules can mark real dialogue as combat audio, and some short spoken lines are copied from Ukrainian.
- The listen site lists only Skif, Beard, and Hermann, but speaker ids still appear in URLs, HTML, JSON, and docs. The Skif page still offers Experimental players.
- Glottis profile speech does not yet match the game actors. A loaded profile asked for diphone speech can still fall through to a foreign bank if that profile has no bank of its own.

## Constraints kept

- Vanilla GOG paks stay untouched.
- Combat and vocal FX stay original Ukrainian.
- Finished voices ship only as override packs after a listen approval.
