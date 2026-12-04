# Strangled Shrine

Strangled Shrine is the last of the four [DK Island](DK_Island.md) tracks made for the DS: a course around an old
jungle temple, with water sections, floating logs and smiling balls bobbing on the waves. You buy it from
[Taj](Taj.md) for 80 [Rare Coins](Rare_Coin.md). It is the only DK Island track that bans the car: you race it in
the [Hovercraft](Hovercraft.md) (the default) or the [Plane](Plane.md).

| | |
|---|---|
| Type | Track |
| World | [DK Island](DK_Island.md) (track 4 of 4 in the DK Island cup) |
| First appearance | New in DS |
| How to unlock | Buy it in [Taj's Wishes Menu](Taj_Wishes_Menu.md) for 80 coins |
| Vehicles | Hovercraft, Plane |
| Default vehicle | Hovercraft |
| Laps | 3 |
| Music | Its own jungle theme (new in DS) |
| T.T.'s times | Hovercraft 2:11.13, Plane 1:36.40 |
| Asset IDs | world `0x0E56`, objects `0x0E12` |

## In the game

- **Unlocking:** buy it from Taj's Unlockables list for 80 coins. It is on sale from the start.
- **Where you can race it:** single-player races and [Time Trial](Time_Trial.md) from the track select,
  [Multiplayer](Multiplayer.md) races and Token Tussle, the DK Island [Trophy Race](Trophy_Race.md) cup (once all
  four DK Island tracks are bought), and the [Silver Coin Challenge](Silver_Coin_Challenge.md) (once you also have
  gold on all 20 [Balloon Touch Challenges](Balloon_Touch_Challenge.md)).
- **Vehicles:** hovercraft or plane. No car.
- **Laps:** three.
- **What is on the track:**
  - 18 [weapon balloons](Weapon_balloons.md): 7 red, 5 blue, 4 green and 2 rainbow, no yellow.
  - Only 3 [Power-Up Tokens](Power-Up_Token.md), the fewest of any track in Dragon Forest, Future Fun Land or DK
    Island.
  - 15 [zippers](Zipper.md): 4 on the ground, 4 on the water and 7 air rings for the plane.
  - 8 [Silver Coins](Silver_Coin.md) for the Silver Coin Challenge and 16 tokens for Token Tussle. No
    [Rare Coins](Rare_Coin.md), since the track is not in Adventure.
  - Eight orange smiling balls floating on the water, three floating logs (missing in Time Trial), jungle trees,
    and seven burning torches.
- **Records:** the default best times are 2:30 in the hovercraft and 1:45 in the plane.

### Tips and trivia

- **Fly it.** T.T.'s plane ghost finishes in 1:36.40, almost 35 seconds ahead of his hovercraft. It is his
  fastest time on any DK Island track.
- **The torches are just pictures.** The flames around the shrine use the same object as the torches you blow out
  with the microphone in Taj's challenges, but outside the hubs the game turns them into plain flat sprites, so
  there is nothing to blow out here.
- Unlike the other three DK Island tracks, its music is not one of the "DK Jungle" tunes but a separate jungle
  theme, and it is numbered after every other course theme.
- European names: *Temple Perdu* (French), *Verlorener Tempel* (German), *Tempio dell'Oblio* (Italian), *Templo
  Perdido* (Spanish); the French, German and Spanish names all mean "lost temple". The leftover Japanese text only has a filler string.

## Unused and cut content

- **Car ghost slot:** the slot for a T.T. car ghost holds a copy of his hovercraft ghost. The car is not allowed,
  so it is never used.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0xC3`, Token Tussle `0xC7` (ov00), Silver Coin `0xCB`; all load
  `forward_strangled_shrine.lev`. Track index 23 (track table row 36).
- **Vehicles:** table `0x0208CF7C` entry 23: default 1 (hovercraft), mask 6 (hovercraft + plane).
- **Unlock:** shop table `0x0209A270` item 3: name text `0x1262`, description `0x126D`, price 80, misc flag
  `0x10000`. An older uppercase shop label `0x0B50` "STRANGLED SHRINE" also exists.
- **Music:** `TUNE_JUNG_04` / `TUNE_JUNG_FINISH` / `TUNE_JUNG_REPLAY` (123/124/125), bank 65. Name texts `0x0E06`
  and `0x1262`; voice clip `SE_Strangled_Shrine` (234).
- **World `0x0E56`:** 224,188 bytes unpacked. Sky `0x0465`; one wave simulation.
- **Placements `0x0E12`** (316 records): group 103 `0x93` x7, `0x9A` x5, `0xB6` x4, `0x9B` x2 (no `0x9C`) and 3
  `FloatingLog` `0xD8`; group 7 three tokens (`0x94`, `0x95` x2); no coins; group 6 8 `0x68`; zippers 4 `0x88` +
  4 `0x89` + 7 `0x8A`; 16 Token Tussle tokens; 8 `FloatingSmileyBall` `0x8B`; `ShakeTree` `0x8C`/`0x8D`.
- **Torches:** 7 records of type `0x5B` (`BlowOutTorch`). The object factory (`Object_CreateByType`, around
  `0x0205AEA8`) builds a real `BlowOutTorch` only when `Scene_IsHub`; anywhere else it builds the base
  `BillboardProp`, so here they are static flame sprites.
- **T.T. ghosts:** car slot `0x1401` (copy of the hovercraft ghost), hovercraft `0x1402`, plane `0x1403`.
- **Default records** (`0x0208CDE4`): car 9:58.00 (placeholder for a disallowed vehicle), hovercraft 2:30.00,
  plane 1:45.00.
- **Trophy cup:** cup 5, race 4.

## See also

- [DK Island](DK_Island.md) - [Splashdown Pass](Splashdown_Pass.md) - [Hovercraft](Hovercraft.md) -
  [Taj Challenges](Taj_Challenges.md)
