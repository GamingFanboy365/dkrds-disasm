# Spacedust Alley

Spacedust Alley is the first track of [Future Fun Land](Future_Fun_Land.md): a race through outer space, between
floating platforms, tumbling asteroids and a spaceship that shoots lasers at you. In
[Adventure Mode](Adventure_Mode.md) you fly it in the [Plane](Plane.md), but all three vehicles are allowed. Its
door needs 37 balloons.

| | |
|---|---|
| Type | Track |
| World | [Future Fun Land](Future_Fun_Land.md) (track 1 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Plane |
| Balloons to enter | 37 (race), 42 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | The old Spaceport Alpha theme |
| T.T.'s times | Car 2:26.05, Hovercraft 2:47.00, Plane 2:17.33 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x021C`, objects `0x01FF`, Balloon Touch objects `0x02C4` |

## In the game

- **Getting there:** the first Future Fun Land track door, which needs 37 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** all three. Adventure and the [Trophy Race](Trophy_Race.md) use the plane.
- **Laps:** three.
- **What is on the track:**
  - 24 [weapon balloons](Weapon_balloons.md): 7 red, 6 blue, 8 green, 1 yellow, 2 rainbow.
  - Only 5 [Power-Up Tokens](Power-Up_Token.md), one fewer than usual.
  - 6 ground [zippers](Zipper.md) and 3 air rings for the plane.
  - 15 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - **Hazards:** a spaceship that flies a set route firing laser bolts, two rolling asteroids, and twelve crackling
    electric hazards.
  - 17 trees along the track.
- **Balloon Touch Challenge:** opens once you have won all four Future Fun Land races. 50 balloons and 14
  bananas, with 18 of the same trees and the two asteroids. Bronze 40, silver 45, gold 50.
- **Trophy race:** the opening race of the Future Fun Land [Trophy Race](Trophy_Race.md).

### Tips and trivia

- The music is a swap: Spacedust Alley plays the tune that Spaceport Alpha had on the N64, while Spaceport Alpha
  gets a brand-new tune on the DS.
- The laser spaceship, the asteroids and the electric hazards also turn up in the final race against
  [Wizpig](Wizpig.md) ([Boss races](Boss_races.md)).
- European names: *Allée Spatiale* (French), *Sternenstauballee* (German), *Viale Spaziale* (Italian), *Avenida
  Espacial* (Spanish). The leftover Japanese text calls it *Stardust Alley*.

## Differences from the N64 version

- New music (see trivia): the old Spaceport Alpha tune moved here.

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_space_dust_alley.lev`): set up in the code, level file missing.
  Its entry names the new Spaceport Alpha music rather than this track's tune. See
  [Unused content](Unused_content.md) and [../unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x25` (`forward_space_dust_alley.lev`), BTC `0x39` (`btc_space_dust_alley.lev`), Silver Coin
  `0x4D`, Token Tussle `0x61`, cut reverse BTC `0x75`. Track index 16.
- **Vehicles:** table `0x0208CF7C` entry 16: default 2 (plane), mask 7 (all).
- **Door:** track door in `future_fun_land`: `+0x1C` 37, `+0x20` 42. In Future Fun Land a door switches to the BTC
  once `Hub_GetTracksCompleted` reports all four races won (there is no boss).
- **Music:** `TUNE_SPACE_PORT` set (51/52/53). Name text `0x77E`.
- **World `0x021C`:** 131,210 bytes unpacked. Sky `0x046D`; fog on.
- **Placements `0x01FF`** (470 records): group 103 `0x93` x7, `0x9A` x6, `0xB6` x8, `0x9C` x1, `0x9B` x2; group 7
  five tokens (`0x95`, `0x96` x2, `0x97`, `0x98`; no `0x94` or `0x99`); group 5 15 `0x92`; group 6 8 `0x68`;
  zippers 6 `0x88` + 3 `0x8A`. Props: `LaserSpaceship` `0x57`, `RollingAsteroid` `0xA6` x2, `ElectricHazard`
  `0xE6` x12, `ShakeTree` `0x86` x17, one `ActivationZone`.
- **T.T. ghosts:** car `0x13EC`, hovercraft `0x13ED`, plane `0x13EE`.
- **Balloon Touch:** placements `0x02C4`, 14 `TouchBanana`, 18 `0x86`, 2 asteroids; thresholds 40/45.
- **CPU speed scale:** default values (1.005 normal; 1.05 car/hovercraft and 1.15 plane in hard modes).
- **Trophy cup:** cup 4, race 1.
- **Cut reverse BTC `0x75`:** names `TUNE_NEW_SPACE` (64-66), the opposite of the live scenes; placement asset
  `0x0252` (not in `assets.bin`, and also named by `0x77`).

## See also

- [Future Fun Land](Future_Fun_Land.md) - [Spaceport Alpha](Spaceport_Alpha.md) - [Darkmoon Caverns](Darkmoon_Caverns.md)
  - [Music](Music.md)
