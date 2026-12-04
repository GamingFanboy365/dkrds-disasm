# Darkmoon Caverns

Darkmoon Caverns is the second track of [Future Fun Land](Future_Fun_Land.md): a race through dark tunnels inside a
moon. You race it in the [Car](Car.md) in [Adventure Mode](Adventure_Mode.md); the
[Hovercraft](Hovercraft.md) is the only other choice. Its door needs 39 balloons.

| | |
|---|---|
| Type | Track |
| World | [Future Fun Land](Future_Fun_Land.md) (track 2 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft |
| Adventure vehicle | Car |
| Balloons to enter | 39 (race), 43 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Darkmoon Caverns theme |
| T.T.'s times | Car 2:24.87, Hovercraft 2:55.67 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x021B`, objects `0x0202`, Balloon Touch objects `0x02C7` |

## In the game

- **Getting there:** a Future Fun Land track door that needs 39 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car (default) or hovercraft. No plane.
- **Laps:** three.
- **What is on the track:**
  - 23 [weapon balloons](Weapon_balloons.md): 8 red, 3 blue, 9 green, 2 yellow, 1 rainbow.
  - Only 4 [Power-Up Tokens](Power-Up_Token.md), the fewest of any track in Dragon Forest or Future Fun Land.
  - 4 ground [zippers](Zipper.md).
  - 20 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
- **Balloon Touch Challenge:** opens once you have won all four Future Fun Land races. 50 balloons and 12
  bananas. Bronze 40, silver 45, gold 50.
- **Trophy race:** race 2 of the Future Fun Land [Trophy Race](Trophy_Race.md).

### Tips and trivia

- Like Spaceport Alpha and Star City, Darkmoon Caverns has no distance fog; only Spacedust Alley in this world
  uses it.
- T.T.'s hovercraft time (2:55.67) is the slowest of all his ghosts on the Future Fun Land tracks.
- European names: *Cavernes Lunaires* (French), *Mondscheinhöhlen* (German), *Caverne Lunari* (Italian),
  *Cavernas Lunares* (Spanish). The leftover Japanese text calls it *Darkmoon Tunnel*.

## Unused and cut content

- **Two unused camera spots:** two of the placed race-camera viewpoints can never be picked by the camera code.
  See [Unused content](Unused_content.md).
- **Ghost copy:** the plane slot of T.T.'s ghosts is a copy of the car ghost; the plane is not allowed.
- **Reverse Balloon Touch Challenge** (`reverse_btc_darkmoon_caverns.lev`): set up in the code, level file
  missing. See [../unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x26` (`forward_darkmoon_caverns.lev`), BTC `0x3A` (`btc_darkmoon_caverns.lev`), Silver Coin
  `0x4E`, Token Tussle `0x62`, cut reverse BTC `0x76`. Track index 17.
- **Vehicles:** table `0x0208CF7C` entry 17: default 0 (car), mask 3 (car + hovercraft).
- **Door:** track door in `future_fun_land`: `+0x1C` 39, `+0x20` 43.
- **Music:** `TUNE_DARK_MOON` set (48/49/50). Name text `0x77F`.
- **World `0x021B`:** 160,680 bytes unpacked. Sky `0x046C`; fog pointer 0 (none).
- **Placements `0x0202`** (309 records): group 103 `0x93` x8, `0x9A` x3, `0xB6` x9, `0x9C` x2, `0x9B` x1; group 7
  four tokens (`0x94`-`0x97`); group 5 20 `0x92`; group 6 8 `0x68`; 4 `0x88` zippers.
- **T.T. ghosts:** car `0x13EF`, hovercraft `0x13F0`, plane slot `0x13F1` (copy of the car ghost).
- **Balloon Touch:** placements `0x02C7`, 12 `TouchBanana`; thresholds 40/45.
- **CPU speed scale:** default values.
- **Camera:** two spots in `0x0202` are ruled out by `TrackCamera_FindSpotForSegment` (see `../docs/unused.md`).
- **Trophy cup:** cup 4, race 2.
- **Cut reverse BTC `0x76`:** sky `0x0463`, placement asset `0x024F` (not in `assets.bin`).

## See also

- [Future Fun Land](Future_Fun_Land.md) - [Spacedust Alley](Spacedust_Alley.md) - [Spaceport Alpha](Spaceport_Alpha.md)
