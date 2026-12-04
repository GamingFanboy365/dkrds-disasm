# Power-Up Token

The Power-Up Token is a blue badge with a yellow arrow pointing up. Pick one up during a race and you can use it to
turn the [weapon balloon](Weapon_balloons.md) item you are holding into its super level-4 version straight away, no
matter what level it was. The tokens are new in the DS game and are what make the level-4 weapons possible.

| | |
|---|---|
| Type | Item / pickup |
| First appearance | New in DS |
| Use | press X while holding a balloon item |
| Hold at once | 1 |
| Found | 3-6 per track, 131 in all |
| Asset IDs | model `0xE6B`; objects `0x94`-`0x99` |

## In the game
- Tokens float on the track like balloons. Drive through one to keep it; you hear a jingle. You can carry only one.
- Hold any [weapon balloon](Weapon_balloons.md) item and press **X**. The item jumps to level 4 and the token is used
  up:

  | Balloon | Becomes |
  |---|---|
  | Red | Patroller |
  | Blue | Boost Vortex |
  | Green | Trickster (5 fake coins) |
  | Yellow | Cloak |
  | Rainbow | Magna Missile |

- If you press X with no item, or with an item that is already level 4, you hear a "no" sound and keep the token.
- The token works the same on a level 1 item as on a level 3 one, so you do not need to collect three balloons first.
  Use it on the first balloon you get if you want the super weapon fast.
- Tokens appear together with the balloons, so you will not find them in [Time Trial](Time_Trial.md).

## Differences from the N64 version
- New in DS. The N64 game had no level-4 items.

## Technical details
For ROM hackers and the curious:

- **Objects:** types `0x94`-`0x99` (TrackItem class), 131 placed over the 24 tracks (3 on Strangled Shrine, up to 6 on
  most). Model `0xE6B`. Placement group 7, spawned together with the balloons' group 103 whenever the Time Trial byte `0x027E0B90` is 0.
- **Pickup:** `Racer_SetUpgradeToken` sets racer `+0x890` and plays `SE_key_01` (`0x23`).
- **Use:** button mask 7 (X in scheme 3). `Racer_UpgradeWeaponToMax` (`0x02035E74`): if a balloon is held and its
  count is below 3, the count becomes 3 (level 4) with 1 shot (5 for Trickster), `SE_PowerUp` plays and the token is
  cleared; otherwise `SE_fail`.

## See also
- [Weapon balloons](Weapon_balloons.md)
- [Zipper](Zipper.md), [Rare Coin](Rare_Coin.md)
