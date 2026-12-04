# Weapon balloons

Weapon balloons are the coloured balloons floating over the tracks. Drive or fly through one and you get a weapon or a
helper item. There are five colours, and each colour has its own family of items. Grab the same colour again and the
item levels up, up to level 3. A [Power-Up Token](Power-Up_Token.md) can push the balloon you hold to a fourth,
super-powered level that is new in the DS game.

| | |
|---|---|
| Type | Item / pickup |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Colours | red, blue, green, yellow, rainbow |
| Levels | 1-3 by collecting; 4 with a [Power-Up Token](Power-Up_Token.md) |
| Most common | red (234 placed), then green, blue, yellow and rainbow |
| Asset IDs | objects `0x93` red, `0x9A` blue, `0xB6` green, `0x9C` yellow, `0x9B` rainbow |

## In the game

### Picking up and levelling
- Each balloon you pass gives you its item. You can only hold one colour at a time.
- **Same colour again:** the item goes up one level, to a maximum of level 3.
- **Different colour:** your old item is replaced by the new colour at level 1.
- **Power-Up Token:** press **X** while holding any balloon to jump straight to level 4. See
  [Power-Up Token](Power-Up_Token.md).
- Press **L** to use your item and **Y** to throw it away if you would rather wait for a different colour.

### Every item

| Colour | Level 1 | Level 2 | Level 3 | Level 4 (token) |
|---|---|---|---|---|
| Red | Missile | 5 Missiles | Guided Missile | Patroller |
| Blue | Boost 1 | Boost 2 | Boost 3 | Boost Vortex |
| Green | Oil | Mine | Bubble | Trickster |
| Yellow | Shield 1 | Shield 2 | Shield 3 | Cloak |
| Rainbow | Magnet 1 | Magnet 2 | Magnet 3 | Magna Missile |

#### Red: missiles
- **Missile:** one rocket fired straight ahead.
- **5 Missiles:** five shots, each one turning gently towards a target.
- **Guided Missile:** a homing missile that follows the track until it catches the racer in front of you.
- **Patroller:** a pod that sends out three rockets, spread evenly around you, after racers in range.

#### Blue: boosts
- **Boost 1 to 3:** a burst of speed, longer and faster at each level. Boosts 1 and 2 match the small and big
  [Zipper](Zipper.md) boosts; Boost 3 lasts longest.
- **Boost Vortex:** fires a rocket that drops an autopilot pickup. Autopilot steers for you, gives you a boost and a
  shield, and lets you tap for up to three more boosts, each one longer than the last.
- Like zippers, every boost lasts longer and goes faster if you **let go of the accelerator** while it runs.

#### Green: traps
- **Oil:** drops an oil slick behind you. Racers who hit it slide around for about six seconds. Hovercraft and planes
  drop a green slick instead of a black one.
- **Mine:** drops a spiky mine.
- **Bubble:** drops a bubble trap that catches a racer, floats them up and then pops.
- **Trickster:** five fake [Rare Coins](Rare_Coin.md). They look exactly like real coins in their bubbles, but they
  creep towards the nearest racer they can see and knock them about when they touch.

#### Yellow: shields
- **Shield 1 to 3:** a force field that blocks hits for about 7, 11 or 15 seconds.
- **Cloak:** the level-3 shield plus a flicker that makes your racer hard to see.

#### Rainbow: magnets
- **Magnet 1 to 3:** pulls you towards a racer ahead. Each level reaches further and pulls harder.
- **Magna Missile:** touch a rival on the touch screen to lock on. The missile rides on them and then blasts everyone
  close by.

### Tips
- Collecting three red balloons is worth it: the Guided Missile follows the track by itself, so you do not need to aim.
- Hold on to a shield while you lead; CPU racers use weapons too.
- Drop green traps on narrow parts of the track or just after a zipper, where racers cannot steer round them.
- In the third, touch-screen boss challenge, red balloons start at level 3 and a special "H" balloon gives a homing
  missile straight away.

## Differences from the N64 version
- Level 4 items and the [Power-Up Token](Power-Up_Token.md) are new.
- The red balloon's levels are arranged differently: on DS, level 2 is a burst of five missiles and level 3 the guided
  missile.
- Items are fired with the L Button and can be thrown away with Y.

## Technical details
For ROM hackers and the curious:

- **Objects** (`WeaponBalloon_Init` `0x020218A8`):

  | Type | Colour | Billboard | Placed |
  |---|---|---|---|
  | `0x93` | red (1) | `0x3D0` (`0x140B` "H" balloon in boss mode 3) | 234 |
  | `0x9A` | blue (2) | `0x3CD` | 115 |
  | `0xB6` | green (3) | `0x3CE` | 129 |
  | `0x9C` | yellow (4) | `0x3CF` | 42 |
  | `0x9B` | rainbow (5) | `0x432` | 34 |

  Balloons are in placement group 103 (with tokens in group 7), not spawned in Time Trial (byte `0x027E0B90`);
  tracks hold 3-17 each.
- **Pickup:** `Racer_CollectBalloon` (`0x02035CD0`): new colour resets the count, same colour adds 1 up to count 2
  (level 3). Sounds `0x29`-`0x2B`, `SE_PowerUp` (84). In boss mode 3 (global `0x020D0C24` = 3) red starts at count 2.
- **Names:** `Weapon_GetNameText` (`0x02028560`), texts `0x12B3` "Missile" to `0x12C6` "Magna Msl.";
  `Racer_GetWeaponId` gives the weapon number 1-20.
- **Controls** (scheme 3, `0x0209793C` -> `0x020978DC`): fire mask 3 (L), token mask 7 (X), discard mask 8 (Y,
  `Racer_DiscardWeapon`). CPU racers decide in `Racer_AIDecide*`.
- **Red** (`Racer_FireMissile`): L1 `Rocket` `0x143` with homing 0; L2 `Rocket` homing 1.0, 5 ammo; L3 `TrackRocket`
  `0x144` (`SE_homing_missile`), a homing `Rocket` instead in battle, Token Tussle and boss scenes; L4 `HomingMissile`
  pod `0x14C`, `HomingMissile_Fire` launches 3 `SalvoRocket` `0x14B` 120 degrees apart. Missile model `0x693`,
  explosion `0x11A`, trail `0x11B`, `SE_fire_missile`.
- **Blue** (`Racer_UseBoostWeapon` `0x020356C0`): boost kinds 3/4/5 from the table at `0x02097FA4` (see
  [Zipper](Zipper.md)); L4 `AutopilotRocket` `0x14D` -> `AutopilotPickup` `0x14E` -> `AutopilotEffect` (boost 6 and a
  shield, taps give boosts 7/8/9; text `0x14A9`).
- **Green** (`Racer_DropTrap`): L1 `OilSlick` `0x145` (car, model `0x70D`, `SE_oil_spill`) or `OilSlickB` `0x146`
  (hovercraft/plane, model `0x112A`, `SE_oil_spill_02`), slip 180 frames; L2 `Mine` `0x147` (model `0x70E`); L3
  `BubbleTrap` `0x148` (model `0x70F`, `SE_bubbles`, `SE_bal_pop`); L4 `MineB` `0x149`, 5 ammo, model `0x618` (the
  track coin model), `MineB_StateChase` moves `0x7B` per frame towards the nearest racer in line of sight.
- **Yellow** (`Racer_UseShield`): 210/330/450/450 frames at 30 per second; models `0x696`/`0x697`/`0x698`; Cloak
  toggles bounds flag `0x10` in `Racer_UpdateAuras`. `SE_force_field_01`/`_02`.
- **Rainbow** (`Racer_UseMagnet`): `Racer_StartMagnet` with (30, 15, `0xE1000`), (45, 60, `0x190000`), (60, 90,
  `0x384000`); models `0xCAD`-`0xCAF`, `SE_magnet_weapon`. L4 `MagnaMissile` `0x14F`, `MagnaMissile_Blast` hits racers
  within squared distance `0x24000` (`BlastShockwave` `0x11E`).

## Unused and cut content
- Each level-4 item has a named sound that is never played: `SE_Magna_Missile` (235), `SE_Boost_Vortex` (236),
  `SE_Trickster_Mine` (237) and `SE_Stealth_Shield` (239) are loaded but unused; `SE_Rocket_Patrol` (238) is never even
  loaded. The names hint at earlier item names ("Rocket Patrol", "Stealth Shield", "Trickster Mine"). See
  [docs/unused.md](../docs/unused.md).

## See also
- [Power-Up Token](Power-Up_Token.md), [Zipper](Zipper.md)
- [Battle Mode](Battle_Mode.md), [Boss races](Boss_races.md)
