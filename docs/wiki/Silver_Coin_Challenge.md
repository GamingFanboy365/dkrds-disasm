# Silver Coin Challenge

The Silver Coin Challenge is a single player mode in which eight [Silver Coins](Silver_Coin.md) are scattered around a
track. To clear it you have to pick up all eight **and** win the race. On N64 this was part of the adventure; on DS it
is a separate mode that you buy from [Taj](Taj.md) and unlock track by track through the
[Balloon Touch Challenges](Balloon_Touch_Challenge.md). There is a normal and a mirrored version.

| | |
|---|---|
| Type | Game mode (single player) |
| First appearance | Diddy Kong Racing (N64, 1997), as part of Adventure Mode |
| Players | 1 ("Single player only") |
| Goal | collect 8 silver coins and finish 1st |
| Tracks | all 24 (20 original + 4 [DK Island](DK_Island.md)) |
| Cost | 20 coins (Coin Challenge), 20 coins (Coin Ch. Mirror) |
| Asset IDs | silver coin object `0x68`; scenes `0x3D`-`0x50`, `0xC8`-`0xCB` |

## In the game
- **Buying it:** the mode is sold in [Taj's Wishes Menu](Taj_Wishes_Menu.md) as "Coin Challenge" for 20
  [Rare Coins](Rare_Coin.md). The mirrored version, "Coin Ch. Mirror", also costs 20 and appears once you have
  [Adventure 2](Adventure_2.md).
- **Unlocking tracks:** each of the 20 original tracks becomes available once you reach **bronze or better** in that
  track's [Balloon Touch Challenge](Balloon_Touch_Challenge.md). Normal tracks use your first adventure's medals,
  mirrored tracks use your Adventure 2 medals. The first time you earn a bronze, a short scene tells you "A Coin
  Challenge track has been unlocked" the next time you are back in the hub.
- **DK Island tracks** need two things: the track must be bought from Taj, and you need **gold on all 20** Balloon Touch
  Challenges (in the same adventure). That makes them the hardest coin challenges to open.
- **Playing:** eight silver coins are spread around the track. A coin stack on the screen counts
  them, and the crowd cheers when you get the eighth. You must still finish first.
- **Clearing:** collect all eight and win, and the track gets a completion mark on the track picker. The game saves
  right away.

### Tips
- Coins are worthless if you lose: grab them on the early laps, then race clean on the last lap.
- The mirrored version flips the track, so your normal racing lines will not work. Re-learn where the coins are.

## Differences from the N64 version
- On N64, the silver coin challenge was the second visit to each track during Adventure, and winning it was
  required for the boss rematch. On DS, Adventure uses [Balloon Touch Challenges](Balloon_Touch_Challenge.md)
  instead, and the coin challenge is an optional, bought mode with a mirrored variant.
- The four [DK Island](DK_Island.md) tracks have coin layouts too.

## Technical details
For ROM hackers and the curious:

- **Mode flag:** byte `0x020D0C05`. It makes `TrackPicker_GetSceneId` (ov02 `0x020E67CC`) pick the coin scenes
  `0x3D`-`0x50` (and `0xC8`-`0xCB` for DK Island; `Scene_IsSilverCoinChallenge` `0x01FFF630`), and makes
  `RaceScene_Ctor` spawn placement group 6: exactly eight `0x68` objects on each of the 24 tracks.
- **Counting:** racer `+0x238` counts the coins (`HudCoinStack` shows up to 8; the crowd sound plays at 8).
  `RaceScene_StateRace` (ov00) sets `Progress_SetBit38(track, mirror)` and saves when the player has 8 and finishes
  1st. The mirror flag is `0x027E0B70`. `TrackPicker_ShowInfo` draws the completion mark.
- **Track unlocks:** `TrackPicker_BuildList` (ov02 `0x020E5878`): N64 tracks need a Balloon Touch rank of bronze or
  better (`+0xF4` ranks, mode 0 for normal, mode 2 for mirror). DK Island tracks need the purchase flag and gold on all
  20 Balloon Touch Challenges in that mode.
- **Shop items** (table `0x0209A270`): Coin Challenge 20 coins, misc flag `0x1`; Coin Ch. Mirror 20 coins, misc flag
  `0x2`, offered after Adventure 2.
- **Unlock scene:** the first bronze sets flags110 `0x200`; `Game_ChangeScene` then plays `0xD0`
  (`LEVEL_SILVERCOIN_UNLOCKED`) on the next hub entry. Texts `0x14FD`/`0x14FE`; mode descriptions `0x126E`/`0x126F`.

## See also
- [Silver Coin](Silver_Coin.md)
- [Balloon Touch Challenge](Balloon_Touch_Challenge.md)
- [Taj's Wishes Menu](Taj_Wishes_Menu.md), [Adventure 2](Adventure_2.md)
