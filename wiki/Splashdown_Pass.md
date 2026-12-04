# Splashdown Pass

Splashdown Pass is one of the four [DK Island](DK_Island.md) tracks made for the DS, bought from [Taj](Taj.md) for
80 [Rare Coins](Rare_Coin.md). It is not part of [Adventure Mode](Adventure_Mode.md); once bought, you can race it
in single player and [Multiplayer](Multiplayer.md) in any vehicle. Its default vehicle is the [Plane](Plane.md).

| | |
|---|---|
| Type | Track |
| World | [DK Island](DK_Island.md) (track 3 of 4 in the DK Island cup) |
| First appearance | New in DS |
| How to unlock | Buy it in [Taj's Wishes Menu](Taj_Wishes_Menu.md) for 80 coins |
| Vehicles | Car, Hovercraft, Plane |
| Default vehicle | Plane |
| Laps | 3 |
| Music | DK Jungle 3 theme (new in DS) |
| T.T.'s times | Car 2:11.10, Hovercraft 2:43.23, Plane 2:11.83 |
| Asset IDs | world `0x0E35`, objects `0x0E10` |

## In the game

- **Unlocking:** buy it from Taj's Unlockables list for 80 coins. It is on sale from the start.
- **Where you can race it:** single-player races and [Time Trial](Time_Trial.md) from the track select,
  [Multiplayer](Multiplayer.md) races and Token Tussle, the DK Island [Trophy Race](Trophy_Race.md) cup (once all
  four DK Island tracks are bought), and the [Silver Coin Challenge](Silver_Coin_Challenge.md) (once you also have
  gold on all 20 [Balloon Touch Challenges](Balloon_Touch_Challenge.md)).
- **Vehicles:** all three; the plane when the game picks for you.
- **Laps:** three.
- **What is on the track:**
  - 20 [weapon balloons](Weapon_balloons.md): 10 red, 3 blue and 7 green. No yellow or rainbow ones at all.
  - 5 [Power-Up Tokens](Power-Up_Token.md).
  - 8 ground [zippers](Zipper.md), and not a single air ring, even though the plane is the default here.
  - 8 [Silver Coins](Silver_Coin.md) for the Silver Coin Challenge and 17 tokens for Token Tussle. No
    [Rare Coins](Rare_Coin.md), since the track is not in Adventure.
- **Records:** the default best times are 2:30 in the car, 3:00 in the hovercraft and 2:10 in the plane.

### Tips and trivia

- **Try the car.** T.T.'s car ghost (2:11.10) is actually a little faster than his plane ghost (2:11.83). This is
  the only track in Dragon Forest, Future Fun Land or DK Island where his plane is not the quickest of his runs
  when the plane is allowed.
- European names: *Canyon des Cascades* (French), *Klatschnasspass* (German), *Gola delle Rapide* (Italian),
  *Paso de Brumas* (Spanish). The leftover Japanese text only has a filler string for it.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0xC2`, Token Tussle `0xC6` (ov00), Silver Coin `0xCA`; all load `forward_splashdown_pass.lev`.
  Track index 22 (track table row 35).
- **Vehicles:** table `0x0208CF7C` entry 22: default 2 (plane), mask 7 (all).
- **Unlock:** shop table `0x0209A270` item 2: name text `0x1261`, description `0x126C`, price 80, misc flag
  `0x8000`.
- **Music:** `TUNE_DK_JUNGLE3` set (80/81/82), bank 46. Name texts `0x0E05` and `0x1261`; voice clip
  `SE_Splash_Down_Pass` (233).
- **World `0x0E35`:** 169,674 bytes unpacked. Sky `0x0465`.
- **Placements `0x0E10`** (337 records): group 103 `0x93` x10, `0x9A` x3, `0xB6` x7 (no `0x9C` or `0x9B`); group 7
  five tokens; no coins; group 6 8 `0x68`; 8 `0x88` zippers, no `0x8A`; 17 Token Tussle tokens.
- **T.T. ghosts:** car `0x13FE`, hovercraft `0x13FF`, plane `0x1400`.
- **Default records** (`0x0208CDE4`): car 2:30.00, hovercraft 3:00.00, plane 2:10.00.
- **Trophy cup:** cup 5, race 3.

## See also

- [DK Island](DK_Island.md) - [Meandering Mount](Meandering_Mount.md) - [Strangled Shrine](Strangled_Shrine.md) -
  [Plane](Plane.md)
