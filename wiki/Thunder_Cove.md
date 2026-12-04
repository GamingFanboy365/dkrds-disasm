# Thunder Cove

Thunder Cove is one of the four [DK Island](DK_Island.md) tracks made for the DS: a jungle course by the water that you buy
from [Taj](Taj.md) for 80 [Rare Coins](Rare_Coin.md). It is not part of [Adventure Mode](Adventure_Mode.md); once
bought, you can race it in single player and [Multiplayer](Multiplayer.md) in any of the three vehicles, with the
[Car](Car.md) as its default.

| | |
|---|---|
| Type | Track |
| World | [DK Island](DK_Island.md) (track 1 of 4 in the DK Island cup) |
| First appearance | New in DS |
| How to unlock | Buy it in [Taj's Wishes Menu](Taj_Wishes_Menu.md) for 80 coins |
| Vehicles | Car, Hovercraft, Plane |
| Default vehicle | Car |
| Laps | 3 |
| Music | DK Jungle theme (new in DS) |
| T.T.'s times | Car 2:40.33, Hovercraft 3:03.58, Plane 2:24.37 |
| Asset IDs | world `0x0E0A`, objects `0x0E0C` |

## In the game

- **Unlocking:** buy it from Taj's Unlockables list for 80 coins. It is on sale from the start.
- **Where you can race it:** single-player races and [Time Trial](Time_Trial.md) from the track select,
  [Multiplayer](Multiplayer.md) races, [Token Tussle](Multiplayer.md) in multiplayer, the DK Island
  [Trophy Race](Trophy_Race.md) cup (once all four DK Island tracks are bought), and the
  [Silver Coin Challenge](Silver_Coin_Challenge.md) (once you also have gold on all 20
  [Balloon Touch Challenges](Balloon_Touch_Challenge.md)).
- **Vehicles:** all three. Where the game picks for you (Silver Coin Challenge, the trophy cup) you get the car.
- **Laps:** three.
- **What is on the track:**
  - 25 [weapon balloons](Weapon_balloons.md): 10 red, 4 blue, 5 green, 2 yellow and 4 rainbow. That is more
    rainbow balloons than any Dragon Forest, Future Fun Land or other DK Island track.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 19 [zippers](Zipper.md): 9 on the ground, 2 on the water and 8 air rings for the plane.
  - 8 [Silver Coins](Silver_Coin.md) for the Silver Coin Challenge, and 10 tokens for Token Tussle. There are no
    [Rare Coins](Rare_Coin.md) to collect, because the track is not in Adventure.
  - 16 jungle trees and a couple of flower clumps.
- **Records:** before you set your own, the default best times are 2:20 in the car or plane and 3:00 in the
  hovercraft.

### Tips and trivia

- T.T.'s hovercraft ghost takes over three minutes, the slowest of all his DK Island runs.
- T.T. does not ask you to beat his DK Island ghosts. Only the 20 original tracks count toward unlocking him.
- The game's track order puts Thunder Cove first, but the shop's name text and save flags put Meandering Mount first
  (see [Technical details](#technical-details)).
- European names: *Crique Orageuse* (French), *Donnerbucht* (German), *Baia del Tuono* (Italian), *Cueva del
  Trueno* (Spanish). The leftover Japanese text never got a real name for it, only a filler string.
- The European release uses a slightly different version of the track model.

## Unused and cut content

- **An unused camera spot:** one of the placed race-camera viewpoints can never be picked by the camera code.
  See [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0xC0`, Token Tussle `0xC4` (ov00), Silver Coin `0xC8`; all load `forward_thunder_cove.lev`.
  Track index 20 (track table `0x0209873C` row 33). No Balloon Touch or reverse entry (columns are 0).
- **Vehicles:** table `0x0208CF7C` entry 20: default 0 (car), mask 7 (all).
- **Unlock:** shop table `0x0209A270` item 0: name text `0x1260`, description `0x126B`, price 80, misc flag
  `0x4000` (Progress `+0x508`). `ShopItem_IsAvailable` always lists it.
- **Music:** `TUNE_DK_JUNGLE` set (72/73/74), bank 43. Name texts `0x0E03` (caps) and `0x1260`; voice clip
  `SE_Thunder_Cove` (231).
- **World `0x0E0A`:** 231,922 bytes unpacked (EUR: a different build, 232,762 bytes). Sky `0x0465`; fog on.
- **Placements `0x0E0C`** (334 records): group 103 `0x93` x10, `0x9A` x4, `0xB6` x5, `0x9C` x2, `0x9B` x4; group 7
  six tokens; no group 5 coins; group 6 8 `0x68`; zippers 9 `0x88` + 2 `0x89` + 8 `0x8A`; 10 Token Tussle
  tokens; 16 `ShakeTree` `0xB1`, 2 flower `BillboardProp` `0x2F`.
- **T.T. ghosts:** car `0x13F8`, hovercraft `0x13F9`, plane `0x13FA`. `Progress_HasBit2CForAllTracks` checks
  tracks 0-19 only.
- **Default records** (`0x0208CDE4`): car 2:20.00, hovercraft 3:00.00, plane 2:20.00.
- **Camera:** one spot in `0x0E0C` is ruled out by `TrackCamera_FindSpotForSegment` (see `../docs/unused.md`).
- **Trophy cup:** cup 5, race 1 (`0x020998D8`).
- **Item order:** shop items 0/1 are Thunder Cove (`0x4000`) / Meandering Mount (`0x2000`), and the name texts
  run `0x125F` Meandering, `0x1260` Thunder, so the flag bits and texts follow the order Meandering, Thunder,
  Splashdown, Strangled, while scenes, worlds and placements follow Thunder, Meandering, Splashdown, Strangled.

## See also

- [DK Island](DK_Island.md) - [Meandering Mount](Meandering_Mount.md) - [Taj's Wishes Menu](Taj_Wishes_Menu.md) -
  [Music](Music.md)
