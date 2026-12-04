# Silver Coin

Silver coins are the collectibles of the [Silver Coin Challenge](Silver_Coin_Challenge.md). Every track, including the
four on [DK Island](DK_Island.md), has exactly eight of them spread along the course.
They only appear in that mode. Grab all eight and win the race to clear the track.

| | |
|---|---|
| Type | Collectible |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Per track | 8 |
| Total | 192 (8 on each of the 24 tracks) |
| Appears in | [Silver Coin Challenge](Silver_Coin_Challenge.md) only |
| Asset IDs | object `0x68`; model `0x3B0` |

## In the game
- Silver coins are plain silver discs that float above the track. Drive through one to collect it.
- A stack of coins on the screen shows how many you have. When you get the eighth, the crowd cheers.
- Collecting all eight is not enough: you also have to finish 1st. The coins only count for the race you are in.
- Silver coins do **not** add to your [Rare Coin](Rare_Coin.md) money. They are only for the challenge.
- They show up on the minimap, so check it if you are missing one.

### Tips
- Pick up the hard coins on the first two laps, so the last lap can be a clean race for the win.

## Differences from the N64 version
- On N64 the silver coins were part of Adventure: each track's second visit was a silver coin challenge. On DS they
  belong to the separate, bought [Silver Coin Challenge](Silver_Coin_Challenge.md) mode.
- The four [DK Island](DK_Island.md) tracks have silver coins too.

## Technical details
For ROM hackers and the curious:

- **Object:** type `0x68`, `Banana` class, model `0x3B0`; minimap icons `0x1458` / `0x79E`. Exactly 8 per track in
  placement group 6, spawned only when the coin challenge flag `0x020D0C05` is set.
- **Counting:** each one adds 1 to racer `+0x238`. `HudCoinStack` draws up to 8, and `Racer_UpdateCrowdSound` plays
  `SE_crowd` at 8.
- **Mode:** scenes `0x3D`-`0x50` and `0xC8`-`0xCB`; mode description `0x126E` ("collect eight silver coins from each
  racetrack and win the race").

## See also
- [Silver Coin Challenge](Silver_Coin_Challenge.md)
- [Rare Coin](Rare_Coin.md)
