# Bubbler

Bubbler is the octopus who guards [Sherbet Island](Sherbet_Island.md). Hypnotised by Wizpig like the other
guardians, he races you in a [hovercraft](Hovercraft.md) over three laps of open water, and he plays dirty: he leaves
mines behind him, adds sticky bubbles in the rematch, and in his DS touch challenge he starts throwing them at you.
He calls you "kid" and, when you finally beat him, "SHRIMP".

| | |
|---|---|
| Type | Character (boss) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Species | Octopus |
| World | [Sherbet Island](Sherbet_Island.md) |
| Your vehicle | [Hovercraft](Hovercraft.md) |
| Laps | 3 |
| Races | first race, rematch, Boss Touch Challenge |
| Rewards | Sherbet Island [Balloon Touch Challenges](Balloon_Touch_Challenge.md), a Wizpig [amulet](Amulets.md) piece, 100 coins |
| Music | boss race theme |
| Playable | no |
| Asset IDs | model `0x0337`, scene `0x86` (`boss_Bubbler.lev`), object `0x0E4` |

## In the game

Win the four Sherbet Island races ([Whale Bay](Whale_Bay.md), [Crescent Island](Crescent_Island.md),
[Pirate Lagoon](Pirate_Lagoon.md) and [Treasure Caves](Treasure_Caves.md)) to open his door.

- **First race.** "Kid! ARE YOU READY TO GET WET? TRY AND CATCH ME!" Every few seconds Bubbler drops a mine right
  behind him. There are five red and two blue [weapon balloons](Weapon_balloons.md) on the course.
- **Rematch.** "Are you ready to try again? This time I will use my bubbles to stop you!" He is faster, and each time
  he drops something it is either a mine or a bubble trap that holds you in place for a moment. Win for Sherbet
  Island's piece of Wizpig's amulet.
- **Boss Touch Challenge.** "Hey, Kid, Need some cash? Beat me again and I will give you 100 coins." As in
  [Tricky](Tricky.md)'s challenge, you draw your racing line on the map and spin the steering wheel to go. Tap
  balloons to collect them and double-tap yourself or Bubbler to fire. Now Bubbler throws his traps at you instead
  of dropping them:
  - **Bubbles** can be popped with a tap ("bubbles can be popped using the stylus. You still won't beat me,
    though!").
  - **Mines** come in two kinds that he throws in turn: one blows up when you tap it, the other can be dragged and
    flicked away with the stylus.

  In this challenge Bubbler is knocked into a spin by mines as well as missiles, so a mine flicked back into his path
  is as good as a missile. The first win pays 100 coins.

### Tips

- His traps always land behind him, so do not sit directly in his wake; pass him on the side.
- He spins out when a missile hits him. Save a red balloon for the last lap.
- In the touch challenge, deal with each thrown trap as soon as it appears; you have a few seconds before the next.

### Trivia

- In the game's sound files he goes by "Blubber".
- He is never named in the game's text.
- He has a looping bubbling sound that follows him around the course.

## Differences from the N64 version

- The touch challenge, with thrown mines and bubbles, is new.
- His first win sends you to the Balloon Touch Challenges instead of the N64 silver coin challenges.

## Unused and cut content

- One of the two "collect my Golden Balloons" lines for Sherbet Island is never used: the game shows "FROM AROUND
  SHERBET ISLAND, AND THEN COME BACK TO SEE ME." while a second wording ("From the Sherbet Island racetracks! And then
  come back to see ME!") sits unused in the text. See [docs/unused.md](../docs/unused.md) for other leftovers.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene** `0x86`, `boss_Bubbler.lev`, SceneDef `0x0208D02C` (ARM9): world `0x0356`, placements `0x02E3`, `+0x10`
  `0x046F`, minimap parameter `0x44`. Reached from hub `0x7A` (`Hub_GetBossScene`). See [docs/scenes.md](../docs/scenes.md).
- **Object** `0x0E4` BubblerBoss (ov03, `BubblerBoss_Init` `0x020E60C8`, `BubblerBoss_Update` `0x020E66D0`). Model
  `0x0337`. Animations: idle `0x0F1D`, run `0x0F69`, spin `0x0F1C`, recover `0x0F68`, drop/throw `0x0F67`. Minimap
  icons `0x0E98`/`0x0E9A`.
- **Speed.** `0x571` / `0x59A` / `0x548` (race 1 / race 2 / touch).
- **Attacks.** `BubblerBoss_StateRun` (`0x020E67F0`) picks an attack every 100 frames; state table
  `0x020EFA70`-`0x020EFA90`. Mode 0: `StateDropMine` (weapon Mine `0x147`). Mode 1: random `StateDropBubbleTrap`
  (BubbleTrap `0x148`) or `StateDropMine`. Mode 2: random `StateThrowBubble` (BubblerBubbleTrap `0x15A`) or
  `StateThrowMine` (BubblerMine `0x156` / `0x157`, alternating).
- **Hits.** `BubblerBoss_OnCollide` (`0x020E667C`): collider group `0x15` (missiles) always, `0xE` (mines) only in
  mode 2 -> spin-out.
- **Touch challenge.** `0x153` TouchPathControl with the wheel button mode (scene `0x86`). Tappable types include
  `0x157` (explodes on tap) and `0x15A` (pops); a `0x156` mine is flicked by dragging from it.
- **Placements** `0x02E3`: 5 red (`0x93`) and 2 blue (`0x9A`) balloons in group 0.
- **Sounds.** `SE_Blubber_Hit_01`-`03`, overtake laugh `SE_evil_laugh_03`, looping `SE_bubbles`.
- **Cutscenes.** Before race `0xA3` (shot `0x105E`), boss wins `0xA4`, boss loses `0xA5` (shots `0x1076`/`0x1077`).
  Text: race 1 `0x10A8`; race 2 `0x05B3` + `0x135E`; touch `0x14C2`, `0x1189`, `0x1364`, `0x12D0`, `0x12D9`; boss
  wins `0x05AF`; first win `0x05B2` + `0x12CE`; second win `0x05B4` + `0x14E7`; touch win `0x14C3`.
- **Flags.** Beaten `0x200` / `0x400` (`BossScene_GetBeatenFlags`); touch intro seen: Flags20 `0x1000`.
- **Unused text** `0x118C`: in no subtitle table and not loaded by any code.

## See also

- [Boss races](Boss_races.md), [Sherbet Island](Sherbet_Island.md), [Hovercraft](Hovercraft.md),
  [Weapon balloons](Weapon_balloons.md)
- [Tricky](Tricky.md), [Bluey](Bluey.md), [Smokey](Smokey.md), [Wizpig](Wizpig.md)
