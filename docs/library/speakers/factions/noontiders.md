# Noontiders — generic extras

Sources: `v5_cosyvoice/spoken_all/voice_inventory.csv`, `docs/library/speaker_roster.csv`. Speech notes below are taken from the recorded lines. These ids are unnamed crowd and gate voices.

## Pool

| speaker_id | lines |
|---|---:|
| `noontider_gate` | 4 |
| `noontider_hood` | 3 |
| `noon_crowd_2` | 2 |
| `noon_crowd_1` | 1 |

There is no `general_` / `gen_` Noontider bank in this inventory. Longer Noontider-colored camp talk is recorded on the free-stalker speaker under `Infotopic_Noon_*` and `Infotopic_Asylum_*`. Those lines are covered in `free_stalkers.md` as stem color on that bank.

## What the lines actually are

The four unnamed Noontider ids in this inventory are almost entirely cutscene vocalization: `(Ukrainian actor vocalization)`, plus a short `Yeah.` on `noon_crowd_2` and `Huh?` on `noontider_hood`. They do not carry greetings, doctrine, or combat barks.

Psychology for Noontiders therefore has to be read from the Noon and Asylum info topics that the generic stalker bank is asked to voice:

- Memory is damaged. `I hope the scientists can develop a cure for people like me. To get my memory back. Even for one day...` `Sometimes I remember a word, but I don’t have a clue what it means.`
- Some would rather not recover a past they would then have to live with.
- Wild Island is a claimed home. `Let them come. This is my swamp. I finally got a place to call my own after all these years, and I’d rather die here than roam the Zone again.`
- A dry law is local safety: vodka offered to others is treated as dangerous.
- Strider is the finder. Quiet leaving to trade is noticed as one possible way out.
- Asylum talk wants home without knowing where home is, and fears people more than Emissions.

## How they speak to Skif

The unnamed gate and crowd ids do not address Skif in this inventory. If a later bank adds speech, keep it quieter and less jokey than loner camp talk, and do not invent a greeting that is not in the lines.

Noon-colored lines on the free-stalker bank can address a listener as `loner`: `We aren't going nowhere, loner.`

## How they speak to other factions

From the Noon-colored lines: Ward and IPSF are the threat that might drive them off the island. Scientists are a hoped-for cure. Loners are a possible return to ordinary stalking, not a home. Ward-colored army talk elsewhere says stalkers look down on Noontiders and that Noontiders have nowhere else to go.

## How individual ids should differ

These four ids have almost no spoken English. They still need four different bodies if they vocalize in the same scene:

| speaker_id | register | grain | energy |
|---|---|---|---|
| `noontider_gate` | mid-low | dry, tired | gate presence; few words |
| `noontider_hood` | mid | softer, hooded | smaller reactions |
| `noon_crowd_1` | high-mid | lighter | crowd edge |
| `noon_crowd_2` | low-mid | heavier | crowd weight; owns the short `Yeah.` |

Do not give them names. Do not borrow Faust’s mouth; one `noontider_hood` stem is mis-tagged with a Faust filename in the inventory, but the speaker_id is still an unnamed hooded extra.
