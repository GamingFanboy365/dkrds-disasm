# Everfrost Peak

Everfrost Peak is a snowy mountain course in [Snowflake Mountain](Snowflake_Mountain.md) and usually the first
track you race there: its door needs only two balloons. The car is not allowed, so it is raced in the
[Plane](Plane.md) in [Adventure Mode](Adventure_Mode.md), or in the [Hovercraft](Hovercraft.md) elsewhere.

| | |
|---|---|
| Type | Track |
| World | [Snowflake Mountain](Snowflake_Mountain.md) (track 1 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Hovercraft, Plane |
| Adventure vehicle | Plane |
| Balloons to enter | 2 (race), 10 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Everfrost Peak theme |
| T.T.'s times | Hovercraft 2:13.47, Plane 1:51.43 |
| Balloon Touch ranks | Bronze 35, Silver 40, Gold 50 balloons |
| Asset IDs | world `0x0321`, objects `0x01E7`, Balloon Touch objects `0x02A6` |

## In the game

- **Getting there:** a Snowflake Mountain track door that needs 2 [Golden Balloons](Golden_Balloon.md), the
  lowest requirement in that world.
- **Vehicles:** plane (default, used in Adventure and the [Trophy Race](Trophy_Race.md)) or hovercraft.
- **Laps:** three.
- **What is on the track:**
  - 14 [weapon balloons](Weapon_balloons.md): 6 red, 7 blue, 1 rainbow.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 6 ground [zippers](Zipper.md) (usable by the hovercraft) and 3 air rings that only appear for the plane.
  - 14 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - 14 snowy trees and bushes you can shake for coins.
- **Balloon Touch Challenge:** after you beat [Bluey](Bluey.md) once; 50 balloons and 12 bananas. Bronze needs 35
  balloons here, ten more than in Dino Domain.
- **Trophy race:** race 1 of the Snowflake Mountain [Trophy Race](Trophy_Race.md).

### Tips and trivia

- Everfrost Peak and [Hot Top Volcano](Hot_Top_Volcano.md) are the only two tracks of the first three worlds where
  the plane is the default vehicle.
- In the N64 original you could also take the car here; the DS version turned the icy parts into water, and the
  car is no longer allowed.
- European names: *Pic Congelé* (French), *Ewige Eisspitze* (German), *Picco Glaciale* (Italian),
  *Glaciar Heladero* (Spanish). The leftover Japanese text calls it *Frozen Mountain*.

## Differences from the N64 version

- The car is not allowed (see above).

## Unused and cut content

- **Ghost copy:** the car slot of T.T.'s ghosts holds a copy of his plane ghost, which no mode can load.
- **Reverse Balloon Touch Challenge** (`reverse_btc_everfrost_peak.lev`): defined, file missing. Oddly, the cut
  reverse *Snowball Valley* challenge was set to play Everfrost Peak's music. See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x19` (`forward_everfrost_peak.lev`), BTC `0x2D`, Silver Coin `0x41`, Token Tussle `0x55`,
  cut reverse BTC `0x69` (placement asset `0x0233` absent). Track index 4, track-table row 6 (the table lists
  Snowflake Mountain as Frosty Village, Snowball Valley, Everfrost Peak, Walrus Cove).
- **Vehicles:** `0x0208CF7C` entry 4 = default 2 (plane), mask 6.
- **Door:** `0xD7` record in `snowflake_mountain` (`0x00F0`): `+0x1C` 2, `+0x20` 10.
- **Music:** `TUNE_EVERFROST_LITE` / `_FINISH` / `_REPLAY` (30/31/32); also named by the cut scene `0x6B`.
  Announcer `SE_EverfrostPeak` (106); name text `0x774`.
- **World `0x0321`:** 19 segments, 2,182 triangles, 1,405 vertices, 23 textures (112,232 bytes). Sky `0x046B`
  (also Walrus Cove, the Snowflake Mountain hub and Icicle Pyramid). Fog settings at `0x020985CC` (def `+0x20`).
- **Placements `0x01E7`** (358 records): 58 checkpoints, 96 ground nodes (lanes 0-2), 88 air nodes (lanes
  100-101), 13 camera spots, path 200. Group 103: `0x93` x6, `0x9A` x7, `0x9B` x1. Group 7: `0x94`-`0x99`.
  Group 5: 14 `0x92`. Group 6: 8 `0x68`. Zippers 6 `0x88` + 3 `0x8A` (group 202). 14 `ShakeTree`
  (`0x8F`, `0x90`, `0xAC`, `0xB5`).
- **T.T. ghosts:** car slot `0x13C8` (copy of plane `0x13CA`), hovercraft `0x13C9`.
- **Balloon Touch `0x02A6`:** 50 `TouchBalloon`, 12 `TouchBanana`; thresholds 35/40.
- **EUR:** identical world and placements.

## See also

- [Snowflake Mountain](Snowflake_Mountain.md) - [Walrus Cove](Walrus_Cove.md) - [Bluey](Bluey.md) - [Plane](Plane.md)
