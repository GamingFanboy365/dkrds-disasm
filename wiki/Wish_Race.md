# Wish Race

A Wish Race is a race against [T.T.](TT.md) on a track that **you draw yourself** with the stylus. In
[Adventure Mode](Adventure_Mode.md), Wizpig has locked T.T. behind a Wish Door in each of the four main worlds; find the
world's [Wish Key](Wish_Key.md), open the door, draw a course and beat T.T. on it to win a piece of his amulet. The
finished courses float in the sky, among the clouds. Wish Races can also be bought as a single player and a multiplayer
mode in [Taj's Wishes Menu](Taj_Wishes_Menu.md).

| | |
|---|---|
| Type | Game mode / race |
| First appearance | new in DS |
| Opponent | [T.T.](TT.md) |
| Unlocked by | a world's [Wish Key](Wish_Key.md) (Adventure); 50 coins each for the single player and multiplayer versions |
| Reward | a piece of T.T.'s amulet (4 pieces in all, see [Amulets](Amulets.md)) |
| Track | drawn in the [Track Editor](Track_Editor.md) |
| Music | a cloud theme for each world: Dino, Beach, Ice and Forest |
| Asset IDs | scenes `0x8A` (editor), `0x8B`-`0x8E` (races); world `0x0851` |

## In the game

### Freeing T.T. in Adventure
1. In each world hub, T.T. calls out from behind the Wish Door: "Help me! WizPig has trapped me behind this door. Find
   the hidden key to unlock it. Hurry!!!"
2. The key is hidden on one of the world's tracks and only appears in Adventure:

   | World | Key track |
   |---|---|
   | [Dino Domain](Dino_Domain.md) | [Ancient Lake](Ancient_Lake.md) |
   | [Snowflake Mountain](Snowflake_Mountain.md) | [Snowball Valley](Snowball_Valley.md) |
   | [Sherbet Island](Sherbet_Island.md) | [Crescent Island](Crescent_Island.md) |
   | [Dragon Forest](Dragon_Forest.md) | [Boulder Canyon](Boulder_Canyon.md) |

3. With the key, the Wish Door opens ("Well done! The Wish Door is now open.") and takes you to the drawing screen.
4. Draw the track (see below), choose where the start line goes, and race T.T. Win and you get a section of T.T.'s
   amulet; the game counts down the parts that remain until "FANTASTIC!!! THE T.T. AMULET IS NOW COMPLETE!"

### The three guided tracks
Your first three Wish Races are taught step by step. T.T. lays out icons and you connect them in the direction of the
arrows:

| Wish Race | What you draw |
|---|---|
| 1st | a short practice line, then a **square** loop |
| 2nd | an **L-shaped** loop |
| 3rd | a **T-shaped** loop |
| 4th | anything you like: "Draw any track you like and I will challenge you on it!" |

Then you only need to draw a line across a straight part to set the start.

### Racing in the sky
The course is built from your drawing: road pieces for every straight and bend, small hills and dips, cloud scenery
around it, and a start gate. Fall off the edge (no ground under you for a little over half a second) and you are put
back on the track.

### All four pieces
With all four amulet pieces you can enter the T.T. door in [Future Fun Land](Future_Fun_Land.md), which says "To enter
this door, you must first collect all four pieces of T.T.'s amulet!" until then.

### Wish Races outside Adventure
- **SP Wish Race** (50 coins) appears in Taj's shop once you have at least one amulet piece (or in Adventure 2).
- **MP Wish Race** (50 coins) lets several players take turns designing tracks; see [Track Editor](Track_Editor.md).

## Differences from the N64 version
Wish Races are new. On N64 the four keys opened the battle arenas, and winning those battles gave the pieces of T.T.'s
amulet. On DS the keys open Wish Doors, the amulet comes from Wish Races, and the arenas are now multiplayer only
([Battle Mode](Battle_Mode.md)).

## Technical details
For ROM hackers and the curious:

- **Scenes:** `0x8B` `WISH_RACE_DINO_DOMAIN.lev`, `0x8C` `WISH_RACE_SHERBERT_ISLAND.lev` (spelled that way),
  `0x8D` `WISH_RACE_SNOWFLAKE_MOUNTAIN.lev`, `0x8E` `WISH_RACE_DRAGON_FOREST.lev`, all `RaceScene` (ARM9 defs,
  `Scene_IsWishRace` `0x01FFF648`). Each def names world `0x0851` and the tunes `TUNE_DINO_CLOUDS` /
  `TUNE_BEACH_CLOUDS` / `TUNE_ICE_CLOUDS` / `TUNE_FOREST_CLOUDS` with `..._FINSH` and `..._REPLAY` variants.
  `TrackEditor_NextRaceScene` (`0x0205A4E8`) cycles `0x8B`, `0x8D`, `0x8C`, `0x8E` (table `0x0208DAA8`).
- **Track build:** `WishTrack_Build` (ov00 `0x020F45FC`) decodes the 0x24-byte track at `0x020D1A2C`
  (`WishTrack_DecodePath`: up to 85 cells, 3-bit directions on a hex grid), places piece models from world `0x0851`
  (`WishTrack_GetPieceModel`, 27 entries at ov00 `0x020F71C0`; odd IDs are mirrored copies), adds hills with a fixed
  LCG seed `0xABCD1234` (`WishTrack_GenerateHeights`, so the same drawing always gets the same hills), and spawns
  `WishSceneryCluster` (`0x15D`, cloud sprites `0x140D`/`0x1419`/`0x141A`) and `WishStartGate` (`0x15E`).
- **Falling off:** `Racer_CheckFallOffTrack` respawns a Wish Race racer after 18 frames without ground.
- **Keys:** `BattleKey` `0xA1`-`0xA4` in spawn group 5 (Adventure, offline): `0xA1` Ancient Lake, `0xA2` Boulder
  Canyon, `0xA3` Snowball Valley, `0xA4` Crescent Island. Progress `+0x24` key bits; key cutscenes `0x97`-`0x9A`.
- **Reward:** `RaceScene_SaveResults` sets progress `+0x25` (hub mask: Dino 1, Sherbet 4, Snowflake 8, Dragon 2,
  `Progress_HubSceneMask`). Texts `0x05A3`, `0x1295`, `0x13B7`, `0x142E`-`0x1431`, `0x1372`.
- **Guided tracks:** `TrackEditorScene_Load` (ov02 `0x020F309C`) turns on the tutorial when fewer than three pieces
  are owned and picks the shape from the piece count; the shapes are at ov02 `0x02100604` (line 2 points, square 5,
  L 7, T 9). With three pieces the free editor is used.
- **Shop:** SP Wish Race misc flag `0x800`, MP Wish Race `0x1000`, 50 coins each (`ShopItem_IsAvailable`).

## Unused and cut content
- **`wish_race_test.lev`**, a Wish Race test level, is in the ROM but no scene loads it. Four models are only listed by
  it.
- World `0x0851` holds its 114 track-piece points twice, byte for byte; the second copy is never read, and points 111
  and 113 are not used by any piece.
- See [Unused content](Unused_content.md) and [docs/unused.md](../docs/unused.md).

## See also
- [Track Editor](Track_Editor.md)
- [T.T.](TT.md), [Wish Key](Wish_Key.md), [Amulets](Amulets.md)
- [Adventure Mode](Adventure_Mode.md), [Taj's Wishes Menu](Taj_Wishes_Menu.md)
