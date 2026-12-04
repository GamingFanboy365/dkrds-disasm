# Ancient Lake

Ancient Lake is the first race track in [Dino Domain](Dino_Domain.md) and, for most players, the very first race of
[Adventure Mode](Adventure_Mode.md). It is a short, gentle lakeside circuit with a brontosaurus wandering near the
water, and its door needs just one balloon. Every vehicle is allowed here, which makes it a good place to try out the
[Car](Car.md), [Hovercraft](Hovercraft.md) and [Plane](Plane.md) side by side.

| | |
|---|---|
| Type | Track |
| World | [Dino Domain](Dino_Domain.md) (track 1 of 4) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Car |
| Balloons to enter | 1 (race), 6 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Ancient Lake theme |
| T.T.'s times | Car 1:14.30, Hovercraft 1:21.97, Plane 1:09.47 |
| Balloon Touch ranks | Bronze 25, Silver 35, Gold 50 balloons |
| Asset IDs | world `0x0216`, objects `0x0362`, Balloon Touch objects `0x01DB` |

## In the game

- **Getting there:** one of the four track doors in the Dino Domain hub. It opens with a single
  [Golden Balloon](Golden_Balloon.md), so the balloon Taj gives you for beating his first challenge is enough.
- **Vehicles:** any of the three. In Adventure the door always starts you in the car; in Tracks and
  [Time Trial](Time_Trial.md) you can switch.
- **Laps:** three, like every normal race in the game.
- **What is on the track:**
  - 8 [weapon balloons](Weapon_balloons.md) in a normal race: 4 red and 4 blue.
  - 5 [Power-Up Tokens](Power-Up_Token.md).
  - 2 ground [zippers](Zipper.md) for everyone, plus 4 air-ring zippers that only appear when you fly the plane.
  - 19 [Rare Coins](Rare_Coin.md) to pick up in Adventure (they go into your coin purse for
    [Taj's wishes](Taj_Wishes_Menu.md)).
  - 8 [Silver Coins](Silver_Coin.md), which only appear in the [Silver Coin Challenge](Silver_Coin_Challenge.md).
  - **Dino Domain's [Wish Key](Wish_Key.md)** is hidden here, and only appears in Adventure. Grab it to open
    T.T.'s door in the hub.
  - A walking **brontosaurus**, 14 trees you can shake with the stylus for coins, and a school of
    jumping fish.
- **Token Tussle:** when the track is used for Token Tussle, 9 extra balloons appear (4 red, 5 green), so there
  are 17 in total.
- **Balloon Touch Challenge:** after you beat [Tricky](Tricky.md) once, this door also offers the track's
  [Balloon Touch Challenge](Balloon_Touch_Challenge.md): ride Taj's magic carpet along the course and pop the 50
  golden balloons with the stylus. 25 earns bronze (and a [Golden Balloon](Golden_Balloon.md) the first time),
  35 silver, all 50 gold. There are also 16 bananas to drag into the sack; they are added to your coins if you
  reach at least bronze.
- **Trophy race:** Ancient Lake is race 1 of the Dino Domain [Trophy Race](Trophy_Race.md).

### Tips and trivia

- In [Time Trial](Time_Trial.md) the brontosaurus is not there: it belongs to the same object group as the
  weapon balloons, and that group is left out of Time Trial (and online races with items off).
- The plane-only air rings mean the plane is usually the fastest choice here. T.T.'s plane ghost (1:09.47) is
  the quickest of all his ghosts in the whole game.
- European names: *Lac Ancestral* (French), *Urzeitsee* (German), *Lago Preistorico* (Italian),
  *Lago Primitivo* (Spanish). The unused Japanese text in the European ROM calls it *Sunshine Lake*, its N64
  Japanese name.

## Unused and cut content

- **Reverse Balloon Touch Challenge.** The game has a complete scene for a reverse version of this track's
  Balloon Touch Challenge (`reverse_btc_ancient_lake.lev`), but its level file was removed. See
  [Unused content](Unused_content.md).
- **A broken copy of the Balloon Touch layout.** The unused Download Play mini-games level carries a copy of
  this track's Balloon Touch object list with one byte changed, which corrupts it.
- T.T.'s car ghost for this track has an odd asset number, sitting next to ten unused older-format recordings,
  and is also listed by the `ROBTESTLEVEL` test level.

## Technical details

For ROM hackers and the curious (USA addresses; see [File formats](File_formats.md) and [docs/scenes.md](../docs/scenes.md)):

- **Scenes:** race `0x15` (`forward_ancient_lake.lev`), Balloon Touch Challenge `0x29` (`btc_ancient_lake.lev`),
  Silver Coin Challenge `0x3D`, Token Tussle `0x51`, cut reverse BTC `0x65` (`reverse_btc_ancient_lake.lev`,
  file missing). Track index 0, row 0 of the track table `0x0209873C`.
- **Vehicles:** `Track_IsVehicleAllowed` (`0x02041224`) reads byte 1 of the 2-byte entry in `0x0208CF7C`: mask
  7 (car, hovercraft, plane). Byte 0, the default vehicle (`Track_GetDefaultVehicle`), is 0 = car; it is what
  `RaceDoorMenu_StartSelected` and `TrophyRace_Start` put in `0x027E0BD0`.
- **Door:** hub door object `0xD6` in `dino_domain` (`0x00ED`): `+0x1C` = 1 (race), `+0x20` = 6 (shown while the
  door leads to the Balloon Touch Challenge), see `HubDoor_Init`.
- **Laps:** `RaceScene_UpdateRace` finishes a racer when lap `+0x88` passes 3 and sums three lap times; the count
  is fixed for every track.
- **Music:** scene def `+0x08`/`+0x0C`/`+0x0E` = `TUNE_ANCIENT_LAKE_LITE` (18) / `_FINISH` (19) / `_REPLAY` (20);
  the BTC uses 18 plus 19/20 at `+0x1C`/`+0x1E`. Announcer: `SE_AncientLake` (113). Name text `0x76E`.
- **World `0x0216`:** 12 segments, 1,976 triangles, 1,199 vertices, 26 textures (98,712 bytes unpacked). Sky
  model `0x0465` (scene def `+0x12`). The world is also listed by `ALL_TRACKS_1/2`, `ROBTESTLEVEL`,
  `TREVTESTLEVEL` and the balloon-win/lose cutscenes.
- **Placements `0x0362`** (364 records): 45 checkpoints, 107 ground AI nodes (lanes 0-2), 83 air AI nodes
  (lanes 100-102), 10 race camera spots, 2 spline paths (ID 100, walked by the brontosaurus, whose record names it at `+0x1C`; ID 200, the pre-race
  fly-over camera built by `RaceIntro_Update`).
  Group 103 (no Time Trial): balloons `0x93` x4 (red), `0x9A` x4 (blue), `Brontosaurus` `0x9D`, 2
  `ActivationZone`s. Group 101 (Token Tussle only): `0x93` x4, `0xB6` x5 (green). Group 7: `TrackItem`
  `0x94`-`0x97`, `0x99`. Group 5 (Adventure, offline): 19 coins `0x92`, key `0xA1`. Group 6: 8 silver coins
  `0x68`. Group 202 (plane): 4 air-ring zippers `0x8A`; plus 2 ground zippers `0x88`. 16 `TussleToken`s (mode 1).
- **T.T. ghosts:** car `0x10C8`, plane `0x13BE`, hovercraft `0x13BD` (scene def `+0x1A`/`+0x1C`/`+0x1E`).
- **Balloon Touch:** objects `0x01DB` (50 `TouchBalloon`, 16 `TouchBanana`, one gate `0xCE`); rank thresholds
  at BTC def `+0x18` (bronze 25) and `+0x1A` (silver 35), gold = 50 (`BalloonChallengeScene_StateResults`).
- **Unused:** placement list `0x0061` (`LEVEL_DL_MINIGAMES`) is `0x01DB` with record 1's type changed from `0xCE`
  to `0xD2`. The reverse def `0x65` points at placement asset `0x01D5`, which is not in `assets.bin`.
- **EUR:** world and placements identical to USA.

## See also

- [Dino Domain](Dino_Domain.md) - [Fossil Canyon](Fossil_Canyon.md) - [Wish Key](Wish_Key.md) -
  [Balloon Touch Challenge](Balloon_Touch_Challenge.md) - [Time Trial](Time_Trial.md)
