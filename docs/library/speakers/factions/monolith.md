# Monolith — generic pool

Sources: `v5_cosyvoice/spoken_all/voice_inventory.csv`, `docs/library/speaker_roster.csv`. Speech notes below are taken from the recorded lines. These ids are a shared brotherhood bank, not named preachers.

## Pool

| speaker_id | lines |
|---|---:|
| `general_monolith` | 143 |
| `gen_monolith_84696427` | 132 |
| `gen_monolith_84696428` | 132 |
| `gen_monolith_84696434` | 132 |
| `gen_monolith_84696435` | 132 |
| `gen_monolith_84696437` | 132 |
| `gen_monolith_single` | 2 |

Related unnamed ids covered here: `monolit` (7), `neizvestnyj__golos_stereva` (2).

`general_monolith` holds the full bank, including keep-UA death and pain, `(praying)`, and two sniper lines the numbered gen_ ids do not carry:

- `Brothers, there's an imposter. Eliminate him!`
- `Enemy of the Monolith detected. Kill.`

Those two sniper lines are the whole of `gen_monolith_single`. The five numbered gen_ ids share one spoken English set.

Quest group: `General_Monolith`. The bank is prayer, brother-talk, combat liturgy, and a small set of player topics. There are no joke stems.

## Psychology

The Monolith bank has given up private will. `Not my will, but yours alone. So be it, Monolith!` `Monolith, strengthen my faith. Do not let me stray from your path.` `Monolith, guide me on the true path.`

Daily life is folded into the same faith. Torn clothes: `The Monolith will send you new clothes soon.` Dinner: `Whatever the Monolith blesses us with.` Weariness: `Nothing, prayers shall give me the strength.` Kill counts are refused: `I only remember the brothers who are no more.` Enemies after death: `Nowhere. Eternal nothingness awaits them.`

The prayer that opens the info topic is a battle psalm: `Monolith, strengthen my flesh. Point your hand at the unbelievers. Let thy light shield me from their bullets. Thou art my path and my world. Lead me into battle. For the Monolith!`

Death of a brother is ascent, not loss in the ordinary sense: `A son of the Monolith is no more!`, `A brother has ascended to the Monolith!`, `He is one with the Monolith now!` An enemy death can be offered: `Monolith, accept this sacrifice!`

Retreat is still framed as command from above: `The Monolith commands us to retreat.` Healing thanks is a blessing: `Monolith bless you.` A corpse in a hub is refused as a gift the Monolith will not take.

The `monolit` id is the Wish Granter call, not a rank-and-file brother: `What you want is here, stalker. Come.`, `Only one can be rewarded. Come to me.`, `Whatever you wish, it will be granted. Come to me.`, `The path has ended, human. Come to me.` Keep that voice larger, slower, and less human than the squad.

`neizvestnyj__golos_stereva` is an unnamed audiolog voice answering a Monolith word: `I did exactly as you said.`, `Yes, Word of the Monolith!` Keep it obedient and close, with no extra biography.

## How they speak to Skif

Address is ritual or cold. Hello: `What is it that you seek?`, `Why are you here?` Call: `Come to me.`, `Approach me.` Friendly: `What are you seeking?`, `I’m listening.` Neutral can still snap: `What do you want, stalker?`, `And what the hell are you doing here?` Hostile: `It's better for you not to show up.`, `Don't anger the Monolith.`

Weapon: `Put down your weapon. You won’t need it.`, `Put down your weapon, stalker.` Bump: `Walk carefully, brothers.`, `Stay out of my way.` Leader: `Our leader will hear you... if he wills it.`, `Keep moving towards our leader.`

Busy: `No time for chitchat.`, `This can wait.` Bye: `Now go.`, `Find your own way.` Resume: `Let's pick up where we left off.`

Even the less liturgical lines stay short. The pool does not joke with Skif, trade gossip, or complain about coupons.

## How they speak to other factions

The recorded generic lines almost never name other factions. Outsiders are `stalker`, `unbelievers`, `enemy of the Monolith`, `imposter`, `human`. That is the psychology: other groups are not partners in a Zone argument. They are obstacles, prey, or people who have not yet been claimed.

Combat speech keeps that frame even when the tactic is ordinary: `Death to the enemy of the Monolith!`, `I see the enemy of the Monolith!`, `No one escapes the Monolith!`, `I can sense you, enemy of the Monolith!`, `Don’t hide from the Monolith!`, `The enemy feared the power of the Monolith.`, `The Monolith has scared him away.`, `Kill them! For the glory of the Monolith!`

Brother-talk is the in-group: `Brother, you look weary.`, `Brothers, I need cover!`, `Cover me, brothers!`, `Careful, brother!`, `Wrong target, brother!`

## Combat and Zone speech

Combat is squad tactics spoken as liturgy. `Eliminate the enemy!`, `You will be destroyed!`, `Brothers, kill them all!`, `Enemy eliminated!`, `We have destroyed the enemy!`, `Excellent, brothers!`

Search: `Brothers, I heard something.`, `Brothers, find him!`, `Brothers, he must not get away!`, `I know you’re close. And I will find you!` Clear: `All is well. Monolith be praised.`, `I sense no danger, brothers.`

Move: `Bless me with safe passage, Monolith!` Grenade thrown: `Take this grenade, enemy of the Monolith!` Grenade incoming can still be fearless: `I fear no grenades!`

Wounds: `Monolith, heal my wounds!`, `Brothers, I can't move!`, `Cover me, brothers! I'm hit!`, `The enemy wounded me!`, `I’ll help you, brother!`

Emission: `An Emission draws near!`, `Brothers, an Emission draws near!`, `The Emission has passed, brothers!`, `The Emission won’t bother us any longer.`

Looting a brother: `Our brother with the Monolith. He needs nothing else.`, `I'll carry his load.` Enemy loot is colder: `What do we stand to gain here?`

Sniper register is the flattest kill-order in the pool: `Enemy of the Monolith detected. Kill.`

## How individual gen_ ids should differ

The five `gen_monolith_*` ids speak the same English. Split them as five brothers, plus `general_monolith` as the pool default, plus `gen_monolith_single` as the sniper mouth. Do not invent ranks, conversion stories, or former faction lives.

Keep the family controlled: less slang than loners or bandits, less drill-bark than Ward, more even breath. Prayer can lengthen vowels. Combat can harden without becoming a bandit shout. Then split:

| speaker_id | register | weight | pace | grain | energy |
|---|---|---|---|---|---|
| `general_monolith` | mid | chest | measured | light rasp | default brother; prayer and combat both sit here |
| `gen_monolith_84696427` | low | heavy | slower | deep, dry | older brother; liturgy lands low |
| `gen_monolith_84696428` | mid-low | lean | even | clean | disciplined rifleman |
| `gen_monolith_84696434` | mid | medium | slightly faster | thin rasp | younger convert-color without a invented past |
| `gen_monolith_84696435` | high-mid | lighter | unhurried | clearer, almost pale | quieter faith; busy lines stay soft |
| `gen_monolith_84696437` | low-mid | barrel | slow prayer, hard combat | gravel | combat liturgy hits hardest |
| `gen_monolith_single` | mid-low | radio-flat | clipped | clean, cold | two sniper kill-orders only |

`monolit` should not share any of those squad mouths. It is a calling voice: slower, wider, less breath noise, almost no conversational rise.

If two Monolith gen_ ids pray in the same room and the ear hears one throat, recast one of them.
