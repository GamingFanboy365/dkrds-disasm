# Hovercraft

The hovercraft floats on a cushion of air, so it can cross water, sand and grass as easily as road. It is the only
vehicle that can go on every race track in the game, and on the water-heavy courses it is the only choice. In return
it has the lowest top speed of the three vehicles and it drifts more, so you have to start your turns early. It can
also do a little hop to clear small obstacles.

| | |
|---|---|
| Type | Vehicle |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Allowed on | all 24 race tracks, plus one battle arena |
| Adventure default on | 4 tracks |
| Boss races | [Bluey](Bluey.md), [Bubbler](Bubbler.md) |
| Special move | hop (R) |
| Start boost | blow into the microphone ("BLOW") |
| Asset IDs | model `0x56F`; objects `0xF8` (player), `0xFE` (boss race) |

## In the game

### Driving
- Hold **A** to accelerate and **B** to brake. Press **R** to hop; the hovercraft makes a little jump with a puff of
  air, handy for small gaps and for getting over hazards.
- It glides over water just like over land. Water currents can push it along or against you.
- It has the lowest top speed of the three vehicles for every character, but it handles rough ground and water much
  better than the car.
- Because it slides, brake or let off the throttle a little before tight corners instead of turning in late.

### Where you can use it
The hovercraft is allowed on all 24 race tracks. It is the **only** vehicle on [Whale Bay](Whale_Bay.md),
[Pirate Lagoon](Pirate_Lagoon.md) and [Boulder Canyon](Boulder_Canyon.md), and it is the vehicle Adventure gives you
on those three tracks and on [Strangled Shrine](Strangled_Shrine.md).

In [Battle Mode](Battle_Mode.md) it is the only vehicle in [Darkwater Beach](Darkwater_Beach.md).

Two bosses race you in a hovercraft: [Bluey](Bluey.md) and [Bubbler](Bubbler.md).

### Boosts
- Water tracks have floating red and yellow triangle [zippers](Zipper.md); ground zippers work too. Let go of the
  accelerator as you cross a zipper for a bigger boost.
- **Start boost:** before a race, the touch screen shows "BLOW". Blow into the DS microphone to fill the meter; the
  fuller it is, the longer your boost at the start.
- In the hub, [Taj](Taj.md) has a hovercraft race of his own once you have 6 [Golden Balloons](Golden_Balloon.md).

### Upgrades and paint
The hovercraft has its own set of bodywork in [Taj's Wishes Menu](Taj_Wishes_Menu.md), bought separately from the
other vehicles, and can be painted for free. See [Vehicle upgrades](Vehicle_upgrades.md).

### Trivia
- The game keeps a "TIME IN HOVERCRAFT" statistic.
- All three Sprint bodyworks for the hovercraft use the same body shape, which is also the Basic Air shape. On the
  car and plane each level looks different.

## Differences from the N64 version
- [Everfrost Peak](Everfrost_Peak.md) and [Walrus Cove](Walrus_Cove.md) have water where the N64 tracks had ice.
  Everfrost Peak no longer allows the car, which leaves the hovercraft and the plane.
- The microphone start boost and the bodywork upgrades are new.

## Technical details
For ROM hackers and the curious:

- **Track permissions:** mask bit 1 in the `0x0208CF7C` records read by `Track_IsVehicleAllowed` (`0x02041224`) is
  set for all 24 race tracks. Default vehicle 1 on Whale Bay, Pirate Lagoon, Boulder Canyon and Strangled Shrine.
  Arena 26 (Darkwater Beach) is hovercraft only.
- **Classes:** `HovercraftRacer` `0xF8`, network remote `0xFB`, boss race `0xFE`, `PreviewHovercraft` `0x13D`, lobby
  `0x140`, `HovercraftStartBoost` `0x103`.
- **Physics:** gravity, drag, lift and water-current forces per frame. `HovercraftRacer_UpdateJump` (`0x0202E124`)
  hops on button `+0x176` (R) when grounded or on water, with a cooldown at `+0x8D8` and `SE_hover_jump`.
- **Stats:** fields `+0x24` top speed (upgrade modifier 1), `+0x28` (modifier 9), `+0x2C` (modifier 8) and `+0x30`
  acceleration (modifier 4) of the per-character block (`0x02097C08`). Top speeds range from `0x4B00` (Tiptup) to
  `0x5200`, below every car and plane value. `Racer_GetAiSpeedForRank` uses a hovercraft base of `0x5200`.
- **Start boost:** `HovercraftStartBoost_UpdateBlow` reads the microphone (`Mic_Open`, level monitor); loud rising
  input adds power, and the power decays by 0.96 each frame. Prompt text `0x1182` "BLOW". The result becomes boost
  kind 10 through `Racer_StartScaledBoost`.
- **Sound:** `SE_hoverc_idle`, `SE_hoverc_blades`.
- **Body parts:** `Vehicle_GetBodyPartIndex`, table `0x02098B48`: looks 5, 6 and 7 (Sprint Basic/A/B) all map to
  part 0, the same as look 8 (Basic Air).
- **Boss:** `BossRace_GetVehicleType` (ov03 `0x020E4984`) returns 1 for Bluey and Bubbler.

## Unused and cut content
- `HovercraftRacer_InitStats` (`0x0202CD4C`) first stores the top speed multiplied by the track's speed scale, then
  overwrites `+0x8F0` with the base speed times the upgrade modifier. The track scale therefore never reaches the
  hovercraft. It is not clear if this was intended.
- `BossRace_GetVehicleType` gives the first [Wizpig](Wizpig.md) race a hovercraft when the boss race mode is 3 (the
  "touch challenge" boss mode). No door starts Wizpig in that mode, so this hovercraft Wizpig race cannot be reached.
  See [Boss races](Boss_races.md) and [docs/unused.md](../docs/unused.md).

## See also
- [Car](Car.md), [Plane](Plane.md)
- [Vehicle upgrades](Vehicle_upgrades.md), [Zipper](Zipper.md)
