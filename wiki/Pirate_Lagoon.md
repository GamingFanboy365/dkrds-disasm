# Pirate Lagoon

Pirate Lagoon is the third track of [Sherbet Island](Sherbet_Island.md), a watery course around a pirates' lagoon.
Like [Whale Bay](Whale_Bay.md) it is hovercraft-only. Its door needs thirteen balloons, and the DS version gives it
a new music track.

| | |
|---|---|
| Type | Track |
| World | [Sherbet Island](Sherbet_Island.md) (track 3 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Hovercraft only |
| Adventure vehicle | Hovercraft |
| Balloons to enter | 13 (race), 20 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | New beach theme (new for DS) |
| T.T.'s time | Hovercraft 1:28.03 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x0224`, objects `0x01F6`, Balloon Touch objects `0x02BB` |

## In the game

- **Getting there:** a Sherbet Island track door that needs 13 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** hovercraft only.
- **Laps:** three.
- **What is on the track:**
  - 14 [weapon balloons](Weapon_balloons.md): 4 red, 5 blue, 3 green, 1 yellow, 1 rainbow.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 4 water [zippers](Zipper.md).
  - 22 [Rare Coins](Rare_Coin.md) in Adventure, the most in Sherbet Island, and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - 13 bobbing smiley balls, 8 shakeable palm trees and 4 schools of jumping fish.
- **Balloon Touch Challenge:** after the first win against [Bubbler](Bubbler.md); 50 balloons and 10 bananas.
  Bronze 40, silver 45, gold 50.
- **Trophy race:** race 3 of the Sherbet Island [Trophy Race](Trophy_Race.md).

### Tips and trivia

- **New music:** Pirate Lagoon (like [Treasure Caves](Treasure_Caves.md)) has a new beach-themed tune written for
  the DS version.
- T.T.'s hovercraft time here, 1:28.03, is quicker than on Whale Bay.
- The sky is shared with [Fossil Canyon](Fossil_Canyon.md).
- European names: *Lagon des Pirates* (French), *Piratenlagune* (German), *Laguna dei Pirati* (Italian),
  *Lago Pirata* (Spanish). The leftover Japanese text uses its N64 Japanese name, *Pirate Island*.

## Unused and cut content

- **A spare copy of the music:** the sound archive has a second entry for this track's main tune
  (`TUNE_BEACH_02a`) that plays the very same data at a slightly lower volume. Nothing ever uses it.
- **Ghost copies:** T.T.'s car and plane slots are copies of his hovercraft ghost.
- **Plane path:** a single plane AI lane remains (one node per checkpoint, 46 each).
- **Reverse Balloon Touch Challenge** (`reverse_btc_pirate_lagoon.lev`): defined, file missing; its entry has no
  main music at all and borrows [Crescent Island](Crescent_Island.md)'s finish and replay tunes. See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x1E` (`forward_pirate_lagoon.lev`), BTC `0x32`, Silver Coin `0x46`, Token Tussle `0x5A`, cut
  reverse BTC `0x6E` (placement asset `0x0243` absent; `+0x08` = -1, `+0x1C`/`+0x1E` = 40/41). Track index 10,
  track-table row 10.
- **Vehicles:** `0x0208CF7C` entry 10 = default 1 (hovercraft), mask 2.
- **Door:** `0xD7` in `sherbet_island`: `+0x1C` 13, `+0x20` 20.
- **Music:** def `+0x08` = `TUNE_BEACH_02` (99), `+0x0C` = `TUNE_BEACH02_FINISH` (98), `+0x0E` =
  `TUNE_BEACH02_REPLAY` (97); bank 59 `BANK_BEACH_02`. `TUNE_BEACH_02a` (96) points at the same sequence file
  (FAT file 92) with volume 90 instead of 100 and is named by no scene ([docs/sound.md](../docs/sound.md)). Announcer
  `SE_PirateLagoon` (85); name text `0x778`.
- **World `0x0224`:** 13 segments, 2,096 triangles, 1,452 vertices, 25 textures (113,536 bytes). Sky `0x045B`.
  No fog pointer.
- **Placements `0x01F6`** (308 records): 46 checkpoints, 98 ground nodes (lanes 0-2), 46 air nodes (lane 100),
  10 camera spots, path 200. Group 103: `0x93` x4, `0x9A` x5, `0x9B` x1, `0x9C` x1, `0xB6` x3. Group 7:
  `0x94`-`0x99`. Group 5: 22 `0x92`. Group 6: 8 `0x68`. 4 `0x89` water zippers. 13 `FloatingSmileyBall`, 8
  `ShakeTree`, 4 `FishSchool`, a wave simulation. 10 `TussleToken`s (mode 1).
- **T.T. ghosts:** hovercraft `0x13D8`; car `0x13D7` and plane `0x13D9` are copies.
- **Balloon Touch `0x02BB`:** 50 `TouchBalloon`, 10 `TouchBanana`; thresholds 40/45.
- **EUR:** identical world and placements.

## See also

- [Sherbet Island](Sherbet_Island.md) - [Crescent Island](Crescent_Island.md) -
  [Treasure Caves](Treasure_Caves.md) - [Music](Music.md)
