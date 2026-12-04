# Treasure Caves

Treasure Caves is the last and most expensive track of [Sherbet Island](Sherbet_Island.md): a short course
through torch-lit caves. Its door needs sixteen balloons. All three vehicles are allowed, the [Car](Car.md) is used
in [Adventure Mode](Adventure_Mode.md), and the DS version gives it a new music track.

| | |
|---|---|
| Type | Track |
| World | [Sherbet Island](Sherbet_Island.md) (track 4 of 4) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Car |
| Balloons to enter | 16 (race), 22 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | New beach theme (new for DS) |
| T.T.'s times | Car 1:17.77, Hovercraft 1:27.53, Plane 1:14.80 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x0226`, objects `0x01FC`, Balloon Touch objects `0x02C1` |

## In the game

- **Getting there:** the Sherbet Island door with the highest price, 16 [Golden Balloons](Golden_Balloon.md).
  Its Balloon Touch Challenge needs 22, the highest door number in the first three worlds.
- **Vehicles:** car (default), hovercraft or plane.
- **Laps:** three.
- **What is on the track:**
  - 10 [weapon balloons](Weapon_balloons.md): 5 red, 2 blue, 2 green, 1 rainbow. That is the fewest of the twelve
    tracks in the first three worlds.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 4 ground [zippers](Zipper.md) and 4 air rings for the plane.
  - 19 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - 5 burning torch flames, 7 shakeable trees and 2 schools of jumping fish.
- **Balloon Touch Challenge:** after the first win against [Bubbler](Bubbler.md); 50 balloons and only 7 bananas
  (the fewest). Bronze 40, silver 45, gold 50.
- **Trophy race:** the final race of the Sherbet Island [Trophy Race](Trophy_Race.md).

### Tips and trivia

- It has the smallest object list (270 entries) and the fewest checkpoints (34) of the twelve early tracks, and its
  world is split into only 10 sections.
- Short laps: T.T.'s plane ghost does it in 1:14.80.
- **New music:** a second new beach tune, the companion of [Pirate Lagoon](Pirate_Lagoon.md)'s.
- European names: *Caves aux Trésors* (French), *Schatzgrotten* (German), *Grotte del Tesoro* (Italian),
  *Cuevas del Tesoro* (Spanish). The leftover Japanese text uses its N64 Japanese name, *Treasure Dome*.

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_treasure_caves.lev`): defined, file missing; like the reverse
  Pirate Lagoon entry it has no main music and borrows [Crescent Island](Crescent_Island.md)'s finish and replay
  tunes. See [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x20` (`forward_treasure_caves.lev`), BTC `0x34`, Silver Coin `0x48`, Token Tussle `0x5C`, cut
  reverse BTC `0x70` (placement asset `0x0249` absent; `+0x08` = -1, `+0x1C`/`+0x1E` = 40/41). Track index 11,
  track-table row 11.
- **Vehicles:** `0x0208CF7C` entry 11 = default 0 (car), mask 7.
- **Door:** `0xD7` in `sherbet_island`: `+0x1C` 16, `+0x20` 22.
- **Music:** def `+0x08` = `TUNE_BEACH_03` (102), `+0x0C` = `TUNE_BEACH03_FINISH` (104), `+0x0E` =
  `TUNE_BEACH03_REPLAY` (103); bank 62 `BANK_BEACH_03`. Announcer `SE_TreasureCaves` (76); name text `0x779`.
- **World `0x0226`:** 10 segments, 2,162 triangles, 1,354 vertices, 28 textures (115,934 bytes). Sky `0x0468`.
  Fog settings at `0x020984D0` (def `+0x20`).
- **Placements `0x01FC`** (270 records): 34 checkpoints, 77 ground nodes (lanes 0-2), 54 air nodes (lanes
  100-101), 9 camera spots, path 200. Group 103: `0x93` x5, `0x9A` x2, `0x9B` x1, `0xB6` x2. Group 7:
  `0x94`-`0x99`. Group 5: 19 `0x92`. Group 6: 8 `0x68`. Zippers 4 `0x88` + 4 `0x8A` (group 202). 5 type `0x5B`
  flames (a `BillboardProp` outside hubs), 7 `ShakeTree`, 2 ceiling boxes, 2 `FishSchool`, a wave simulation. 11
  `TussleToken`s (mode 1).
- **T.T. ghosts:** car `0x13DD`, hovercraft `0x13DE`, plane `0x13DF`.
- **Balloon Touch `0x02C1`:** 50 `TouchBalloon`, 7 `TouchBanana`, 5 flames; thresholds 40/45.
- **EUR:** identical world and placements.

## See also

- [Sherbet Island](Sherbet_Island.md) - [Pirate Lagoon](Pirate_Lagoon.md) - [Bubbler](Bubbler.md) -
  [Trophy Race](Trophy_Race.md)
