# Spaceport Alpha

Spaceport Alpha is the third track of [Future Fun Land](Future_Fun_Land.md): a busy space base with hidden laser
turrets that open fire as you pass. In [Adventure Mode](Adventure_Mode.md) you fly it in the
[Plane](Plane.md), but every vehicle is allowed. Its door needs 40 balloons, and on the DS it has a brand-new tune.

| | |
|---|---|
| Type | Track |
| World | [Future Fun Land](Future_Fun_Land.md) (track 3 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Plane |
| Balloons to enter | 40 (race), 44 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | New space theme (new in DS) |
| T.T.'s times | Car 2:14.77, Hovercraft 2:37.27, Plane 2:06.97 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x0223`, objects `0x0205`, Balloon Touch objects `0x02CA` |

## In the game

- **Getting there:** a Future Fun Land track door that needs 40 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** all three. Adventure and the [Trophy Race](Trophy_Race.md) use the plane.
- **Laps:** three.
- **What is on the track:**
  - 24 [weapon balloons](Weapon_balloons.md): 7 red, 4 blue, 7 green, 6 yellow, and no rainbow ones.
  - 5 [Power-Up Tokens](Power-Up_Token.md).
  - 8 ground [zippers](Zipper.md) and 4 air rings for the plane, the most zippers in Future Fun Land.
  - 30 [Rare Coins](Rare_Coin.md) (Adventure), the most of any track in Dragon Forest or Future Fun Land, and 8
    [Silver Coins](Silver_Coin.md) ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - **Laser turrets:** two hidden turrets start shooting laser bolts across the track when you drive past their
    trigger spots.
- **Balloon Touch Challenge:** opens once you have won all four Future Fun Land races. 50 balloons and 10
  bananas. Bronze 40, silver 45, gold 50.
- **Trophy race:** race 3 of the Future Fun Land [Trophy Race](Trophy_Race.md).

### Tips and trivia

- Six yellow balloons is a lot: most tracks have only one or two.
- The DS gives Spaceport Alpha a new tune, and its old N64 theme moved over to
  [Spacedust Alley](Spacedust_Alley.md).
- European names: *Spatial Alpha* (French), *Raumhafen Alpha* (German), *Base Alpha* (Italian), *Estación Alfa*
  (Spanish). The leftover Japanese text calls it *Spaceport A*.

## Differences from the N64 version

- New music (see trivia).

## Unused and cut content

- **A trigger that never appears:** one of the laser trigger zones is placed in a group the game never loads, so
  it is never there. See [Unused content](Unused_content.md).
- **Reverse Balloon Touch Challenge** (`reverse_btc_spaceport_alpha.lev`): set up in the code, level file missing.
  Its entry names the old Spaceport tune (the one Spacedust Alley uses now). See [../unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x27` (`forward_spaceport_alpha.lev`), BTC `0x3B` (`btc_spaceport_alpha.lev`), Silver Coin
  `0x4F`, Token Tussle `0x63`, cut reverse BTC `0x77`. Track index 18.
- **Vehicles:** table `0x0208CF7C` entry 18: default 2 (plane), mask 7 (all).
- **Door:** track door in `future_fun_land`: `+0x1C` 40, `+0x20` 44.
- **Music:** `TUNE_NEW_SPACE` set (64/65/66). Name text `0x780`.
- **World `0x0223`:** 209,354 bytes unpacked. Sky `0x046C`; no fog.
- **Placements `0x0205`** (366 records): group 103 `0x93` x7, `0x9A` x4, `0xB6` x7, `0x9C` x6 (no `0x9B`); group 7
  five tokens; group 5 30 `0x92`; group 6 8 `0x68`; zippers 8 `0x88` + 4 `0x8A`. Props: `LaserEmitter` `0x45` x2
  with `ActivationZone`s; one zone sits in spawn group 555, which nothing requests (already in `../docs/unused.md`).
- **T.T. ghosts:** car `0x13F2`, hovercraft `0x13F3`, plane `0x13F4`.
- **Balloon Touch:** placements `0x02CA`, 10 `TouchBanana`; thresholds 40/45.
- **CPU speed scale:** default values.
- **Trophy cup:** cup 4, race 3.
- **Cut reverse BTC `0x77`:** names `TUNE_SPACE_PORT` (51-53), sky `0x0462`, placement asset `0x0252` (absent;
  the same ID as the reverse Spacedust Alley entry).

## See also

- [Future Fun Land](Future_Fun_Land.md) - [Spacedust Alley](Spacedust_Alley.md) - [Star City](Star_City.md) -
  [Music](Music.md)
