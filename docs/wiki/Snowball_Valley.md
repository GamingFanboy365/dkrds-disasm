# Snowball Valley

Snowball Valley is a short snowy valley course in [Snowflake Mountain](Snowflake_Mountain.md), raced in the
[Car](Car.md) in [Adventure Mode](Adventure_Mode.md). Giant snowballs with faces roll down the course, and the
world's [Wish Key](Wish_Key.md) is hidden here. Its door needs six balloons. The DS version gives it new music.

| | |
|---|---|
| Type | Track |
| World | [Snowflake Mountain](Snowflake_Mountain.md) (track 3 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft |
| Adventure vehicle | Car |
| Balloons to enter | 6 (race), 14 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | New snow theme (new for DS) |
| T.T.'s times | Car 1:10.83, Hovercraft 1:25.80 |
| Balloon Touch ranks | Bronze 35, Silver 40, Gold 50 balloons |
| Asset IDs | world `0x021D`, objects `0x01ED`, Balloon Touch objects `0x02B2` |

## In the game

- **Getting there:** a Snowflake Mountain track door that needs 6 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car (default) or hovercraft. No plane.
- **Laps:** three.
- **What is on the track:**
  - 17 [weapon balloons](Weapon_balloons.md): 4 red, 8 blue, 3 green, 2 yellow.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 2 ground [zippers](Zipper.md).
  - 13 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - **Snowflake Mountain's [Wish Key](Wish_Key.md)** (Adventure only). Picking it up lets you open T.T.'s door in
    the hub.
  - **Two rolling snowballs** that grow as they roll down their paths, set off when racers pass a trigger point.
    They are missing in [Time Trial](Time_Trial.md), along with the balloons.
  - 23 shakeable trees.
- **Balloon Touch Challenge:** after the first win against [Bluey](Bluey.md); 50 balloons, 9 bananas, and the
  snowballs roll here too. Bronze 35, silver 40, gold 50.
- **Trophy race:** race 3 of the Snowflake Mountain [Trophy Race](Trophy_Race.md).

### Tips and trivia

- T.T.'s car ghost needs only 1:10.83 here, his fastest car time in the three early worlds.
- The level file is the biggest of the twelve tracks in Dino Domain, Snowflake Mountain and Sherbet Island, with
  38 textures.
- **New music:** the DS version gives this track a new theme instead of the N64 one.
- European names: *Vallée des Neiges* (French), *Schneeballtal* (German), *Vallata Innevata* (Italian),
  *Valle Bola de Nieve* (Spanish). The leftover Japanese text uses its N64 Japanese name, *Snowman Land*.

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_snowball_valley.lev`): defined, file missing. Its scene entry
  even lists Everfrost Peak's music and no sky, as if it was copied from Everfrost Peak and never finished. See
  [Unused content](Unused_content.md).
- **Ghost copy:** the plane slot of T.T.'s ghosts holds a copy of his car ghost; the plane is not allowed.
- **Plane path:** like other car/hovercraft tracks it still has a single plane AI lane, one node per checkpoint.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x1B` (`forward_snowball_valley.lev`), BTC `0x2F`, Silver Coin `0x43`, Token Tussle `0x57`,
  cut reverse BTC `0x6B` (placement asset `0x023A` absent; def `+0x08` = 30 `TUNE_EVERFROST_LITE`, `+0x0E` sky =
  `0xFFFF`, `+0x1C`/`+0x1E` = 31/32, the Everfrost FINISH/REPLAY). Track index 6, track-table row 5.
- **Vehicles:** `0x0208CF7C` entry 6 = default 0 (car), mask 3.
- **Door:** `0xD7` in `snowflake_mountain`: `+0x1C` 6, `+0x20` 14.
- **Music:** `TUNE_ICE_04` / `TUNE_ICE_FINISH` / `TUNE_ICE_REPLAY` (120/121/122, bank 64 `BANK_ICE_04`).
  Announcer `SE_SnowballValley` (82); name text `0x773`.
- **World `0x021D`:** 12 segments, 3,139 triangles, 1,922 vertices, 38 textures (172,030 bytes). Sky `0x0470`.
- **Placements `0x01ED`** (303 records): 45 checkpoints, 91 ground nodes (lanes 0-2), 45 air nodes (lane 100), 9
  camera spots, paths 100, 101 (snowballs) and 200. Group 103: `0x93` x4, `0x9A` x8, `0x9C` x2, `0xB6` x3, 2
  `RollingSnowball` `0xA7` (paths 100/101) and their `ActivationZone`. Group 7: `0x94`-`0x99`. Group 5: 13 `0x92`
  and key `0xA3` (`BattleKey`, progress flags24 bit 4 = Snowflake Mountain, the bit `HubDoor_GetDestinationScene`
  checks for this hub's wish door). Group 6: 8 `0x68`. 2 `0x88`. 23 `ShakeTree`. 10 `TussleToken`s (mode 1).
- **T.T. ghosts:** car `0x13CE`, hovercraft `0x13CF`, plane slot `0x13D0` (copy of `0x13CE`).
- **Balloon Touch `0x02B2`:** 50 `TouchBalloon`, 9 `TouchBanana`, 2 `RollingSnowball`, an `ActivationZone`
  (mode 1); thresholds 35/40.
- **EUR difference:** world segment 10 (east end of the course, x 3770-5644, z 0-890) was re-modelled: same 45
  faces and 34 vertices, but 8 vertex positions, 14 faces and 12 UVs changed (the European ground there is shaped
  and textured differently). Placements identical.

## See also

- [Snowflake Mountain](Snowflake_Mountain.md) - [Wish Key](Wish_Key.md) - [Frosty Village](Frosty_Village.md) -
  [Music](Music.md)
