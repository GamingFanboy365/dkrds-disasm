# Crescent Island

Crescent Island is an island course in [Sherbet Island](Sherbet_Island.md), raced in the [Car](Car.md) in
[Adventure Mode](Adventure_Mode.md) (the hovercraft is the other option). Its door needs eleven balloons, and the
world's [Wish Key](Wish_Key.md) is hidden somewhere along the route.

| | |
|---|---|
| Type | Track |
| World | [Sherbet Island](Sherbet_Island.md) (track 2 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft |
| Adventure vehicle | Car |
| Balloons to enter | 11 (race), 18 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Crescent Island theme |
| T.T.'s times | Car 1:49.53, Hovercraft 2:09.23 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x0220`, objects `0x01F9`, Balloon Touch objects `0x02BE` |

## In the game

- **Getting there:** a Sherbet Island track door that needs 11 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car (default) or hovercraft. No plane.
- **Laps:** three.
- **What is on the track:**
  - 16 [weapon balloons](Weapon_balloons.md): 8 red, 3 green, 2 yellow, 3 rainbow, and no blue ones at all.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 4 ground [zippers](Zipper.md).
  - 17 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - **Sherbet Island's [Wish Key](Wish_Key.md)** (Adventure only). With it, T.T.'s door in the hub opens.
  - 12 palm trees to shake, 7 palm bushes and 2 schools of jumping fish.
- **Balloon Touch Challenge:** after the first win against [Bubbler](Bubbler.md); 50 balloons and 13 bananas.
  Bronze 40, silver 45, gold 50.
- **Trophy race:** race 2 of the Sherbet Island [Trophy Race](Trophy_Race.md).

### Tips and trivia

- With no blue balloons on the course, there is no boost weapon to pick up: the red missile balloons are the most
  common.
- Its world model is the second-biggest of the twelve tracks in the first three worlds, just behind
  [Snowball Valley](Snowball_Valley.md).
- The music's internal name is spelled "Cresent Isle".
- European names: *Île du Croissant* (French), *Sichelinsel* (German), *Isola della Luna* (Italian),
  *Isla Lunera* (Spanish). The leftover Japanese text uses its N64 Japanese name, *Crescent Moon Island*.

## Unused and cut content

- **Ghost copy:** T.T.'s plane slot is a copy of his car ghost.
- **Plane path:** a single plane AI lane remains (one node per checkpoint, 53 each).
- **Reverse Balloon Touch Challenge** (`reverse_btc_crescent_island.lev`): defined, file missing. The cut reverse
  Pirate Lagoon and Treasure Caves challenges were set to borrow this track's finish and replay music. See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x1F` (`forward_crescent_island.lev`), BTC `0x33`, Silver Coin `0x47`, Token Tussle `0x5B`,
  cut reverse BTC `0x6F` (placement asset `0x0246` absent). Track index 9 (note: scene `0x1F` is index 9 and
  Pirate Lagoon's scene `0x1E` is index 10, so the scene and track orders differ here), track-table row 9.
- **Vehicles:** `0x0208CF7C` entry 9 = default 0 (car), mask 3.
- **Door:** `0xD7` in `sherbet_island`: `+0x1C` 11, `+0x20` 18.
- **Music:** `TUNE_CRESENT_ISLE_LITE` / `_FINISH` / `_REPLAY` (39/40/41). The reverse defs `0x6E` and `0x70` name
  40/41 at `+0x1C`/`+0x1E` with `+0x08` = -1. Announcer `SE_CresentIsland` (111); name text `0x777`.
- **World `0x0220`:** 15 segments, 2,764 triangles, 1,855 vertices, 35 textures (171,108 bytes). Sky `0x0468`
  (also Treasure Caves, the Sherbet Island hub, Dragon Forest, Greenwood Village, Smokey Castle). No fog pointer.
- **Placements `0x01F9`** (333 records): 53 checkpoints, 113 ground nodes (lanes 0-2), 53 air nodes (lane 100),
  13 camera spots, path 200. Group 103: `0x93` x8, `0x9B` x3, `0x9C` x2, `0xB6` x3. Group 7: `0x94`-`0x99`.
  Group 5: 17 `0x92` and key `0xA4` (`BattleKey`; flags24 bit 8, Sherbet Island's wish-door bit). Group 6: 8
  `0x68`. 4 `0x88`. 12 `ShakeTree`, 7 palm `BillboardProp` `0x8E`, 2 `FishSchool`, a wave simulation.
- **T.T. ghosts:** car `0x13DA`, hovercraft `0x13DB`, plane slot `0x13DC` (copy of `0x13DA`).
- **Balloon Touch `0x02BE`:** 50 `TouchBalloon`, 13 `TouchBanana`; thresholds 40/45.
- **EUR:** identical world and placements.

## See also

- [Sherbet Island](Sherbet_Island.md) - [Whale Bay](Whale_Bay.md) - [Pirate Lagoon](Pirate_Lagoon.md) -
  [Wish Key](Wish_Key.md)
