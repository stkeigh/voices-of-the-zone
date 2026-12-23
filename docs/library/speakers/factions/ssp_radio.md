# IPSF / SSP perimeter radio — generic pool

Sources: `v5_cosyvoice/spoken_all/voice_inventory.csv`, `docs/library/speaker_roster.csv`. Speech notes below are taken from the recorded lines. This is a loudspeaker bank, not a named announcer.

## Pool

| speaker_id | lines |
|---|---:|
| `general_vo_ssp_radio` | 8 |
| `gen_vo_ssp_radio_single` | 8 |

The two ids carry the same eight English lines. Quest group: `General_VO_SSP_Radio`. Stems are `VO_gromkogovoritel_1_SSP_Radio_*`.

## Psychology

The perimeter voice exists to keep people out. It speaks law, lethal force, and a warning dressed as concern.

Law: `Unauthorized Perimeter crossing is illegal! Trespassers will be shot on sight!` `Illegal entry into the Zone is a criminal offense.` `No crossing the Perimeter without ISPF management permission. Illegal entry will be dealt with by the full force of the law!`

Force: `If they catch you inside the Perimeter, don't fight the arrest. Patrols are allowed to shoot to kill.` `Any attempt to go into the restricted area will be stopped by all means available!`

Concern as control: `Stalker, don’t get tricked by easy cash, don’t risk your life, and don’t give up your freedom!` `Even if you came back from the Zone today, will you be able to do it again tomorrow? Stalker, don’t risk your life, don’t cross the Perimeter!`

The Zone is named as an Ecological Disaster Zone and an Exclusion Zone. The speaker never claims to live there. It claims to guard the edge.

## How it speaks to Skif

Direct address is `Stalker!` The tone is public warning, not conversation. There is no hello topic, no trade, no camp story. Every line is a broadcast.

## How it speaks to other factions

The lines do not name Ward, Duty, bandits, or Monolith. The other party is the trespasser, the patrol, and ISPF management. Keep the voice outside the Zone’s faction arguments.

## How the two ids should differ

Same text, two mouths. Both stay PA-compressed and official. Then split:

| speaker_id | register | pace | grain |
|---|---|---|---|
| `general_vo_ssp_radio` | mid | measured broadcast | clean, slightly metallic |
| `gen_vo_ssp_radio_single` | mid-low | a little slower | drier, flatter, less “helpful warning” |

The second id can sound more like a recorded loop. The first can sound more like a live gate announcement. Neither should sound like a Ward camp soldier or a SIRCAA kiosk.
