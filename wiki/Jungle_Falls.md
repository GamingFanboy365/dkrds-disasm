# Jungle Falls

Jungle Falls is the third track of [Dino Domain](Dino_Domain.md), a compact jungle course with waterfalls and
pterodactyls circling above. It is one of the quicker laps in the world, takes three balloons to open, and allows
every vehicle. The DS version gives it a brand-new music track.

| | |
|---|---|
| Type | Track |
| World | [Dino Domain](Dino_Domain.md) (track 3 of 4) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Car |
| Balloons to enter | 3 (race), 8 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Jungle Falls theme (new for DS) |
| T.T.'s times | Car 1:20.67, Hovercraft 1:32.17, Plane 1:17.43 |
| Balloon Touch ranks | Bronze 25, Silver 35, Gold 50 balloons |
| Asset IDs | world `0x0217`, objects `0x01E1`, Balloon Touch objects `0x02A0` |

## In the game

- **Getting there:** a Dino Domain track door that needs 3 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car, hovercraft or plane; Adventure uses the car.
- **Laps:** three.
- **What is on the track:**
  - 16 [weapon balloons](Weapon_balloons.md) in a normal race, and the most varied mix in Dino Domain: 7 red,
    1 blue, 4 green, 2 yellow and 2 rainbow.
  - 5 [Power-Up Tokens](Power-Up_Token.md).
  - 4 ground [zippers](Zipper.md) and 3 plane-only air rings.
  - 14 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - **Two pterodactyls** on flight paths (not present in [Time Trial](Time_Trial.md)), 12 shakeable trees and a
    school of jumping fish.
- **Token Tussle:** 4 extra red balloons are added.
- **Balloon Touch Challenge:** available after the first win against [Tricky](Tricky.md); 50 balloons, 8 bananas,
  and the pterodactyls again. Bronze 25, silver 35, gold 50.
- **Trophy race:** race 3 of the Dino Domain [Trophy Race](Trophy_Race.md).

### Tips and trivia

- **New music:** Jungle Falls has its own new DS theme. The original N64 Jungle Falls tune was not thrown away: it
  is the music of the ending credits.
- The AI uses only two driving lanes on this course (most tracks have three), which fits its narrow paths.
- European names: *Jungle aux Cascades* (French), *Dschungelfälle* (German), *Cascate Selvagge* (Italian),
  *Cataratas de la Jungla* (Spanish).

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_jungle_falls.lev`): defined but missing from the cartridge.
  See [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x17` (`forward_jungle_falls.lev`), BTC `0x2B` (`btc_jungle_falls.lev`), Silver Coin `0x3F`,
  Token Tussle `0x53`, cut reverse BTC `0x67` (placement asset `0x022E` absent). Track index 2.
- **Vehicles:** `0x0208CF7C` entry 2 = default 0 (car), mask 7.
- **Door:** `0xD6` in `dino_domain`: `+0x1C` 3, `+0x20` 8.
- **Music:** `TUNE_JUNGLE_FALLS_LITE` / `_FINISH` / `_REPLAY` (24/25/26). The credits scene `0xB7` uses
  `TUNE_JUNGLE_ONE` (10) instead (see [Music](Music.md), [docs/sound.md](../docs/sound.md)). Announcer `SE_JungleFalls` (91); name
  text `0x770`.
- **World `0x0217`:** 12 segments, 2,484 triangles, 1,507 vertices, 30 textures (151,666 bytes). Sky `0x0470`
  (shared with Snowball Valley and Smokey's boss level).
- **Placements `0x01E1`** (322 records): 37 checkpoints, 63 ground nodes (lanes 0-1), 62 air nodes (lanes
  100-101), 9 camera spots; 21 spline paths (100, 101 for the pterodactyls, 200 for the intro camera, and 18
  with ID 0). Group 103: `0x93` x7, `0x9A` x1, `0xB6` x4, `0x9C` x2 (yellow), `0x9B` x2 (rainbow), 2
  `Pterodactyl`. Group 101: `0x93` x4. Group 7: `0x94`-`0x96`, `0x98`, `0x99`. Group 5: 14 `0x92`. Group 6: 8
  `0x68`. Zippers 4 `0x88` + 3 `0x8A` (group 202). 12 `ShakeTree`, `FishSchool`.
- **T.T. ghosts:** car `0x13C2`, hovercraft `0x13C3`, plane `0x13C4`.
- **Balloon Touch `0x02A0`:** 50 `TouchBalloon`, 8 `TouchBanana`, 2 `Pterodactyl`; thresholds 25/35.
- **EUR:** identical world and placements.

## See also

- [Dino Domain](Dino_Domain.md) - [Fossil Canyon](Fossil_Canyon.md) - [Hot Top Volcano](Hot_Top_Volcano.md) -
  [Music](Music.md)
