# Greenwood Village

Greenwood Village is the second track of [Dragon Forest](Dragon_Forest.md): a twisting run through a medieval
village and its castle grounds. You race it in the [Car](Car.md) in [Adventure Mode](Adventure_Mode.md); the
[Hovercraft](Hovercraft.md) is the only other choice. Its door needs 17 balloons.

| | |
|---|---|
| Type | Track |
| World | [Dragon Forest](Dragon_Forest.md) (track 2 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft |
| Adventure vehicle | Car |
| Balloons to enter | 17 (race), 24 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Greenwood Village theme |
| T.T.'s times | Car 1:54.60, Hovercraft 2:19.97 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x0222`, objects `0x0211`, Balloon Touch objects `0x02D6` |

## In the game

- **Getting there:** a Dragon Forest track door that needs 17 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car (default) or hovercraft. No plane.
- **Laps:** three.
- **What is on the track:**
  - 15 [weapon balloons](Weapon_balloons.md): 5 red, 1 blue, 6 green, 2 yellow, 1 rainbow.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 6 ground [zippers](Zipper.md).
  - 14 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
- **Balloon Touch Challenge:** opens after your first win against [Smokey](Smokey.md). 50 balloons and 12
  bananas. Bronze 40, silver 45, gold 50.
- **Trophy race:** race 2 of the Dragon Forest [Trophy Race](Trophy_Race.md).

### Tips and trivia

- The computer racers are tuned to be quick here: their cars get the biggest speed bonus of any track in Dragon Forest,
  Future Fun Land or DK Island (about 17%, or 20% in [Adventure 2](Adventure_2.md), online and in Adventure trophy races), so expect a tough
  fight.
- At under two minutes, T.T.'s car time is the shortest of the four Dragon Forest tracks.
- European names: *Village Luxuriant* (French), *Grünholzweiler* (German), *Borgo Verdiboschi* (Italian),
  *Aldea Bosque Verde* (Spanish). The leftover Japanese text calls it *Greenwood Village* as well.

## Unused and cut content

- **Ghost copy:** the plane slot of T.T.'s ghosts is a copy of his car ghost. The plane is not allowed, so it is
  never used.
- **Reverse Balloon Touch Challenge** (`reverse_btc_greenwood_village.lev`): set up in the code, level file
  missing. See [Unused content](Unused_content.md) and [../unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x22` (`forward_greenwood_village.lev`), BTC `0x36` (`btc_greenwood_village.lev`), Silver
  Coin `0x4A`, Token Tussle `0x5E`, cut reverse BTC `0x72`. Track index 13.
- **Vehicles:** table `0x0208CF7C` entry 13: default 0 (car), mask 3 (car + hovercraft).
- **Door:** track door in `dragon_forest`: `+0x1C` 17, `+0x20` 24.
- **Music:** `TUNE_GREENWOOD_LITE` / `_FINISH` / `_REPLAY` (42/43/44). Name text `0x77B`.
- **World `0x0222`:** 194,846 bytes unpacked. Sky `0x0468`; fog on.
- **Placements `0x0211`** (275 records): group 103 `0x93` x5, `0x9A` x1, `0xB6` x6, `0x9C` x2, `0x9B` x1; group 7
  six tokens; group 5 14 `0x92`; group 6 8 `0x68`; 6 `0x88` zippers.
- **T.T. ghosts:** car `0x13E3`, hovercraft `0x13E4`, plane slot `0x13E5` (copy of the car ghost).
- **Balloon Touch:** placements `0x02D6`, 12 `TouchBanana`; thresholds 40/45.
- **CPU speed scale** (`Racer_GetTrackSpeedScale`, normal/hard): car 1.17/1.20, hovercraft 1.10/1.15, plane
  1.005/1.15 (unreachable).
- **Trophy cup:** cup 3, race 2.
- **Cut reverse BTC `0x72`:** placement asset `0x025C`, not in `assets.bin`.

## See also

- [Dragon Forest](Dragon_Forest.md) - [Windmill Plains](Windmill_Plains.md) - [Boulder Canyon](Boulder_Canyon.md)
