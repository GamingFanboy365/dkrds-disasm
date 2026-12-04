# Bluey

Bluey is the big walrus who guards [Snowflake Mountain](Snowflake_Mountain.md). Like the other guardians he has been
hypnotised by Wizpig, and you race him down the mountain in a [hovercraft](Hovercraft.md): one long downhill run,
first one to the bottom wins. He is cocky enough to give you a head start every time, and his DS touch challenge is
the strangest of the four: your hovercraft drives itself while you clear the way with the stylus.

| | |
|---|---|
| Type | Character (boss) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Species | Walrus |
| World | [Snowflake Mountain](Snowflake_Mountain.md) |
| Your vehicle | [Hovercraft](Hovercraft.md) |
| Laps | 1 (downhill to the finish) |
| Races | first race, rematch, Boss Touch Challenge |
| Rewards | Snowflake Mountain [Balloon Touch Challenges](Balloon_Touch_Challenge.md), a Wizpig [amulet](Amulets.md) piece, 100 coins |
| Music | boss race theme |
| Playable | no |
| Asset IDs | model `0x0338`, scene `0x85` (`boss_wally.lev`), object `0x0E2` |

## In the game

Win the four Snowflake Mountain races ([Everfrost Peak](Everfrost_Peak.md), [Walrus Cove](Walrus_Cove.md),
[Snowball Valley](Snowball_Valley.md) and [Frosty Village](Frosty_Village.md)) to open his door.

- **First race.** "Hey, Kid, you ready to race me? You look like you are really slow! I think I will give you a head
  start." Steer around the obstacles as you slide down the mountain. Five giant snowballs roll down the slope,
  growing as they go. The course has three red and four blue [weapon balloons](Weapon_balloons.md).
- **Rematch.** "You are back again! I am going to try much harder this time. Watch out for the trees!" Bluey is faster
  and seven extra trees stand in the way. Win to earn Snowflake Mountain's piece of Wizpig's amulet.
- **Boss Touch Challenge.** "Back again. Fancy your chances, do you? If you beat me again, I will give you 100
  coins." This time you do not use the stylus to drive at all: your hovercraft speeds down the hill by itself and you
  steer it left and right with the +Control Pad (the Y and A buttons work too). The stylus is for clearing the route:
  - **Ice blocks** wobble and then crash down onto the course. Tap them to smash them (or ram them).
  - **Walls of ice** come flying through the air towards the spot where you will be. Tap them to break them before
    they hit you.
  - **Snowballs** roll down at you as usual; two taps smash one.

  There are no weapon balloons. And the twist: "If I overtake you then you lose!" If Bluey gets past you, he stops,
  turns around to face you and the race is over. He laughs at you at the countdown and still gives you his head
  start, so the trick is to stay in front from the very beginning. The first win pays 100 coins.

If Bluey wins a race he tells you to come back whenever you are ready.

### Tips

- His head start is real in every race: he waits a moment after "GO!" before he sets off. Get your boost started on
  the countdown.
- In the touch challenge, keep an eye on the top of the slope: ice blocks shake before they fall, so tap them while
  they are wobbling.

### Trivia

- Inside the game's files Bluey goes by another name: his level is called `boss_wally`, his cutscenes are
  `WALLYBOSS`, and his voice clips are "Wally". It looks like his working name.
- His name is never shown in the game's text.

## Differences from the N64 version

- The touch challenge, with its self-driving hovercraft, ice blocks and flying walls, is new.
- His first win sends you to the Balloon Touch Challenges instead of the N64 silver coin challenges.
- He is the only guardian who still waits for you at the start, and he does it in all three races.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene** `0x85`, `boss_wally.lev`, SceneDef `0x0208D008` (ARM9): world `0x0355`, placements `0x02E0`, `+0x10`
  `0x12AC`, minimap parameter `0x43`. Reached from hub `0x7B` (`Hub_GetBossScene`). See [docs/scenes.md](../docs/scenes.md).
- **Object** `0x0E2` BlueyBoss (ov03, `BlueyBoss_Init` `0x020E7D10`, `BlueyBoss_Update` `0x020E817C`). Model
  `0x0338`. Animations: init `0x106D`, idle `0x106A`, run `0x106E`, hit `0x106C`, recover `0x106F`, end `0x106B`,
  stop-and-face (touch loss) `0x1070`, taunt `0x1495`. Minimap icons `0x1066`/`0x1067`.
- **Speed.** `BlueyBoss_SetRaceMode` (`0x020E7EC4`): `0x585` / `0x5C3` / `0x51F` (race 1 / race 2 / touch), times 0.5.
- **Head start.** `BlueyBoss_StartRace` -> `BlueyBoss_StateStartDelay` (`0x020E8294`) waits 50 frames (`+0x218`) in
  every mode.
- **Hits.** `BlueyBoss_OnCollide` (`0x020E8108`): collider group `0x15` (missiles) -> spin-out state.
- **Placements** `0x02E0`: all modes: 5 BlueySnowball (`0x0B2`) + 2 ActivationZone. Group 106 (races 1/2): 3 red
  (`0x93`) + 4 blue (`0x9A`) balloons. Group 104 (race 2 and touch): 7 trees (types `0x8F` x3, `0xAC`, `0xB5` x3).
  Group 105 (touch): 17 IceBlock (`0x0C2`), 7 BreakableWall (`0x0E1`), 4 ActivationZone. Snowball smash
  `SE_aval_01`, wall `SE_wall_debris`.
- **Touch challenge.** `0x154` NullTouchControl (no path drawing). The racer's `+0x91C` = 1 makes
  `BossRaceHovercraft_DecodeSteerButtons` accelerate automatically, with Left/Y and Right/A steering.
- **Sounds.** `SE_Wally_Hit_01`-`03`, overtake laugh `SE_evil_laugh_02` (also the touch countdown taunt).
- **Cutscenes.** Before race `0xA0` (shot `0x105D`), boss wins `0xA1`, boss loses `0xA2` (shots `0x1074`/`0x1075`).
  Text: race 1 `0x10A7`, `0x1192`, `0x1456`, `0x12CF`; race 2 `0x1194`; touch `0x14C1`, `0x1193`, `0x14BF`; boss
  wins `0x05AF`; first win `0x05AC` + `0x05B0`; second win `0x05B1` + `0x14E7`; touch win `0x14C0`.
- **Flags.** Beaten flags `0x80` (first) / `0x100` (second, amulet piece) (`BossScene_GetBeatenFlags`, ov01
  `0x020E3D68`); touch intro seen: Flags20 `0x800`.
- **Unused text.** `0x1191` "From around the Snowflake Mountain racetracks! And then come back to see ME!" is an
  unreferenced near-copy of the line actually used (`0x05B0`).

## See also

- [Boss races](Boss_races.md), [Snowflake Mountain](Snowflake_Mountain.md), [Hovercraft](Hovercraft.md)
- [Tricky](Tricky.md), [Bubbler](Bubbler.md), [Smokey](Smokey.md), [Wizpig](Wizpig.md)
