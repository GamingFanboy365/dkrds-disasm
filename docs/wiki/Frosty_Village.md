# Frosty Village

Frosty Village is the last and toughest-to-open track of [Snowflake Mountain](Snowflake_Mountain.md): a night-time
run through a snowy, festive village. Its door needs nine balloons. Every vehicle is allowed and Adventure uses the
[Car](Car.md). It is packed with zippers and coins, more than any other track in the first three worlds.

| | |
|---|---|
| Type | Track |
| World | [Snowflake Mountain](Snowflake_Mountain.md) (track 4 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Car |
| Balloons to enter | 9 (race), 16 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Frosty Village theme |
| T.T.'s times | Car 2:03.30, Hovercraft 2:33.10, Plane 1:56.52 |
| Balloon Touch ranks | Bronze 28, Silver 40, Gold 50 balloons |
| Asset IDs | world `0x021E`, objects `0x01F0`, Balloon Touch objects `0x02B5` |

## In the game

- **Getting there:** a Snowflake Mountain track door that needs 9 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car (default), hovercraft or plane.
- **Laps:** three.
- **What is on the track:**
  - 19 [weapon balloons](Weapon_balloons.md): 6 red, 2 blue, 5 green, 2 yellow, 4 rainbow.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 13 ground [zippers](Zipper.md) and 7 air rings for the plane: 20 boosters, the most of any track in the first
    three worlds.
  - 25 [Rare Coins](Rare_Coin.md) in Adventure (also the most) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - 21 shakeable trees.
- **Balloon Touch Challenge:** after the first win against [Bluey](Bluey.md); 50 balloons and 13 bananas. Unusually,
  **bronze needs only 28 balloons** here, while the other Snowflake Mountain challenges need 35. Silver is 40 and
  gold 50 as usual.
- **Trophy race:** the final race of the Snowflake Mountain [Trophy Race](Trophy_Race.md).

### Tips and trivia

- Frosty Village has the most triangles of any track in the three early worlds (about 3,300).
- The Balloon Touch version uses its own starry sky model, a flatter band than the night sky of the race. No other
  level loads it.
- The leftover Japanese text in the European ROM calls the track *Christmas Village*, its N64 Japanese name.
  European names: *Village Surgelé* (French), *Frostweiler* (German), *Villaggio Candido* (Italian),
  *Aldea Helada* (Spanish).

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_frosty_village.lev`): defined, file missing. See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x1C` (`forward_frosty_village.lev`), BTC `0x30`, Silver Coin `0x44`, Token Tussle `0x58`,
  cut reverse BTC `0x6C` (placement asset `0x023D` absent). Track index 7, track-table row 4 (first in Snowflake
  Mountain's table rows).
- **Vehicles:** `0x0208CF7C` entry 7 = default 0 (car), mask 7.
- **Door:** `0xD7` in `snowflake_mountain`: `+0x1C` 9, `+0x20` 16.
- **Music:** `TUNE_FROSTY_VILLAGE_LITE` / `_FINISH` / `_REPLAY` (36/37/38). Announcer `SE_FrostyVillage` (101);
  name text `0x772`.
- **World `0x021E`:** 22 segments, 3,307 triangles, 1,887 vertices, 33 textures (162,270 bytes). Race sky `0x046C`
  (also Darkmoon Caverns, Spaceport Alpha, Star City, the Future Fun Land hub, Darkwater Beach and
  `boss_wizpig2`); the BTC def's `+0x0E` names
  `0x0463` instead, a 35,748-byte sky band loaded only by `btc_frosty_village`.
- **Placements `0x01F0`** (442 records): 64 checkpoints, 130 ground nodes (lanes 0-2), 100 air nodes (lanes
  100-102), 15 camera spots, path 200. Group 103: `0x93` x6, `0x9A` x2, `0x9B` x4, `0x9C` x2, `0xB6` x5. Group 7:
  `0x94`-`0x99`. Group 5: 25 `0x92`. Group 6: 8 `0x68`. Zippers 13 `0x88` + 7 `0x8A` (group 202). 21 `ShakeTree`,
  6 ceiling boxes. 11 `TussleToken`s (mode 1).
- **T.T. ghosts:** car `0x13D1`, hovercraft `0x13D2`, plane `0x13D3`.
- **Balloon Touch `0x02B5`:** 50 `TouchBalloon`, 13 `TouchBanana`; thresholds at def `+0x18` = 28 (`0x1C`) and
  `+0x1A` = 40. Every other BTC in this world has 35/40.
- **EUR:** identical world and placements.

## See also

- [Snowflake Mountain](Snowflake_Mountain.md) - [Snowball Valley](Snowball_Valley.md) -
  [Balloon Touch Challenge](Balloon_Touch_Challenge.md)
