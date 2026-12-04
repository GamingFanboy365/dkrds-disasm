# Walrus Cove

Walrus Cove is a long snow course in [Snowflake Mountain](Snowflake_Mountain.md), raced in the
[Car](Car.md) in [Adventure Mode](Adventure_Mode.md). Its door needs three balloons. It has the longest lap of any
track in its world, plenty of shakeable snowy trees, and a small mystery: two lonely blue triangles floating past
the edge of the map.

| | |
|---|---|
| Type | Track |
| World | [Snowflake Mountain](Snowflake_Mountain.md) (track 2 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft |
| Adventure vehicle | Car |
| Balloons to enter | 3 (race), 11 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Walrus Cove theme |
| T.T.'s times | Car 2:21.70, Hovercraft 2:43.50 |
| Balloon Touch ranks | Bronze 35, Silver 40, Gold 50 balloons |
| Asset IDs | world `0x0320`, objects `0x01EA`, Balloon Touch objects `0x02A9` |

## In the game

- **Getting there:** a Snowflake Mountain track door that needs 3 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car (default) or hovercraft. No plane.
- **Laps:** three.
- **What is on the track:**
  - 15 [weapon balloons](Weapon_balloons.md): 4 red, 5 blue, 1 green, 4 yellow, 1 rainbow.
  - 5 [Power-Up Tokens](Power-Up_Token.md).
  - 4 ground [zippers](Zipper.md).
  - 17 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - 23 snow-covered trees to shake, the most of any track in the first three worlds (tied with Snowball Valley).
- **Balloon Touch Challenge:** after the first win against [Bluey](Bluey.md); 50 balloons, 14 bananas, 15 trees.
  Bronze 35, silver 40, gold 50.
- **Trophy race:** race 2 of the Snowflake Mountain [Trophy Race](Trophy_Race.md).

### Tips and trivia

- T.T.'s car ghost takes 2:21.70, the slowest car time of all twelve tracks in Dino Domain, Snowflake Mountain and
  Sherbet Island.
- The race camera has 17 placed viewpoints here, more than on any other track in these three worlds.
- **The blue triangles.** Out past the eastern edge of the course, two single blue triangles lie flat, low down,
  with nothing around them. Each one is its own little section of the level, and the game does draw them when they
  are in view, but no part of the track goes near them.
- The European version raised some invisible walls on one stretch of the course (see below), probably to stop
  racers from getting over them.
- European names: *Baie du Morse* (French), *Walrosshaff* (German), *Baia del Tricheco* (Italian),
  *Cueva de la Morsa* (Spanish). The leftover Japanese text uses the N64 Japanese name, *Snow Coaster*.

## Differences from the N64 version

- Icy areas became water on DS.

## Unused and cut content

- **Two stray triangles** (see trivia): world sections 16 and 21, one triangle each, at x 5440-5760 (vertex
  units) and heights of 128, while the rest of the course in that strip ends at about x 4430. They are drawn
  (normal opaque face range) and visible from 13-14 other sections.
- **Ghost copy:** the plane slot of T.T.'s ghosts is a copy of the car ghost; the plane is not allowed.
- **Plane path that is never needed:** the track has a single plane AI lane with exactly one node per checkpoint
  (57 each), though planes can never race here.
- **Reverse Balloon Touch Challenge** (`reverse_btc_walrus_cove.lev`): defined, file missing. See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x1A` (`forward_walrus_cove.lev`), BTC `0x2E`, Silver Coin `0x42`, Token Tussle `0x56`, cut
  reverse BTC `0x6A` (placement asset `0x0237` absent). Track index 5, track-table row 7.
- **Vehicles:** `0x0208CF7C` entry 5 = default 0 (car), mask 3 (car + hovercraft).
- **Door:** `0xD7` in `snowflake_mountain`: `+0x1C` 3, `+0x20` 11.
- **Music:** `TUNE_WALRUS_COVE_LITE` / `_FINISH` / `_REPLAY` (33/34/35). Announcer `SE_WalrusCove` (74); name
  text `0x775`.
- **World `0x0320`:** 46 segments (two visibility words), 3,018 triangles, 1,828 vertices, 27 textures (153,056
  bytes). Sky `0x046B`.
- **Stray triangles:** segments 16 and 21, each one face, texture 5, vertex colour `0x7DE0` (blue), y = 128, x
  5440-5760, z 640-960 and 2240-2560; face-range flags `0x101` (drawn). The AI path spans x -5527..4650 in the
  same units. Visibility: segment 16 is seen from segments 16, 21, 24, 30, 34, 36, 38-43, 45; 21 from those plus
  14.
- **Placements `0x01EA`** (338 records): 57 checkpoints, 108 ground nodes (lanes 0-2), 57 air nodes (lane 100
  only), 17 camera spots, path 200. Group 103: `0x93` x4, `0x9A` x5, `0x9B` x1, `0x9C` x4, `0xB6` x1. Group 7:
  `0x94`, `0x96`-`0x99`. Group 5: 17 `0x92`. Group 6: 8 `0x68`. 4 `0x88`. 23 `ShakeTree` `0xAC`.
- **T.T. ghosts:** car `0x13CB`, hovercraft `0x13CC`, plane slot `0x13CD` (copy of `0x13CB`).
- **Balloon Touch `0x02A9`:** 50 `TouchBalloon`, 14 `TouchBanana`, 15 `ShakeTree`; thresholds 35/40.
- **EUR differences:** placements identical, but world `0x0320` differs: 19 vertices of untextured, not-drawn
  faces (face-range flags `0xC`, i.e. invisible collision walls) in segments 3, 6, 8 and 9, around x 0..4750,
  z -3600..-4600, are raised from y 446-655 to 712-735; face normals and occupancy masks were updated to match.

## See also

- [Snowflake Mountain](Snowflake_Mountain.md) - [Everfrost Peak](Everfrost_Peak.md) -
  [Snowball Valley](Snowball_Valley.md) - [Unused content](Unused_content.md)
