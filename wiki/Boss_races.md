# Boss races

Boss races are the one-on-one showdowns of [Adventure Mode](Adventure_Mode.md). Each of the four worlds on
[Timber's Island](Timbers_Island.md) has a guardian that Wizpig has put under his spell: [Tricky](Tricky.md) the
triceratops in [Dino Domain](Dino_Domain.md), [Bluey](Bluey.md) the walrus in
[Snowflake Mountain](Snowflake_Mountain.md), [Bubbler](Bubbler.md) the octopus in
[Sherbet Island](Sherbet_Island.md) and [Smokey](Smokey.md) the dragon in [Dragon Forest](Dragon_Forest.md). You race
each of them twice, and the DS version adds a third, touch-screen challenge for every one of them. At the end of the
adventure you race [Wizpig](Wizpig.md) himself, first on the island and then again in
[Future Fun Land](Future_Fun_Land.md).

| | |
|---|---|
| Type | Race type (Adventure Mode) |
| First appearance | Diddy Kong Racing (N64, 1997); the touch challenges are new in DS |
| Opponents | Tricky, Bluey, Bubbler, Smokey, Wizpig (twice) |
| Races per guardian | 3 on DS: first race, rematch, Boss Touch Challenge |
| Rewards | first win: the world's Balloon Touch Challenges; second win: a Wizpig amulet piece; touch challenge: 100 coins |
| Music | boss race theme (guardians), Wizpig race theme (Wizpig) |
| Asset IDs | scenes `0x84`-`0x89`, overlay 3 (`BossScene`), cutscenes `0x9D`-`0xA8`, `0xB1`-`0xBB` |

## In the game

### How the guardian races work

1. **Opening the door.** Win all four races in a world and its boss door opens. Step in and the guardian gives you a
   short pep talk before the race.
2. **First race.** Beat the guardian to the finish. Win, and the guardian sends you off to the new
   [Balloon Touch Challenges](Balloon_Touch_Challenge.md) of that world ("Collect ALL of my GOLDEN BALLOONS from around
   the racetracks"). Lose, and they tell you to come back whenever you are ready; you can retry as often as you like.
3. **Rematch.** After the Balloon Touch Challenges, the boss door takes you to the rematch. The guardian is faster
   and the course gets nastier. Win to earn a piece of Wizpig's amulet (see [Amulets](Amulets.md)); the guardian then
   tells you about the trophy race and hints at "a special touch challenge".
4. **Boss Touch Challenge.** Once you have beaten a guardian twice, its door shows a little menu: *Boss 1st Time*,
   *Boss 2nd Time* or *Boss Touch Challenge*. The touch challenge is a third race played with the stylus. Win it the
   first time and the guardian hands over **100 coins** (see [Rare Coin](Rare_Coin.md)). After that, a win is worth
   just 1 coin and drops you straight back in the hub without a cutscene. The first two races can also be replayed
   from the menu, again without cutscenes.

The instructions for the touch challenge are only shown before your first attempt; after that the guardian goes
straight to the countdown.

### The four guardians at a glance

| Guardian | World | Vehicle | Laps | First race | Rematch | Touch challenge |
|---|---|---|---|---|---|---|
| [Tricky](Tricky.md) | Dino Domain | [Car](Car.md) | 1 (a one-way sprint) | Tricky runs slower "as this is your first time" | Tricky is faster and 28 extra trees appear on the course | Draw your path on the map and spin the wheel to drive |
| [Bluey](Bluey.md) | Snowflake Mountain | [Hovercraft](Hovercraft.md) | 1 (downhill, first to the bottom wins) | Bluey gives you a head start; giant snowballs roll down at you | Faster, and extra trees appear | Your hovercraft drives itself; smash ice blocks and flying walls with the stylus and do not let Bluey pass you |
| [Bubbler](Bubbler.md) | Sherbet Island | [Hovercraft](Hovercraft.md) | 3 | Bubbler drops mines behind him | Mines and bubble traps | Bubbler throws mines and bubbles; pop, flick and blow them up with the stylus |
| [Smokey](Smokey.md) | Dragon Forest | [Plane](Plane.md) | 3 | Smokey takes off on foot and just flies | Smokey spits fireballs at you | Fly with the stylus like a control yoke, D-pad for speed |

Every guardian can be knocked down with a missile from a red [weapon balloon](Weapon_balloons.md), which slows them
for a moment. Each course has red and blue balloons only (Bluey's touch challenge has none at all). In the touch
challenges the red balloons carry a big "H" and give you the fully powered-up homing missile straight away.

### Tips

- In the one-lap races (Tricky and Bluey) there is no time to catch up: use the boost balloons early.
- Do not ram Tricky while he is running at full speed, you will be the one that spins out.
- Bluey waits a moment before he sets off in every race, including the touch challenge. Use it.
- Smokey starts on foot and has to take off, so you get a short lead there too.
- Bubbler only drops traps every few seconds, and always right behind him: do not follow directly in his wake.

### Wizpig

After all four guardians have given up their amulet pieces, Wizpig's giant stone head on the island opens ("Enter the
mouth and defeat Wizpig!!!") and you race him in a [car](Car.md) over three laps. Fans know this race as
**Wizpig's First Strike**. His course has no weapon balloons at all. Beat him and he escapes, swearing you will
never catch him again.

The rematch, known as **Wizpig Strikes Back**, is a three-lap [plane](Plane.md) race in Future Fun Land against
Wizpig strapped to a rocket. This course has red and blue balloons, but also a laser-firing spaceship whose bolts
stun your plane, rolling asteroids and electric hazards. Beat him for the true ending (see [Story](Story.md)).
See [Wizpig](Wizpig.md) for the full details of both races.

## Differences from the N64 version

- **Third challenge.** Each guardian has a new Boss Touch Challenge with its own controls and a 100-coin prize.
- **What the first win unlocks.** On N64, beating a guardian the first time started the silver coin challenges. On
  DS it unlocks the world's Balloon Touch Challenges instead, and the guardian's speech was rewritten to match.
- **Head starts.** Only Bluey still waits for you at the start (in all three of his races). Tricky does not wait;
  instead his first race is simply slower than his rematch.
- **No "Wizpig's First Strike" titles.** The names Wizpig's First Strike and Wizpig Strikes Back do not appear
  anywhere in the DS text; the races are just reached through Wizpig's head and the Future Fun Land door.
- **Rematch hazards.** Tricky's rematch adds dozens of trees to the course. Bubbler drops mines in his first race and
  adds bubble traps in the rematch. Smokey only uses fireballs from the rematch on.
- **Guardian names.** The guardians are never named in on-screen text. Only "SMOKEY" appears, as part of the
  [Smokey Castle](Smokey_Castle.md) arena name.

## Unused and cut content

- **Wizpig touch challenges.** The boss race code also knows how to set up a touch-screen version of both Wizpig
  races (a stylus-free hovercraft race for the first one, a stylus-flown plane race for the second). There is no menu
  that can ever start them, so they cannot be played.
- **Spare world hints.** Two alternative wordings of the guardians' "collect my balloons" line, one for Sherbet Island
  and one for Snowflake Mountain, are in the text tables but no cutscene uses them.
- See also [Unused content](Unused_content.md) and [docs/unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes.** `0x84` Tricky (`boss_tricky.lev`), `0x85` Bluey (`boss_wally.lev`), `0x86` Bubbler
  (`boss_Bubbler.lev`), `0x87` Smokey (`boss_Smokey.lev`), `0x88` Wizpig (`boss_Wizpig.lev`), `0x89` rocket Wizpig
  (`boss_Wizpig2.lev`); SceneDefs in ARM9 (see [docs/scenes.md](../docs/scenes.md)). `Hub_GetBossScene` maps hub `0x79`
  -> `0x84`, `0x7A` -> `0x86`, `0x7B` -> `0x85`, `0x7C` -> `0x87`.

  | Boss | SceneDef | World asset | Placement list | `+0x10` |
  |---|---|---|---|---|
  | Tricky | `0x0208CFC0` | `0x051B` | `0x02DD` | `0x046E` |
  | Bluey | `0x0208D008` | `0x0355` | `0x02E0` | `0x12AC` |
  | Bubbler | `0x0208D02C` | `0x0356` | `0x02E3` | `0x046F` |
  | Smokey | `0x0208CFE4` | `0x0354` | `0x02E6` | `0x0470` |
  | Wizpig | `0x0208D050` | `0x0327` | `0x02E9` | `0x0469` |
  | Wizpig 2 | `0x0208D074` | `0x0328` | `0x02F8` | `0x046C` |

- **Race mode.** Global `0x020D0C24`: 0 = entered through the door, 1 = "Boss 1st Time" (`0x1348`), 2 = "Boss 2nd
  Time" (`0x1349`), 3 = "Boss Touch Challenge" (`0x14CA`). `BossScene` stores mode 0/1/2 at `+0x70` (global 0 becomes
  1 when the first-win flag is set). Only `RaceDoorMenu_StartSelected` (ov01) writes 3, and only from hubs
  `0x79`-`0x7C`. The menu door (`RaceMenuTrigger`, vtable `0x020F6118`) is created by `HubDoor_CreateZones` only when
  both beaten flags are set.
- **Spawn groups.** Race 1 spawns placement group 106, race 2 groups 106 + 104, the touch challenge 104 + 105
  (see [docs/formats.md](../docs/formats.md) placement lists). Balloons in group 0 appear in all modes.
- **Vehicles.** `BossScene_SpawnObjects` (`0x020E3320`) and `BossRace_GetVehicleType` (`0x020E4984`): player objects
  `0x0FD` BossRaceCar, `0x0FE` BossRaceHovercraft, `0x0FF` BossRacePlane. Touch controllers are spawned only in mode
  2: `0x152` TouchPathControl (Tricky), `0x153` TouchPathControl (Bubbler), `0x154` NullTouchControl (Bluey; also the
  `0x88` touch path), `0x155` TouchSteerControl (Smokey; also the `0x89` touch path).
- **Laps.** Table `0x020EF880`: Tricky 1, Bluey 1 (both end on an end checkpoint,
  `TrackPath_CountToEndCheckpoint`), Bubbler 3, Smokey 3, Wizpig 3, Wizpig rocket 3.
- **Boss speeds** (`+0x1CC`, race 1 / race 2 / touch, from each `*Boss_SetRaceMode`): Tricky `0x252`/`0x266`/`0x214`
  x 0.8, Bluey `0x585`/`0x5C3`/`0x51F` x 0.5, Bubbler `0x571`/`0x59A`/`0x548`, Smokey `0x5C3`/`0x63D`/`0x571`; Wizpig
  `0x589`, rocket Wizpig `0x600`.
- **Hits.** All four guardians react to collider group `0x15` (missiles) in their `*Boss_OnCollide`. Bubbler also
  reacts to mines (group `0xE`) in mode 2.
- **Weapon balloons.** `WeaponBalloon_Init` swaps the red balloon (`0x93`, model `0x03D0`) for the "H" model
  `0x140B` when the global is 3, and `Racer_CollectBalloon` then sets the level `+0x7F8` to 2.
  `Racer_FireMissile` level 2 in a boss scene fires a homing `0x143` missile.
- **Rewards.** `BossScene_StateFinish`: touch win: 100 coins and the end cutscene the first time, then 1 coin and
  straight to the hub. Once both beaten flags are set, races 1 and 2 return straight to the hub.
  `BossScene_GetBeatenFlags` (ov01 `0x020E3D68`): Tricky `0x20`/`0x40`, Bluey `0x80`/`0x100`, Bubbler
  `0x200`/`0x400`, Smokey `0x800`/`0x1000`. The second-win flags
  `0x40`/`0x100`/`0x400`/`0x1000` are the Wizpig amulet pieces (`Progress_GetAmuletCutscene` -> `0xAD`-`0xB0`). The
  touch-intro-seen bits are Flags20 `0x400` Dino, `0x800` Snowflake, `0x1000` Sherbet, `0x2000` Dragon.
- **Cutscenes.** `BossScene_GetEndCutscene`: the `*_LOSE` scene plays when the boss loses, `*_WIN` when the boss
  wins.

  | Boss | Before | Player wins | Player loses |
  |---|---|---|---|
  | Tricky | `0x9D` | `0x9F` | `0x9E` |
  | Bluey | `0xA0` | `0xA2` | `0xA1` |
  | Bubbler | `0xA3` | `0xA5` | `0xA4` |
  | Smokey | `0xA6` | `0xA8` | `0xA7` |
  | Wizpig | `0xB1` | `0x95` | `0xBB` |
  | Wizpig 2 | `0xB2` | `0xB8` | `0xB4` |

  Subtitles are u16 text-ID lists in ov04 at `0x020E7504`-`0x020E75CC` (guardians) and `0x020E7610`-`0x020E7698`
  (Wizpig), English text in asset `0x030A`.
- **Music.** SceneDef `+0x08` race tune: `TUNE_BOSS` (5) for the guardians, `TUNE_WIZPIG_RACE` (11) for Wizpig;
  `+0x1E` finish: `TUNE_BOSS_FINISH` (107), Wizpig `+0x1C`/`+0x1E` `TUNE_WIZPIG_START` (105) /
  `TUNE_WIZPIG_FINISH` (106). Cutscenes: before-race `TUNE_BOSS_RHM` (84), player wins `TUNE_BOSS_INFO` (12), player
  loses `TUNE_BOSS_LOSE` (13), except Smokey's pair, which is shifted (`0xA8` uses 84, `0xA7` uses 12). See
  [docs/sound.md](../docs/sound.md).
- **Unreachable Wizpig touch modes.** `BossScene_SpawnObjects` handles mode 2 for `0x88` (hovercraft +
  NullTouchControl) and `0x89` (plane + TouchSteerControl), and `Scene_IsBoss87Or89InMode3` exists, but no code
  path sets the global to 3 for those scenes.
- **Unused text.** `0x118C` ("From the Sherbet Island racetracks! ...") and `0x1191` ("From around the Snowflake
  Mountain racetracks! ...") are in no subtitle table and in no code as a literal; the cutscenes use `0x12CE` and
  `0x05B0`.

## See also

- [Tricky](Tricky.md), [Bluey](Bluey.md), [Bubbler](Bubbler.md), [Smokey](Smokey.md), [Wizpig](Wizpig.md)
- [Adventure Mode](Adventure_Mode.md), [Amulets](Amulets.md), [Balloon Touch Challenge](Balloon_Touch_Challenge.md),
  [Touch challenges](Touch_challenges.md), [Trophy Race](Trophy_Race.md)
- [Story](Story.md), [Music](Music.md)
