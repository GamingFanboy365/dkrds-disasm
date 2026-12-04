# Star City

Star City is the fourth and last track of [Future Fun Land](Future_Fun_Land.md): a futuristic city with a
monorail train and a water fountain along the route. You race it in the [Car](Car.md) in
[Adventure Mode](Adventure_Mode.md), but every vehicle is allowed. Its door needs 41 balloons.

| | |
|---|---|
| Type | Track |
| World | [Future Fun Land](Future_Fun_Land.md) (track 4 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Car |
| Balloons to enter | 41 (race), 45 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Star City theme |
| T.T.'s times | Car 2:13.97, Hovercraft 2:42.13, Plane 2:07.70 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x031E`, objects `0x0208`, Balloon Touch objects `0x02CD` |

## In the game

- **Getting there:** the last Future Fun Land track door, which needs 41 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** all three; the car is the default for Adventure and the [Trophy Race](Trophy_Race.md).
- **Laps:** three.
- **What is on the track:**
  - 20 [weapon balloons](Weapon_balloons.md): 4 red, 5 blue, 8 green, 3 yellow, and no rainbow ones.
  - 5 [Power-Up Tokens](Power-Up_Token.md).
  - 5 ground [zippers](Zipper.md) and 5 air rings for the plane.
  - 17 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - **The monorail:** a two-car train that starts moving when you reach a trigger spot, and you can hear it move
    past you.
  - A water fountain and 15 trees.
- **Balloon Touch Challenge:** opens once you have won all four Future Fun Land races. 50 balloons and 10
  bananas, among 15 trees. Bronze 40, silver 45, gold 50.
- **Trophy race:** the final race of the Future Fun Land [Trophy Race](Trophy_Race.md). Winning that trophy is
  part of what you need before the last race against [Wizpig](Wizpig.md).

### Tips and trivia

- **Rings or fountain?** The Balloon Touch Challenge version has a decoration of two crossed blue rings spinning
  in the air. The normal race does not have the rings, but it has the water fountain, which the Balloon Touch
  version lacks.
- Even though the car is the default, T.T.'s plane ghost (2:07.70) is six seconds quicker than his car.
- European names: *Ville Lumière* (French), *Star City* (German), *Città Stellare* (Italian), *Ciudad Cometa*
  (Spanish). The leftover Japanese text also calls it *Star City*.

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_star_city.lev`): set up in the code, level file missing. See
  [Unused content](Unused_content.md) and [../unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x28` (`forward_star_city.lev`), BTC `0x3C` (`btc_star_city.lev`), Silver Coin `0x50`, Token
  Tussle `0x64`, cut reverse BTC `0x78`. Track index 19.
- **Vehicles:** table `0x0208CF7C` entry 19: default 0 (car), mask 7 (all).
- **Door:** track door in `future_fun_land`: `+0x1C` 41, `+0x20` 45.
- **Music:** `TUNE_STAR_CITY` set (57/58/59). Name text `0x781`.
- **World `0x031E`:** 182,840 bytes unpacked. Its ID is out of sequence with the other race worlds
  (`0x0218`-`0x0223`), like `0x0320` (Walrus Cove) and `0x0321` (Everfrost Peak); `0x031F` does not exist. These
  were probably rebuilt for the DS. Sky `0x046C`; no fog.
- **Placements `0x0208`** (360 records): group 103 `0x93` x4, `0x9A` x5, `0xB6` x8, `0x9C` x3 (no `0x9B`); group 7
  five tokens (`0x94`, `0x95`, `0x98`, `0x99` x2); group 5 17 `0x92`; group 6 8 `0x68`; zippers 5 `0x88` + 5
  `0x8A`. Props: `Monorail` `0x51` with its `ActivationZone`, `WaterFountain` `0x3A`, 15 `ShakeTree` `0x91`.
- **T.T. ghosts:** car `0x13F5`, hovercraft `0x13F6`, plane `0x13F7`.
- **Balloon Touch:** placements `0x02CD`, 10 `TouchBanana`, 15 `0x91`, the crossed-rings object `0x002`;
  thresholds 40/45.
- **CPU speed scale:** default values.
- **Trophy cup:** cup 4, race 4.
- **Cut reverse BTC `0x78`:** sky `0x0463`, placement asset `0x0255` (not in `assets.bin`).

## See also

- [Future Fun Land](Future_Fun_Land.md) - [Spaceport Alpha](Spaceport_Alpha.md) - [Wizpig](Wizpig.md) -
  [Boss races](Boss_races.md)
