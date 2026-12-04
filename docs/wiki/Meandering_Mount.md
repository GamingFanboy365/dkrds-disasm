# Meandering Mount

Meandering Mount is one of the four [DK Island](DK_Island.md) tracks made for the DS: a winding mountain course lined
with trees that you buy from [Taj](Taj.md) for 80 [Rare Coins](Rare_Coin.md). It is not part of
[Adventure Mode](Adventure_Mode.md); once bought, you can race it in single player and
[Multiplayer](Multiplayer.md) in any vehicle, with the [Car](Car.md) as its default.

| | |
|---|---|
| Type | Track |
| World | [DK Island](DK_Island.md) (track 2 of 4 in the DK Island cup) |
| First appearance | New in DS |
| How to unlock | Buy it in [Taj's Wishes Menu](Taj_Wishes_Menu.md) for 80 coins |
| Vehicles | Car, Hovercraft, Plane |
| Default vehicle | Car |
| Laps | 3 |
| Music | DK Jungle 2 theme (new in DS) |
| T.T.'s times | Car 2:07.87, Hovercraft 2:25.70, Plane 1:57.47 |
| Asset IDs | world `0x0E1E`, objects `0x0E0E` |

## In the game

- **Unlocking:** buy it from Taj's Unlockables list for 80 coins. It is on sale from the start.
- **Where you can race it:** single-player races and [Time Trial](Time_Trial.md) from the track select,
  [Multiplayer](Multiplayer.md) races and Token Tussle, the DK Island [Trophy Race](Trophy_Race.md) cup (once all
  four DK Island tracks are bought), and the [Silver Coin Challenge](Silver_Coin_Challenge.md) (once you also have
  gold on all 20 [Balloon Touch Challenges](Balloon_Touch_Challenge.md)).
- **Vehicles:** all three; the car when the game picks for you.
- **Laps:** three.
- **What is on the track:**
  - 18 [weapon balloons](Weapon_balloons.md): 9 red, 1 blue, 6 green and 2 rainbow, but no yellow ones.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 21 [zippers](Zipper.md): 13 on the ground and 8 air rings for the plane. That is more zippers than any
    other track in Dragon Forest, Future Fun Land or DK Island.
  - 8 [Silver Coins](Silver_Coin.md) for the Silver Coin Challenge and 17 tokens for Token Tussle. No
    [Rare Coins](Rare_Coin.md), since the track is not in Adventure.
  - 38 jungle trees line the route, more than on any other DK Island track.
- **Records:** the default best times are 3:00 in the car or hovercraft and 2:10 in the plane.

### Tips and trivia

- T.T.'s plane ghost breaks the two-minute mark (1:57.47), ten seconds ahead of his car.
- Behind the scenes, the shop's name text and save flag for Meandering Mount come before Thunder Cove's, while the
  rest of the game counts Thunder Cove as the first DK Island track. Meandering Mount may once have been the first one.
- European names: *Mont Sinueux* (French), *Serpentinenspitze* (German), *Monte Sinuoso* (Italian and Spanish).
  The leftover Japanese text only has a filler string for it.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0xC1`, Token Tussle `0xC5` (ov00), Silver Coin `0xC9`; all load `forward_meandering_mount.lev`.
  Track index 21 (track table row 34).
- **Vehicles:** table `0x0208CF7C` entry 21: default 0 (car), mask 7 (all).
- **Unlock:** shop table `0x0209A270` item 1: name text `0x125F`, description `0x126A`, price 80, misc flag
  `0x2000`. Bit order and text order (`0x125F` < `0x1260`) put Meandering Mount ahead of Thunder Cove, unlike the
  scene, world and placement numbering. An older uppercase shop label `0x0B4D` "MEANDERING MOUNT" also exists.
- **Music:** `TUNE_DK_JUNGLE2` set (75/76/77), bank 44. Name texts `0x0E04` and `0x125F`; voice clip
  `SE_Meandering_Mount` (232).
- **World `0x0E1E`:** 192,104 bytes unpacked. Sky `0x0465`.
- **Placements `0x0E0E`** (400 records): group 103 `0x93` x9, `0x9A` x1, `0xB6` x6, `0x9B` x2 (no `0x9C`); group 7
  six tokens; no coins; group 6 8 `0x68`; zippers 13 `0x88` + 8 `0x8A`; 17 Token Tussle tokens; 38 `ShakeTree`
  `0xB1`.
- **T.T. ghosts:** car `0x13FB`, plane `0x13FC`, hovercraft `0x13FD`. Note the asset order: plane before
  hovercraft, unlike every other Dragon Forest, Future Fun Land and DK Island track.
- **Default records** (`0x0208CDE4`): car 3:00.00, hovercraft 3:00.00, plane 2:10.00.
- **Trophy cup:** cup 5, race 2.

## See also

- [DK Island](DK_Island.md) - [Thunder Cove](Thunder_Cove.md) - [Splashdown Pass](Splashdown_Pass.md)
