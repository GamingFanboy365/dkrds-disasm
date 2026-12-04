# Car

The car is the go-kart that every racer drives by default. It is the most familiar of the three vehicles: it sticks
to the road, it can power-slide round corners, and it is the vehicle you use for most of the races in
[Adventure Mode](Adventure_Mode.md). It cannot fly and it does not float, so tracks built around open water or big
gaps leave it out. Each character drives it a little differently, and you can tune it with
[vehicle upgrades](Vehicle_upgrades.md) and a free paint job.

| | |
|---|---|
| Type | Vehicle |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Allowed on | 18 of the 24 race tracks, plus two battle arenas |
| Adventure default on | 14 tracks |
| Boss races | [Tricky](Tricky.md), first [Wizpig](Wizpig.md) race |
| Upgrades | Race Bodywork, Downforce, Sprint, Air, Customized |
| Start boost | stroke the touch screen downwards ("SPIN") |
| Asset IDs | kart model `0x513`; objects `0xF7` (player), `0xFD` (boss race) |

## In the game

### Driving
- Hold **A** to accelerate and **B** to brake. **R** makes a small hop, and holding it through a corner starts a
  power slide.
- The car is happiest on the road. Grass, sand and other rough ground slow it down, and water slows it a lot.
- It is the middle vehicle for speed: on paper it is quicker than the hovercraft, and the plane sits between them
  depending on the character.
- Heavy racers (Krunch, Drumstick, Taj, Wizpig) get the highest top speed. Light racers (Tiptup, Pipsy) are slower
  but turn and accelerate better. See each character's page for the details.

### Where you can use it
The car is allowed on every track except these six:

| Track | Vehicles allowed instead |
|---|---|
| [Hot Top Volcano](Hot_Top_Volcano.md) | hovercraft, plane |
| [Everfrost Peak](Everfrost_Peak.md) | hovercraft, plane |
| [Whale Bay](Whale_Bay.md) | hovercraft only |
| [Pirate Lagoon](Pirate_Lagoon.md) | hovercraft only |
| [Boulder Canyon](Boulder_Canyon.md) | hovercraft only |
| [Strangled Shrine](Strangled_Shrine.md) | hovercraft, plane |

In Adventure and the [Trophy Race](Trophy_Race.md) each track has a fixed vehicle. The car is that vehicle on Ancient
Lake, Fossil Canyon, Jungle Falls, Walrus Cove, Snowball Valley, Frosty Village, Crescent Island, Treasure Caves,
Greenwood Village, Haunted Woods, Darkmoon Caverns, Star City, Thunder Cove and Meandering Mount. In
[Time Trial](Time_Trial.md) and multiplayer you may pick it on any track that allows it.

In [Battle Mode](Battle_Mode.md) the car is the only vehicle in [Icicle Pyramid](Icicle_Pyramid.md) and
[Smokey Castle](Smokey_Castle.md).

### Boosts
- Drive over a ground [Zipper](Zipper.md) for a burst of speed. Let go of the accelerator as you cross it for a
  bigger boost.
- **Blue** [weapon balloons](Weapon_balloons.md) give boosts too.
- **Start boost:** while the camera flies over the track before a race, the touch screen says "SPIN". Stroke the
  stylus downwards over and over to spin the wheels and fill the meter; the fuller it is, the longer the boost you get
  at the start. In [Taj's challenges](Taj_Challenges.md) and Token Tussle there is no meter: press accelerate just
  before "GO" instead.

### Upgrades and paint
In [Taj's Wishes Menu](Taj_Wishes_Menu.md) you can paint the car for free and buy new bodywork. The car is the one
vehicle whose Sprint parts are more expensive: 70 and 140 coins instead of 50 and 100. See
[Vehicle upgrades](Vehicle_upgrades.md).

### Trivia
- The game keeps a statistic for how long you have spent in each vehicle.

## Differences from the N64 version
- [Everfrost Peak](Everfrost_Peak.md) no longer allows the car: its icy surface became water.
- Bananas no longer make the car faster. They became [Rare Coins](Rare_Coin.md), spent on upgrades instead.
- The bodywork upgrades and paint are new.

## Technical details
For ROM hackers and the curious:

- **Track permissions:** `Track_IsVehicleAllowed` (`0x02041224`) reads a 2-byte record per track at `0x0208CF7C`
  (EUR `0x0208E6DC`): byte 0 is the default vehicle (0 car, 1 hovercraft, 2 plane), byte 1 a mask (bit 0 car,
  bit 1 hovercraft, bit 2 plane). The car bit is set on 18 of the 24 race tracks. Arenas 24-27 are plane, car,
  hovercraft and car only. `Track_GetDefaultVehicle` (`0x02041240`) is used by `RaceDoorMenu_StartSelected`,
  `WarpTrigger_OnEnter` and the Trophy Race.
- **Classes:** `CarRacer` `0xF7`, network remote `0xFA`, boss race `0xFD`, `PreviewCar` `0x13C` (wishes/results),
  lobby `0x13F`, `CarStartBoost` `0x101` (swipe).
- **Physics:** `CarRacer_UpdateVehiclePhysics` runs per-wheel suspension springs. A surface drag table at
  `0x02097CD4` sets the slow-down per ground type.
- **Stats:** `Racer_Init` takes racer `+0xB4` from the pointer table `0x02097C08` (one `0x34`-byte block per
  character). Car fields: `+0x04`/`+0x08` handling (upgrade modifiers 6 and 7), u16 `+0x0C`, u16 `+0x0E`
  acceleration (modifier 3), u16 `+0x10` top speed (modifier 0, kept at racer `+0x1030`, also used for engine pitch).
  Field `+0x00` looks like weight (`0x2000`-`0xA000`). Car top speeds:

  | Character | Top speed |
  |---|---|
  | Tiptup, Pipsy | `0x5A00` |
  | Diddy, Tiny, Dixie | `0x5C00` |
  | Bumper, Timber | `0x5E00` |
  | T.T. | `0x5F00` |
  | Krunch | `0x6200` |
  | Drumstick | `0x6500` |
  | Taj, Wizpig | `0x7000` |

  Racer `+0xB8` always points at Diddy's block (`0x02097B00`); it is read when the racer is CPU-flagged.
  `Racer_GetAiSpeedForRank` uses a car base of `0x6200`.
- **Start boost:** `RaceIntro_Update` (ov00) spawns the start minigame for the player's vehicle: `CarStartBoost`
  `0x101` (prompt `0x1183` "SPIN"). `CarStartBoost_UpdateSwipe` adds 13 times the downward length of each stroke to
  the power. The power level (`StartBoostMeter_GetPowerLevel`) becomes `Racer_StartScaledBoost`, boost kind 10 with
  its timer scaled; ghosts record that scale. Boss intros do the same. `RaceStartBoost` (button timing) is only used by
  `TajChallenge_StateCountdown` and `TokenTussleIntro_Update`: accelerate pressed in the last 7 frames before GO gives
  kind 11, in the last 3 frames kind 12 (`SE_zipper_big`); holding from 49 to 7 frames before GO fails; a press within
  3 frames after GO still gives kind 11.
- **Sound:** engine table `0x02096D20` (`SE_eng_01`, `SE_chevy_eng_02`, `SE_chevy_eng_03`).
- **Model:** kart `0x513` with texture bundle `0x501` (`Vehicle_RemoveAssets`). Body part per bodywork:
  `Vehicle_GetBodyPartIndex`, table `0x020981B0`.
- **Statistics:** `Progress_AddCarTime` and friends.

## Unused and cut content
- A billboard quad of a **gold kart** with a driver (`0x0E70`) sits next to a gold plane (`0x0E71`); nothing in the
  code draws either. See [../unused.md](../unused.md).

## See also
- [Hovercraft](Hovercraft.md), [Plane](Plane.md)
- [Vehicle upgrades](Vehicle_upgrades.md), [Taj's Wishes Menu](Taj_Wishes_Menu.md)
- [Zipper](Zipper.md), [Weapon balloons](Weapon_balloons.md)
