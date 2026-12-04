# Zipper

Zippers are boost pads built into the tracks. Hit one and your vehicle shoots forward with a burst of speed. There are
three kinds: arrows painted on the ground, floating triangles on water, and rings in the air for planes. The big trick
of Diddy Kong Racing works on all of them: **let go of the accelerator** as you hit a zipper and you get a bigger,
longer boost.

| | |
|---|---|
| Type | Track object (boost pad) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Kinds | ground arrow, water triangle, air ring |
| Placed | 126 ground, 17 water, 68 air |
| Bonus | release the accelerator for a bigger boost |
| Asset IDs | objects `0x88` (ground), `0x89` (water), `0x8A` (air) |

## In the game

### The three kinds
| Kind | Looks like | Where | Who can use it |
|---|---|---|---|
| Ground zipper | an arrow on the road | most tracks | anyone who drives over it |
| Water zipper | a floating red and yellow triangle | water tracks | mostly the [Hovercraft](Hovercraft.md) |
| Air ring | an octagonal ring in the sky | 14 tracks | the [Plane](Plane.md) only; the rings are not there for other vehicles |

### The release trick
- Hit a zipper while holding **A** and you get a small boost with a short "zip" sound.
- Hit it with the accelerator **released** and you get a big boost with a louder sound. It lasts longer and the
  target speed is higher.
- It keeps paying off during the boost: while any boost runs, letting go of the accelerator makes it drain more
  slowly and push you faster. Press A again once it runs out.
- The same rule applies to boosts from blue [weapon balloons](Weapon_balloons.md).

### Zippers per track
| Track | Ground | Water | Air |
|---|---|---|---|
| [Ancient Lake](Ancient_Lake.md) | 2 | - | 4 |
| [Fossil Canyon](Fossil_Canyon.md) | 4 | - | 5 |
| [Jungle Falls](Jungle_Falls.md) | 4 | - | 3 |
| [Hot Top Volcano](Hot_Top_Volcano.md) | - | - | 3 |
| [Everfrost Peak](Everfrost_Peak.md) | 6 | - | 3 |
| [Walrus Cove](Walrus_Cove.md) | 4 | - | - |
| [Snowball Valley](Snowball_Valley.md) | 2 | - | - |
| [Frosty Village](Frosty_Village.md) | 13 | - | 7 |
| [Whale Bay](Whale_Bay.md) | - | 4 | - |
| [Crescent Island](Crescent_Island.md) | 4 | - | - |
| [Pirate Lagoon](Pirate_Lagoon.md) | - | 4 | - |
| [Treasure Caves](Treasure_Caves.md) | 4 | - | 4 |
| [Windmill Plains](Windmill_Plains.md) | 4 | - | 4 |
| [Greenwood Village](Greenwood_Village.md) | 6 | - | - |
| [Boulder Canyon](Boulder_Canyon.md) | 2 | 3 | - |
| [Haunted Woods](Haunted_Woods.md) | 5 | - | - |
| [Spacedust Alley](Spacedust_Alley.md) | 6 | - | 3 |
| [Darkmoon Caverns](Darkmoon_Caverns.md) | 4 | - | - |
| [Spaceport Alpha](Spaceport_Alpha.md) | 8 | - | 4 |
| [Star City](Star_City.md) | 5 | - | 5 |
| [Thunder Cove](Thunder_Cove.md) | 9 | 2 | 8 |
| [Meandering Mount](Meandering_Mount.md) | 13 | - | 8 |
| [Splashdown Pass](Splashdown_Pass.md) | 8 | - | - |
| [Strangled Shrine](Strangled_Shrine.md) | 4 | 4 | 7 |

Every track with air rings allows the plane, so none of the rings go to waste.

## Technical details
For ROM hackers and the curious:

- **Objects:** `Zipper_Init` (`0x0203DE5C`). Type `0x88` is a ground billboard (`0x41B`) that collects nearby floor
  faces (`World_CollectFacesInSphere`, `Collision_FilterRequire400Obj088`); `0x89` uses model `0x3FD`; `0x8A` model
  `0x375`. Minimap icons `0x758` (ground) and `0x759` (water and air). `Zipper_GetBoostDirection` gives the boost
  heading. Air rings are only in placement group 202, which is spawned for the plane.
- **Hit:** `Racer_OnCollide` sets hit bit 1 in racer `+0x284`. `Racer_ProcessHitFlags` (`0x02038FD4`) then checks
  the accelerate flag (racer `+0x174`): held gives boost kind 1 and `SE_zipper_01` (46); released gives kind 2 and
  `SE_zipper_big` (56). No vehicle check was found in the zipper path.
- **Boost table** at `0x02097FA4`, `0x1C` bytes per kind; `Racer_StartBoost` (`0x020340B4`) copies the entry and its
  timer. `Racer_UpdateBoost` (`0x02038EBC`) drains the timer by `0x1333` per frame with the throttle released and
  `0x1800` with it held, and steers the speed towards the released or held target:

  | Kind | Use | Timer | Speed held / released | Lerp |
  |---|---|---|---|---|
  | 1 | zipper, throttle held | `0x19000` | `0x800` / `0x1000` | `0x400` |
  | 2 | zipper, throttle released | `0x23000` | `0x1000` / `0x1200` | `0x600` |
  | 3, 4 | Boost 1, Boost 2 (same as 1, 2) | | | |
  | 5 | Boost 3 | `0x3C000` | `0x1200` / `0x1500` | `0x800` |
  | 6 | autopilot start | `0x28000` | | |
  | 7, 8, 9 | autopilot taps | `0x2D000`, `0x32000`, `0x3C000` | | |
  | 10 | start meter (timer scaled by power) | `0x3C000` | | |
  | 11, 12 | button start boost, perfect start | `0x19000`, `0x28000` | | |
  | 13 | fixed track launchers (`Racer_UpdateTrackLaunchers`) | `0x3E7000` | | |

- **Placement counts** (from the track placement lists): 126 ground, 17 water (Whale Bay, Pirate Lagoon, Boulder
  Canyon, Thunder Cove, Strangled Shrine), 68 air on 14 tracks.

## See also
- [Weapon balloons](Weapon_balloons.md) (blue boosts)
- [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md)
