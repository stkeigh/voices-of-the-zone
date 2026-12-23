# Zombified — generic pool

Sources: `v5_cosyvoice/spoken_all/voice_inventory.csv`, `docs/library/speaker_roster.csv`. Speech notes below are taken from the recorded lines. These ids are broken leftover speech, not named survivors.

## Pool

| speaker_id | lines |
|---|---:|
| `general_zombie` | 36 |
| `gen_zombie_84696424` | 16 |
| `gen_zombie_84696425` | 16 |
| `gen_zombie_84696426` | 16 |

Related unnamed ids covered here: `zombirovannyj_stalker_sq103` (2), `zombirovannyj_bandit_varana_sq103` (2).

`general_zombie` holds 36 lines. Twenty of them are keep-UA unintelligible moans, mutters, and screams. Sixteen are spoken fragments. The three `gen_zombie_*` ids carry those sixteen spoken fragments only.

Quest group: `General_Zombie`.

`zombirovannyj_ucenyj` is a named quest speaker in the inventory (`My name is Professor Mikheyev`) and is left out of this generic pool.

## Psychology

The spoken fragments are leftover human loops. Sight fails: `Badly seeing… Who’s there… badly seeing… Can’t see… It’s too dark…` Cold stays: `It’s so cold… why is it always so cold…` Pain asks to stop: `It hurts… it hurts so bad… make it stop… please…`

Family promises remain: `When I get back, everything's going to be all right… We’d get our daughter the medicine she needs… It’s going to be all right…` `Of course I’ll be back… Just one more time, and then I’ll be back… I promise…` `Wrong… it’s all wrong… let me go… Mommy…` `You promised… you promised me… all alone… why…`

Some loops are still trying to finish a job: `Almost there… just a little bit more, and then I’m out…` `Don’t worry… we’ll make it… we’ve always made it…` Others have found a target or a light: `That’s it… I found you… found you…` `I see… I see you… so bright… just like that` `Wow… you’re so… Shining… and I imagined…`

Crowd panic is still there: `I can hear them… so many of them… make them stop…` `So many of them… so many… where are you all coming from…` A rare calm fragment: `Good… it’s all good now… so quiet…`

The one clear combat bark on the spoken set is `Need him!` Everything else in combat and hit-react is unintelligible and should stay Ukrainian original.

SQ103 leftovers are even thinner. The zombified stalker: `Where's… PDA? Stolen…`, `PDA… my. Lost…` The zombified bandit: `I told… told you everything.`, `Let me go… Please. I… Don't know any more…` Those four lines are interrogation wreckage, not a new personality.

## How they speak to Skif

They do not greet, trade, or refuse like a faction. A nearby player is a shape in the dark (`Who’s there…`) or a found target (`I found you…`). There is no `stalker` address in the generic zombie bank. Do not add one.

## How they speak to other factions

The generic lines do not name Ward, bandits, loners, or Monolith. The speech is pre-faction: mother, daughter, promise, cold, light, them. Keep it that way.

## How individual gen_ ids should differ

The three `gen_zombie_*` ids speak the same sixteen fragments. Split the wreckage so a pack does not share one ruined mouth. Do not invent who they were.

| speaker_id | register | pace | grain | energy |
|---|---|---|---|---|
| `general_zombie` | mid | broken, looping | wet rasp | default pool; also owns the keep-UA moans |
| `gen_zombie_84696424` | low | slower | thick, chest-heavy | older wreck; family lines sit low |
| `gen_zombie_84696425` | mid-high | more fragmented | thinner, airy | colder, more lost |
| `gen_zombie_84696426` | mid | uneven bursts | dry, cracked | pain and `Need him!` hit harder |

Keep pauses inside the ellipses. Do not clean the grammar. `Badly seeing…` is the line.

`zombirovannyj_stalker_sq103` and `zombirovannyj_bandit_varana_sq103` should not clone the three gen_ zombie mouths. Give the stalker a thinner lost voice and the bandit a hoarser plea.
