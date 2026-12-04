# Windmill Plains

Windmill Plains is the first track of [Dragon Forest](Dragon_Forest.md): a wide stretch of farmland with giant
windmills, haystacks and a fair bit of open sky. In [Adventure Mode](Adventure_Mode.md) you fly it in the
[Plane](Plane.md), but every vehicle is allowed here. Its door needs 16 balloons, and on the DS it has its own new
music.

| | |
|---|---|
| Type | Track |
| World | [Dragon Forest](Dragon_Forest.md) (track 1 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Plane |
| Balloons to enter | 16 (race), 23 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Windmill Plains theme (new in DS) |
| T.T.'s times | Car 2:31.55, Hovercraft 2:54.80, Plane 2:31.07 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x0218`, objects `0x020B`, Balloon Touch objects `0x02D0` |

## In the game

- **Getting there:** the first track door in Dragon Forest, which needs 16 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** all three. Adventure and the [Trophy Race](Trophy_Race.md) put you in the plane.
- **Laps:** three.
- **What is on the track:**
  - 24 [weapon balloons](Weapon_balloons.md): 8 red, 5 blue, 8 green, 1 yellow, 2 rainbow.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 4 ground [zippers](Zipper.md) plus 4 air rings that only the plane can use.
  - 23 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - Eight haystacks with eyes peeking out, and three turning windmill sails.
- **Balloon Touch Challenge:** opens after your first win against [Smokey](Smokey.md). 50 balloons and 12
  bananas. Bronze 40, silver 45, gold 50.
- **Trophy race:** the opening race of the Dragon Forest [Trophy Race](Trophy_Race.md).

### Tips and trivia

- The plane is the star here: T.T.'s plane ghost is the fastest of his three, but only by half a second over his
  car.
- 23 Rare Coins is the most of any Dragon Forest track.
- The computer racers get a slightly bigger speed bonus in the plane here than on most other tracks.
- The European release lowered two of the Power-Up Tokens a little, probably so they sit nicer on the ground.
- European names: *Plaines aux Moulins* (French), *Windmühlfeld* (German), *Valle dei Mulini* (Italian),
  *Valle de los Molinos* (Spanish). The leftover Japanese text calls it *Windmill Country*.

## Differences from the N64 version

- The track has a brand-new tune on the DS instead of sharing music with another course.

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_windmill_plains.lev`): set up in the code but the level file is
  missing, like all 20 of them. Its entry names the Greenwood Village music instead of Windmill Plains'. See
  [Unused content](Unused_content.md) and [../unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x23` (`forward_windmill_plains.lev`), BTC `0x37` (`btc_windmill_plains.lev`), Silver Coin
  `0x4B`, Token Tussle `0x5F`, cut reverse BTC `0x73`. Track index 12.
- **Vehicles:** table `0x0208CF7C` entry 12: default 2 (plane), mask 7 (all). `Track_IsVehicleAllowed`
  (`0x02041224`) / `Track_GetDefaultVehicle` (`0x02041240`); the default is forced by `RaceDoorMenu_StartSelected`
  and `TrophyRace_Start`.
- **Door:** track door in `dragon_forest`: `+0x1C` 16, `+0x20` 23.
- **Laps:** fixed at 3 for every race (`RaceScene_UpdateRace`, ov00 `0x020E3D60`).
- **Music:** `TUNE_WINDMILL` and its finish/replay pair (117/118/119). Name text `0x77A`.
- **World `0x0218`:** 124,946 bytes unpacked. Sky `0x0470`; fog on.
- **Placements `0x020B`** (387 records): group 103 `0x93` x8, `0x9A` x5, `0xB6` x8, `0x9C` x1, `0x9B` x2; group 7
  six Power-Up Tokens; group 5 23 `0x92`; group 6 8 `0x68`; zippers 4 `0x88` + 4 `0x8A` (group 202); 8 haystacks
  `0x54`, 3 windmill sails `0x2B`.
- **T.T. ghosts:** car `0x13E6`, hovercraft `0x13E7`, plane `0x13E8`.
- **Balloon Touch:** placements `0x02D0`, 50 `TouchBalloon` + 12 `TouchBanana`; thresholds 40/45 in the ov00 def.
- **CPU speed scale** (`Racer_GetTrackSpeedScale`, x4096, normal/hard): car 1.005/1.05, hovercraft 1.04/1.05,
  plane 1.08/1.12.
- **Trophy cup:** cup 3, race 1 (table `0x020998D8`).
- **EUR:** two Power-Up Token records lowered by about 0.9 units; otherwise the same.
- **Cut reverse BTC `0x73`:** names `TUNE_GREENWOOD_LITE` (42-44) and placement asset `0x0258`, which is not in
  `assets.bin`.

## See also

- [Dragon Forest](Dragon_Forest.md) - [Greenwood Village](Greenwood_Village.md) - [Smokey](Smokey.md) -
  [Boss races](Boss_races.md) - [Music](Music.md)
