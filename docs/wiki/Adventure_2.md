# Adventure 2

Adventure 2 is the second, mirrored run through [Adventure Mode](Adventure_Mode.md). It opens once you beat
[Wizpig](Wizpig.md) at the end of the first adventure. Every track, hub and boss course is flipped left to right, you
start again from zero balloons, and finishing it unlocks Wizpig as a playable racer. Starting it also gives you
mirror mode elsewhere in the game.

| | |
|---|---|
| Type | Game mode (single player) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Unlocked by | beating Wizpig's second race in [Adventure Mode](Adventure_Mode.md) |
| Reward | [Wizpig](Wizpig.md) as a playable character |
| Also unlocks | mirror mode, the mirrored [Silver Coin Challenge](Silver_Coin_Challenge.md) in the shop |
| Asset IDs | game mode 2; texts `0x14B3`, `0x14E0` |

## In the game
- **Unlocking:** beat Wizpig in Future Fun Land. The game tells you "Well done, you have unlocked Adventure 2. You can
  now play the adventure in mirror mode."
- **Starting:** pick Adventure 2 from the main menu and choose a character. The first time you do this, the story
  progress in your save slot (balloons, race wins, keys, trophies, boss wins, T.T.'s amulet pieces) is wiped so you
  can play it all again. Your [Rare Coins](Rare_Coin.md), shop unlocks and T.T. ghost records are kept.
- **Everything is mirrored.** Left turns are right turns. The rules, door counts and challenges are the same as in
  the first adventure.
- **Separate medals.** Your [Balloon Touch Challenge](Balloon_Touch_Challenge.md) bronze/silver/gold results are kept
  apart from the first adventure's, and they unlock the *mirrored* [Silver Coin Challenge](Silver_Coin_Challenge.md)
  tracks.
- **The hub puzzles come back.** The [touch challenges](Touch_challenges.md) on the island (like the drawing puzzle)
  remember their rewards separately for each adventure, so you can win them again.
- **Wish Races in the menu stay open.** Even though the T.T. amulet pieces are cleared, the game treats the first
  adventure's amulet as complete when you are outside Adventure 2, so the Wish Race unlocks you earned keep working.
- **Finishing:** beat Wizpig again in Adventure 2 and he joins the roster.

## Differences from the N64 version
- On N64, Adventure 2 also mirrored the tracks, but its main twist was a harder set of silver coin challenges in
  every race. On DS there are no silver coins in Adventure at all; the mirror run is a straight replay, and the
  coin hunting lives in the separate [Silver Coin Challenge](Silver_Coin_Challenge.md) mode.
- On DS, finishing Adventure 2 unlocks Wizpig as a racer.

## Technical details
For ROM hackers and the curious:

- **Game mode** word `0x020D0C2C` = 2. `FrontEndScene_ApplyMenuChoice` (ov02 `0x020FD86C`) sets it and turns on the
  mirror flag `0x027E0B70`, which scene constructors pass to `MirrorMode_Set` (`0x027E0B54`). Mirroring negates X in
  the projection (`SingleWorldView_UpdateProjection`), flips the cull mode (`MirrorMode_GetCullMode`) and swaps the
  left/right keys (`RacerInput_SwapLeftRight`).
- **Unlock:** `BossScene_StateFinish` (ov03): when the Wizpig 2 beaten flag (`0x4000`) is first set in mode 0 it sets
  misc flag `0x200` and queues `0xCE` (`LEVEL_TAJ_UNLOCKED`); in mode 2 it sets misc flag `0x400` and queues `0xCF`
  (`LEVEL_WIZPIG_UNLOCKED`). `Progress_HasFlag4000OrA2Started` (`0x0203FD20`) is what the main menu and the shop check
  for Adventure 2.
- **Starting:** `CharacterSelectScene_Update` (ov07) calls `Progress_Clear` (`0x0203F944`, zeroes the first `0x28`
  bytes of the progress record) and `Progress_SetAdventure2Started` (`+0x64`) the first time a character is picked in
  mode 2. Coins (`+0x28`), T.T. ghost bits (`+0x2C`), silver coin bits (`+0x38`), Balloon Touch ranks (`+0xF4`) and misc
  flags (`+0x508`) are outside that range.
- **Per-mode data:** Balloon Touch ranks are stored at `+0xF4 + mode*0xC`; hub puzzle rewards at `+0x114` (mode 0) or
  `+0x115` (mode 2) (`Progress_SetAdventureFlags`).
- **Amulet count:** `Progress_CountFlags25` (`0x0203FBDC`) returns 4 when the game mode is 0 and Adventure 2 has
  started; otherwise it counts the bits of `+0x25`.

## See also
- [Adventure Mode](Adventure_Mode.md)
- [Wizpig](Wizpig.md), [Boss races](Boss_races.md)
- [Silver Coin Challenge](Silver_Coin_Challenge.md), [Taj's Wishes Menu](Taj_Wishes_Menu.md)
