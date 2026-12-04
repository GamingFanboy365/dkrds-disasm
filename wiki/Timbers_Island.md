# Timber's Island

Timber's Island is the hub world of [Adventure Mode](Adventure_Mode.md): the tropical island that belongs to [Timber](Timber.md)'s family and that [Wizpig](Wizpig.md) has taken over. You drive, hover or fly around it freely. Its big doors lead to the four worlds, [Taj](Taj.md) offers challenges and wishes, and the lighthouse and the Wizpig head statue lead to the endgame. On DS the island is also packed with small touch-screen and microphone puzzles that hide coins and [Golden Balloons](Golden_Balloon.md).

| | |
|---|---|
| Type | World (hub) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft or Plane. Taj can swap it for you, and the game remembers your choice. |
| Exits | Dino Domain, Snowflake Mountain, Sherbet Island, Dragon Forest, Wizpig's race, Taj's tent, and later Future Fun Land |
| Music | The central island theme, the Taj theme during his challenges, and the tent theme inside Taj's tent (see [Music](Music.md)) |
| Asset IDs | scene `0x7E` (`central_hub.lev`), tent scene `0x7F` (`taj_tent.lev`) |

## In the game

### World doors

Four big double doors open once you have enough Golden Balloons:

| World | Balloons needed |
|---|---|
| [Dino Domain](Dino_Domain.md) | 1 |
| [Snowflake Mountain](Snowflake_Mountain.md) | 2 |
| [Sherbet Island](Sherbet_Island.md) | 10 |
| [Dragon Forest](Dragon_Forest.md) | 16 |

If you drive up to a locked door, a message tells you how many balloons it still needs.

### Taj and his tent

[Taj](Taj.md), the genie elephant, wanders the island along a set path and appears at seven spots. Bump into him to talk. He can:

- start one of his [challenges](Taj_Challenges.md)
- change your vehicle
- take you to the [Wishes menu](Taj_Wishes_Menu.md)
- teleport you to his tent

When your balloon count reaches 4, 6, 24 and 28, Taj comes to you by himself, because he has something new to offer.

His challenges on the island are:

- races against him by car, hovercraft and plane
- a Token Tussle (15 token spots on the island)
- a microphone challenge: blow out the **eight** torches

The tent sits in the middle of the island. Inside, rub the magic lamp with the stylus (six strokes) to open the [Wishes menu](Taj_Wishes_Menu.md). There are also five vases you can tap.

### The lighthouse and Future Fun Land

The sign at the lighthouse is a Wizpig face that fills in, one piece per [trophy](Trophies.md) you win (four short cutscenes show each new piece). Once all four trophies are in and you have beaten Wizpig's first race, touch the sign to launch the lighthouse cutscene. From then on a warp to [Future Fun Land](Future_Fun_Land.md) stands in its place.

### The Wizpig head

The big Wizpig head statue gains a piece for each Wizpig [amulet](Amulets.md) piece you win from the bosses. With all four, its mouth opens ("Enter the mouth and defeat Wizpig!!!"). Drive in for Wizpig's first race; the pre-race cutscene plays the first time. See [Boss races](Boss_races.md).

### Freed T.T.

After you beat [T.T.](TT.md) in a world's [Wish Race](Wish_Race.md), he walks around that world's hub on a fixed path. Touch him and he thanks you ("Phew, thank you for rescuing me!") and gives you a hint.

### Things to find

The island is full of little secrets:

- **36 shake trees**: rub one ten times and coins fall out.
- **3 cracked walls**: each breaks open for 2 to 4 coins.
- **A sliding ice block puzzle**: flick the block into place with the stylus to free a Golden Balloon.
- **A rock carving puzzle and a shape-painting puzzle**: both are drawn with the stylus.
- **Two palm-tree catapults** that fling coconuts.
- **Four frogs**: pull one back with the stylus and fling it. One special frog turns into [Drumstick](Drumstick.md).
- **A scratch card stand**: pick a card and scratch it for coins. You can blow into the microphone to clear the dust.

Golden Balloons you have not collected yet reappear on the island each time you come back.

## Differences from the N64 version

- Taj lives in a tent that you enter, instead of being summoned on a face plate.
- Taj sells upgrades and unlocks through the [Wishes menu](Taj_Wishes_Menu.md), paid for with [Rare Coins](Rare_Coin.md).
- The touch-screen and microphone puzzles (ice block, carving, painting, frogs, scratch card, torches) are new, and some of the island's Golden Balloons are now earned through them.
- T.T. walking around the hubs after you free him is new, since the Wish Races are new.

## Technical details

For ROM hackers and the curious:

### Scene and objects

- **Level and scene:** `central_hub.lev`, scene `0x7E`. The SceneDef at `0x0208D1E0` has tune 67 (`TUNE_CENTRAL_LITE`) and placements asset `0x00FC`; Taj's challenges call `Music_Request(68)` (`TUNE_TAJ_LITE`). The tent is scene `0x7F` (placements `0x050F`, tune 6 `TUNE_INDI_TENT`).
- **Constructor:** `HubScene_Ctor` (ov01 `0x020E2200`).
  - It restores the saved hub vehicle (`Progress_GetHubVehicle`).
  - It respawns uncollected balloons (Progress `+0x26`).
  - With Progress flag `0x8000` it swaps the lighthouse for `FutureFunLandWarp` (`0x10C`).
  - It skips the scratch card stand once flags110 bit `0x10` is set.
  - It opens the microphone (`Mic_Open`, `Mic_StartLevelMonitor`).
- **Exit zones:** placement type `0x65`, indexed into the track table at `0x0209873C`.

  | index | destination | position |
  |---|---|---|
  | `0x14` | Dino Domain | (-66.7, 3.9, 45.8) |
  | `0x15` | Sherbet Island | (79.3, -4.1, -20.2) |
  | `0x16` | Snowflake Mountain | (-59.9, 6.3, -60.4) |
  | `0x17` | Dragon Forest | (9.6, 8.3, 68.6) |
  | `0x1A` | tent | (0, 3.9, 1.8), radius 2 |
  | `0x1F` | Wizpig race | (-21.1, 7.1, 52.2) |

  The Wizpig zone (`0x1F`) leads to scene `0x88`, or first to cutscene `0xB1` until flags20 bit `0x100` is set.
- **Doors:** objects `0xAE` + `0xD0` (four pairs). The balloon counts are 1 / 2 / 10 / 16. The messages are `0x12F7` (exactly one balloon) and `0x127F`.

### Placement counts

| object | count |
|---|---|
| ShakeTree | 36 |
| Taj spots (`0x73`) | 7 |
| BlowOutTorch | 8 |
| TajRaceCheckpoint | 100 |
| TajToken spots | 15 |
| HubFrog | 4 |
| HubCrackedWall | 3 |

There is one each of SlidingIceBlock, CarveRock (+ stand), ShapePuzzle, ScratchCardGame, Lighthouse, LighthouseLaunch and WizpigHeadStatue, and two PalmCatapults.

### Behaviour

- **Lighthouse sign:** `LighthouseLaunch` (object `0x084`, ov01 `0x020EB680`).
  - Its model is picked by the four trophy bits (Progress `+0x00` bits `0x8`/`0x800`/`0x80`/`0x8000`) from `0x717` and `0x719`-`0x71C`.
  - It is active with all four trophies and flag `0x2000`, as long as flag `0x8000` is still clear.
  - Touching it within 4.0 units sets `0x8000`, autosaves and plays scene `0x9C` (`LEVEL_LIGHTHOUSE_LAUNCH`, `TUNE_LIGHT_HOUSE`).
  - The trophy-piece cutscenes are `0xBC`-`0xBF`.
- **Wizpig head:** `WizpigHeadStatue` (`0x0D5`).
  - Its models are `0x71F` and `0x1031`-`0x1034`, chosen by the amulet bits `0x40`/`0x400`/`0x1000`/`0x100` (`0x1034` with flag `0x10000`).
  - Text `0x12A8`. The opening cutscene is `0xB5` (`LEVEL_WIZPIGHEADOPEN`).
- **Taj:**
  - His state machine is in ov01: `Taj_StateWander`, `Taj_StateMenu`, `Taj_StateChangeVehicle` (calls `Progress_SetHubVehicle` and autosaves), `Taj_StateTeleportToTent` and `Taj_StateExitToWishes` (scene `0x11`).
  - `Taj_Activate` calls `Taj_HasNewOffer` (balloons 4/6/24/28).
  - In the tent, `MagicLamp` waits for 6 rubbing strokes. Its first visit shows text `0x586`.
- **T.T.:** object `0xE0`, placed only in the four world hubs, never in the central hub. It spawns when `Progress_HasFlags25` matches that world's bit. `TT_StateWalkPath` follows spline path 1. Texts `0xBDA`, `0xBDB`, `0x144E`.
- **Torches:** `BlowOutTorch_StateListenForBlow` counts 6 or more loud microphone frames (`Mic_GetLoudBinPeak`) to put a flame out.

## Unused and cut content

The tent has three cushion objects (`0x4B`-`0x4D`) that are never placed, and their `SE_pillow_hit` sound is never loaded. See [docs/unused.md](../docs/unused.md) and [docs/objects.md](../docs/objects.md).

## See also

- [Taj](Taj.md), [Taj Challenges](Taj_Challenges.md), [Taj's Wishes Menu](Taj_Wishes_Menu.md)
- [Golden Balloon](Golden_Balloon.md), [Trophies](Trophies.md), [Amulets](Amulets.md)
- [Future Fun Land](Future_Fun_Land.md), [Boss races](Boss_races.md)
- [Touch challenges](Touch_challenges.md), [docs/scenes.md](../docs/scenes.md)
