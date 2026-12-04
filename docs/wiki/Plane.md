# Plane

The plane is a small propeller plane that flies over the track instead of driving on it. You steer it left and right
and up and down, so it can take short cuts through the air, fly over hazards and grab air-ring
[zippers](Zipper.md) that the other vehicles cannot use. It is allowed on 15 of the 24 tracks and is the vehicle for
the high, open courses such as [Hot Top Volcano](Hot_Top_Volcano.md) and [Spaceport Alpha](Spaceport_Alpha.md).

| | |
|---|---|
| Type | Vehicle |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Allowed on | 15 of the 24 race tracks, plus one battle arena |
| Adventure default on | 6 tracks |
| Boss races | [Smokey](Smokey.md), second [Wizpig](Wizpig.md) race |
| Special | flies; only vehicle that can use air-ring zippers |
| Start boost | spin the propeller with the stylus ("SPIN") |
| Asset IDs | model `0x56E`; objects `0xF9` (player), `0xFF` (boss race) |

## In the game

### Flying
- Hold **A** to accelerate and **B** to brake. Steer left and right as usual, and up and down with the +Control Pad
  to climb and dive.
- In the air the plane wobbles a little, and at speed it draws white trails from its wing tips.
- On paper its top speed is above the hovercraft's and at or below the car's. Heavy racers are faster in the air too.
- When planes bump into each other, the heavier and faster one shoves the other aside, so light racers should avoid
  mid-air contact with Krunch or Wizpig.
- If you get hit while touching the ground, the plane spins round before you can fly on.

### Where you can use it
The plane is allowed on every track except these nine:

| World | Tracks without the plane |
|---|---|
| [Snowflake Mountain](Snowflake_Mountain.md) | [Walrus Cove](Walrus_Cove.md), [Snowball Valley](Snowball_Valley.md) |
| [Sherbet Island](Sherbet_Island.md) | [Whale Bay](Whale_Bay.md), [Crescent Island](Crescent_Island.md), [Pirate Lagoon](Pirate_Lagoon.md) |
| [Dragon Forest](Dragon_Forest.md) | [Greenwood Village](Greenwood_Village.md), [Boulder Canyon](Boulder_Canyon.md), [Haunted Woods](Haunted_Woods.md) |
| [Future Fun Land](Future_Fun_Land.md) | [Darkmoon Caverns](Darkmoon_Caverns.md) |

Adventure puts you in the plane on Hot Top Volcano, [Everfrost Peak](Everfrost_Peak.md),
[Windmill Plains](Windmill_Plains.md), [Spacedust Alley](Spacedust_Alley.md), Spaceport Alpha and
[Splashdown Pass](Splashdown_Pass.md).

In [Battle Mode](Battle_Mode.md) the plane is the only vehicle in [Fire Mountain](Fire_Mountain.md).

[Smokey](Smokey.md) and the final [Wizpig](Wizpig.md) race are flown in planes.

### Boosts
- Fly through the octagonal **air rings** for a boost. They only appear when you race in the plane, on 14 tracks.
  Ground zippers work too if you skim over them.
- Let go of the accelerator as you pass through a zipper for a bigger boost.
- **Start boost:** before a race the touch screen says "SPIN". Draw quick circles around the propeller with the stylus;
  the faster and smoother you circle, the fuller the meter and the longer your boost at the start.
- In the hub, [Taj](Taj.md) offers a plane race once you have 4 [Golden Balloons](Golden_Balloon.md).

### Upgrades and paint
The plane has its own bodywork in [Taj's Wishes Menu](Taj_Wishes_Menu.md) and can be painted for free. See
[Vehicle upgrades](Vehicle_upgrades.md).

## Differences from the N64 version
- The plane can no longer do loops or barrel rolls; no stunt routine was found in the DS plane code.
- The propeller start boost and the bodywork upgrades are new.

## Technical details
For ROM hackers and the curious:

- **Track permissions:** mask bit 2 in the `0x0208CF7C` records (`Track_IsVehicleAllowed` `0x02041224`) is set on 15
  race tracks. Default vehicle 2 on Hot Top Volcano, Everfrost Peak, Windmill Plains, Spacedust Alley, Spaceport Alpha
  and Splashdown Pass. Arena 24 (Fire Mountain) is plane only.
- **Classes:** `PlaneRacer` `0xF9`, network remote `0xFC`, boss race `0xFF`, `PreviewPlane` `0x13E`, lobby `0x141`,
  `PlaneStartBoost` `0x102`.
- **Physics:** `PlaneRacer_UpdateVehiclePhysics` (`0x02030DB0`) turns the control flags into speed `+0xC84`, heading,
  climb and lift. `PlaneRacer_UpdateWobble` adds two random sine wobbles while airborne. `PlaneRacer_CalcPitchRoll`
  only tilts the plane to the ground when it has ground contact. `PlaneRacer_UpdateWingTrails` draws the trails for
  the local player when airborne and faster than 1.5.
- **Hits:** `PlaneRacer_UpdateHitLaunch` starts `PlaneRacer_StartYawSpin` on ground contact within 30 frames of a hit.
- **Bumps:** `PlaneRacer_UpdateCollisionMass` sets the body collider mass to stats `+0x00` (the weight class) plus
  the clamped speed ratio. `Racer_OnCollide` uses `m1*m2/(m1+m2)`.
- **Stats:** fields `+0x14` top speed (upgrade modifier 2, stored to `+0xD40`), `+0x18` (modifier 11), `+0x1C`
  (modifier 10) and `+0x20` (modifier 5, "acceleration") of the per-character block at `0x02097C08`. Top speeds run
  from `0x5700` to `0x5E00`. `Racer_GetAiSpeedForRank` uses a plane base of `0x5E00`.
- **Air rings:** `Zipper` type `0x8A` (model `0x375`), 68 placed on 14 tracks, all in placement group 202, which is
  only spawned for the plane.
- **Start boost:** `PlaneStartBoost_UpdateSpin` adds `0x2EE` power when the touch moves to the next quadrant within 3
  frames, `0x177` within 7 frames. Prompt `0x1183` "SPIN". Result: boost kind 10 via `Racer_StartScaledBoost`.
- **Sound:** engine table `0x02097604`: `SE_by_plane_02`-`04`.
- **Body parts:** `Vehicle_GetBodyPartIndex`, table `0x02098B80`.
- **Boss:** `BossRace_GetVehicleType` (ov03 `0x020E4984`) returns 2 for Smokey and the second Wizpig race.

## Unused and cut content
- `SE_by_plane_01` (sound 224) is loaded with the plane but never played.
- A **gold plane** billboard quad (`0x0E71`), next to a gold kart (`0x0E70`), is never drawn.
- See [../unused.md](../unused.md).

## See also
- [Car](Car.md), [Hovercraft](Hovercraft.md)
- [Vehicle upgrades](Vehicle_upgrades.md), [Zipper](Zipper.md)
