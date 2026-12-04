# Whale Bay

Whale Bay is the first track of [Sherbet Island](Sherbet_Island.md): an open stretch of sea where a whale swims
in the background and another one surfaces right under passing racers. It is a water-only course, so the
[Hovercraft](Hovercraft.md) is the only vehicle allowed in every mode. Its door needs ten balloons.

| | |
|---|---|
| Type | Track |
| World | [Sherbet Island](Sherbet_Island.md) (track 1 of 4) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Hovercraft only |
| Adventure vehicle | Hovercraft |
| Balloons to enter | 10 (race), 17 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Whale Bay theme |
| T.T.'s time | Hovercraft 1:33.57 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x021F`, objects `0x01F3`, Balloon Touch objects `0x02B8` |

## In the game

- **Getting there:** the cheapest Sherbet Island door, at 10 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** hovercraft only.
- **Laps:** three.
- **What is on the track:**
  - 13 [weapon balloons](Weapon_balloons.md): 3 red, 5 blue, 2 green, 1 yellow, 2 rainbow.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 4 water [zippers](Zipper.md) (the arch kind made for the hovercraft).
  - 12 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - **Two whales:** one swims a loop in the background; the other waits under the water, surfaces beneath a racer,
    stays up for about three seconds and sinks again.
  - 15 bobbing smiley balls, 10 palm bushes, 4 schools of jumping fish, and whale calls
    that sound now and then.
- **Balloon Touch Challenge:** after the first win against [Bubbler](Bubbler.md); 50 balloons, 10 bananas, with
  both whales present. Bronze 40, silver 45, gold 50: the Sherbet Island challenges are the strictest of the first
  three worlds.
- **Trophy race:** race 1 of the Sherbet Island [Trophy Race](Trophy_Race.md).

### Tips and trivia

- Whale Bay and [Pirate Lagoon](Pirate_Lagoon.md) are the only tracks in the first three worlds where neither car
  nor plane is allowed.
- Bubbler's boss level uses the same sky as Whale Bay.
- European names: *Baie de la Baleine* (French), *Walbucht* (German), *Baia delle Balene* (Italian),
  *Bahía de las Ballenas* (Spanish). The leftover Japanese text uses its N64 Japanese name, *Whale Beach*.

## Unused and cut content

- **Ghost copies:** T.T.'s car and plane ghost slots both hold copies of his hovercraft ghost.
- **Plane path:** the track still has a single plane AI lane (one node for each of its 39 checkpoints).
- **Token Tussle tokens:** the track's 10 Token Tussle tokens are filed under the "Token Tussle only" object group,
  unlike every other track, but they are placed by the game's code anyway, so it makes no difference.
- **A doubled power-up token:** two of the six power-up tokens share the same object type. It is the only track of
  the first three worlds where that happens (it makes no difference in play).
- **Reverse Balloon Touch Challenge** (`reverse_btc_whale_bay.lev`): defined, file missing. See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x1D` (`forward_whale_bay.lev`), BTC `0x31`, Silver Coin `0x45`, Token Tussle `0x59`, cut
  reverse BTC `0x6D` (placement asset `0x0240` absent). Track index 8, track-table row 8.
- **Vehicles:** `0x0208CF7C` entry 8 = default 1 (hovercraft), mask 2.
- **Door:** `0xD7` in `sherbet_island` (`0x031C`): `+0x1C` 10, `+0x20` 17.
- **Music:** `TUNE_WHALE_BAY_LITE` / `_FINISH` / `_REPLAY` (60/61/62). Announcer `SE_WhaleBay` (73); name text
  `0x776`.
- **World `0x021F`:** 18 segments, 2,491 triangles, 1,680 vertices, 25 textures (130,682 bytes). Sky `0x046F`
  (also `boss_bubbler`). The race def has no fog pointer (`+0x20` = 0).
- **Placements `0x01F3`** (314 records): 39 checkpoints, 115 ground nodes (lanes 0-2), 39 air nodes (lane 100), 11
  camera spots, paths 100 (swimming whale) and 200. Group 103: `0x93` x3, `0x9A` x5, `0x9B` x2, `0x9C` x1,
  `0xB6` x2. Group 7: `0x95`, `0x96`, `0x97` x2, `0x98`, `0x99`. Group 5: 12 `0x92`. Group 6: 8 `0x68`. 4
  `0x89` water zippers. `SwimmingWhale` `0x9F`, `SurfacingWhale` `0xA0` (180 frames up), an `ActivationZone`,
  15 `FloatingSmileyBall` `0x8B`, 10 palm `BillboardProp` `0x8E`, 4 `FishSchool`, an `AmbientSoundEmitter` (`SE_whale`, radius 30.0, 1-in-150 chance per update), a wave
  simulation. 10 `TussleToken`s in group 101 with mode 1 (the group is moot).
- **T.T. ghosts:** hovercraft `0x13D5`; car `0x13D4` and plane `0x13D6` are copies of it.
- **Balloon Touch `0x02B8`:** 50 `TouchBalloon`, 10 `TouchBanana`, both whales; thresholds 40/45.
- **EUR:** identical world and placements.

## See also

- [Sherbet Island](Sherbet_Island.md) - [Crescent Island](Crescent_Island.md) - [Bubbler](Bubbler.md) -
  [Hovercraft](Hovercraft.md)
