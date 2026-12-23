# Bandits and loners — speaker group notes

This note covers the thirteen speakers in this batch and places them against the Zone’s bandit and loner landscape. Individual dossiers live beside this file.

## Evidence labels

- **Confirmed lore**: stated in the game, in a public wiki page that cites the game, or in the speaker’s own inventory lines.
- **Line inference**: a reading of `voice_inventory.csv` lines, quest stems, or Ukrainian delivery. Treat as working direction for the voice mod.
- **Uncertainty**: public pages disagree, the inventory is silent, or a claim would require biography the sources do not give.

Do not invent biography. Where a wiki page fills a gap the inventory does not, the dossier says so.

## Speaker map

| speaker_id | In-game name (EN / UA) | Place in this batch | Inventory lines |
|---|---|---|---|
| `sultan` | Sultan / Султан | Bandit kingpin of the Sultansk | 84 |
| `varan` | Varan / Варан | Bandit boss at the Factory, Garbage | 44 |
| `bespredel` | Kostya Bedlam / Костя Бєспрєдєл | Rookie loner with a criminal nickname | 49 |
| `bata` | Gaffer / Батя | Loner elder of Zalissya | 147 |
| `barmen` | Barkeep / Бармен | Trader of the 100 Rads, Rostok | 78 |
| `sustryj` | Nimble / Шустрий | Free-stalker guide | 110 |
| `konder` | Diode / Паяльник (Кондёр in RU/files) | Slag Heap technician and digger | 102 |
| `pripoj` | Solder / Припій | IPSF technician at the Sphere | 78 |
| `sram` | Scar / Шрам | Spark leader | 631 |
| `brodaga` | Strider / Бродяга | Noontide leader | 170 |
| `mikluha` | Myklukha / Миклуха | Freedom leader at Rostok | 86 |
| `korcnoj` | Cpt. Zotov / капітан Зотов | Ward captain, Zalissya | 155 |
| `bronevoj` | Cpt. Senkevych / капітан Сенкевич | Ward captain, Icarus | 139 |

**Speaker-id note.** The inventory, roster, and wiki SID use `sustryj`. There is no inventory speaker `sustyj`. The full dossier is `sustryj.md`. `sustyj.md` is only an alias pointer.

`characters.json` lists `sram` under named bandits, and `character_meta.json` tags `sram` as `bandits`. Both tags are wrong. Scar is the Spark leader. His dossier follows the inventory and public lore.

## Bandits in this batch

Heart of Chornobyl treats bandits as loosely related gangs. Two named bosses in this batch sit at opposite ends of that map.

**Sultan** runs the Sultansk on Zaton. His hub lines sell a private order: stalkers are customers, coupons buy quiet Wardens, and the Shevchenko is the rival shore. Call of Pripyat already made him a negotiator who talks about “watching over” stalkers. Heart of Chornobyl keeps that voice and adds the Kalyna plot. He pays debts, forgives a useful enemy once, and treats betrayal as a permanent stain.

**Varan** wants the Garbage throne. He bargains, hires, and then springs a trap in the underground garage. His Ukrainian lines are fenya-heavy (`фраєр`, `пахан`, `вільний`) and stay calm until the betrayal. Public wiki pages and his PDA describe an ambitious Factory boss. The inventory confirms the Nestor story he tells Skif, the Roosevelt/Shah contract, and the later line “it’s either win or lose.”

Generic bandit VO (`general_bandits`, `gen_bandits_*`) is outside this batch. Named quest bandits still share the same street register: money first, respect as a tax, violence as a tool.

## Loners and loner-adjacent speakers

**Gaffer (`bata`)** is the loner elder of Zalissya. He founded the village with Warlock, keeps guns holstered, and holds the Ward at arm’s length. After the Signal he organizes the Monolith defense and can broadcast that Zalissya is gone.

**Barkeep (`barmen`)** kept the 100 Rads after Freedom took Rostok. Shadow of Chernobyl lore gives him a mainland restaurant past and a limp after an anomaly. Heart of Chornobyl lines in this inventory talk about the bar, customers, Duty regulars, and jobs. They do not retell the restaurant story.

**Nimble (`sustryj`)** is a free stalker and guide. He appears in every mainline game. In Heart of Chornobyl he is the prologue thief who spared Skif, a former Clear Sky helper, and Faust’s paid guide. He wants out of the Swamps and out of other people’s wars.

**Diode (`konder`)** is a digger technician, not a bandit kingpin. He worked Nestor’s scanner scheme, survived a workshop raid, and later speaks as the person left holding the Slag Heap together. He says a good tech outlasts expendable bosses.

**Kostya Bedlam (`bespredel`)** carries a bandit-sounding nickname and loner behavior. He is a gullible rookie hunting a chimera on Lex the Legend’s advice. He is comic, proud, and easy to puncture. He is not a gang boss.

**Solder (`pripoj`)** is IPSF, not a loner and not a bandit. He sells anomaly maps on the side, talks like a hustler, and later survives the Sphere massacre if Skif spared him. He belongs in this note because his speech sits next to the loner and bandit registers: slang, food, radio panic, and self-excuse.

## Speakers in this batch who sit outside bandits and loners

- **Scar (`sram`)** leads Spark and preaches the Shining Zone. Late lines show doubt about whether those beliefs are his own. The in-game agent profile is public lore.
- **Strider (`brodaga`)** leads Noontide, former Monolith fighters trying to live as free men.
- **Myklukha (`mikluha`)** leads Freedom and turned Rostok into a market.
- **Zotov (`korcnoj`)** and **Senkevych (`bronevoj`)** are Ward officers. Zotov bargains with stalkers. Senkevych talks like a garrison commander.

They are documented here so the batch stays complete. Their dossiers carry the faction detail.

## Shared speech toward Skif

- Bandit bosses address Skif as `вільний` / loner or `сталкер`, then test whether he will pay, kill, or kneel.
- Loner elders address him as a younger stalker (`хлопче`, `синку`) and offer rules before jobs.
- Traders and techs open with business: gear, repairs, scanners, coupons.
- Reputation splits greetings and goodbyes for Sultan, Gaffer, Barkeep, Diode, Myklukha, and the Ward captains.

## Voice contrast for the mod

Measured on Ukrainian original WAVs from the inventory. Figures are autocorrelation pitch medians on a sample of dialogue clips. Shouts can jump an octave. Use them as contrast targets.

| speaker_id | Approx. dialogue F0 | Register to keep |
|---|---|---|
| `brodaga` | ~79 Hz | Very low bass, slow, grave |
| `sultan` | ~96 Hz | Low baritone, unhurried, amused threat |
| `mikluha` | ~112 Hz | Mid-low, salesman’s lift on slogans |
| `korcnoj` | ~116 Hz | Dry mid baritone, clipped officer |
| `sustryj` | ~119 Hz | Mid, tired, fast when bargaining |
| `bata` | ~119 Hz | Weathered mid, paternal, radio bark in combat |
| `varan` | ~122 Hz | Mid, smooth, fenya cadence |
| `sram` | ~124 Hz | Bright mid, wide pitch swing, preacher energy |
| `barmen` | ~126 Hz | Darker mid, bar-room ease |
| `konder` | ~134 Hz | Mid, practical, slightly higher when alarmed |
| `bespredel` | ~153 Hz | Younger, higher, eager |
| `bronevoj` | ~157 Hz | Higher, tense, command bark |
| `pripoj` | ~206 Hz | High, thin, nasal hustler; keep the lift |

Scar’s Ukrainian files also carry more high-frequency energy than the others in this batch. Keep that brightness. Barkeep’s files sit darker and closer. Strider’s files sit lowest.

## Sources

- `D:\Stalker2_VoiceMod_Work\v5_cosyvoice\spoken_all\voice_inventory.csv`
- Ukrainian original WAVs referenced by that inventory
- Public lore: S.T.A.L.K.E.R. Wiki pages for Scar, Sultan, Varan, Strider, Gaffer, Barkeep, Nimble, Solder, Diode, Myklukha, Cpt. Zotov, Cpt. Senkevych, Kostya Bedlam, Spark, Noontide, Bandits
