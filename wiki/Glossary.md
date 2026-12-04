# Glossary

A quick reference for the words you will meet on this wiki: first the ones players use, then the ones that come up
when people take the game apart. Each entry links to the page with the full story.

| | |
|---|---|
| Type | Reference |
| Covers | Game terms, fan shorthand, technical terms |
| See also | [Engine](Engine.md), [File formats](File_formats.md) |

## In the game

**Adventure 2**: the mirrored second run through Adventure Mode, opened by finishing the first. See
[Adventure 2](Adventure_2.md).

**Amulet**: one of two four-piece amulets in Adventure. Wizpig's amulet comes from beating each guardian twice;
T.T.'s comes from the Wish Races. See [Amulets](Amulets.md).

**Balloon door**: a door in a hub that opens once you have enough Golden Balloons. Track doors show two numbers: one
for the race and a higher one for the Balloon Touch Challenge. See [Adventure Mode](Adventure_Mode.md).

**Battle arena**: one of the four closed courses of [Battle Mode](Battle_Mode.md).

**Boss Touch Challenge**: the third, stylus-controlled race against a guardian, new in DS. See
[Boss races](Boss_races.md).

**BTC**: short for **Balloon Touch Challenge**, the Adventure mode where you pop balloons on a track with the
stylus. See [Balloon Touch Challenge](Balloon_Touch_Challenge.md).

**Coins**: usually means [Rare Coins](Rare_Coin.md), the game's money. Not to be confused with
[Silver Coins](Silver_Coin.md).

**DK Island**: the four new DS tracks, bought from Taj and raced outside Adventure. See [DK Island](DK_Island.md).

**Download Play**: letting friends without a cartridge join from one host card. See
[Download Play](Download_Play.md).

**Ghost**: a recording of a racer's run that you race against in Time Trial. T.T.'s ghosts set the times to beat.
See [Time Trial](Time_Trial.md).

**Golden Balloon**: the main prize of Adventure; 47 in all. See [Golden Balloon](Golden_Balloon.md).

**Guardian**: one of the four world bosses, [Tricky](Tricky.md), [Bluey](Bluey.md), [Bubbler](Bubbler.md) and
[Smokey](Smokey.md).

**Hub**: an area you drive around freely to reach the doors: the central island and one area per world. See
[Timber's Island](Timbers_Island.md).

**Level 4 item**: the super version of a weapon, reached with a [Power-Up Token](Power-Up_Token.md). See
[Weapon balloons](Weapon_balloons.md).

**Mirror mode**: tracks flipped left to right, unlocked with Adventure 2.

**Multi-card play**: local wireless play where everyone has their own cartridge. See [Multiplayer](Multiplayer.md).

**Power-Up Token**: a blue badge that turns your held item into its level-4 version. See
[Power-Up Token](Power-Up_Token.md).

**Rare Coin**: the gold "R" coins on the tracks, spent in Taj's shop. See [Rare Coin](Rare_Coin.md).

**Silver Coin**: the eight coins per track hunted in the [Silver Coin Challenge](Silver_Coin_Challenge.md).

**Start boost**: the extra speed at the start of a race, earned with a touch or microphone action. See [Car](Car.md),
[Hovercraft](Hovercraft.md) and [Plane](Plane.md).

**Taj token**: a red and gold medallion with Taj's face, collected in Taj's token challenge, in Token Tussle and in
the Smokey Castle battle. See [Taj Token](Taj_Token.md).

**Token Tussle**: a multiplayer mode where racers collect Taj tokens on a track. See [Multiplayer](Multiplayer.md).

**Touch challenge**: a stylus or microphone mini-game on the hub island. See [Touch challenges](Touch_challenges.md).

**Trophy Race**: a four-race cup at the end of each world. See [Trophy Race](Trophy_Race.md) and
[Trophies](Trophies.md).

**T.T.**: the stopwatch character who sets the Time Trial times and races you in the Wish Races. See [T.T.](TT.md).

**Wish Door**: the door in each world hub where T.T. is locked up; it opens with that world's Wish Key.

**Wish Key**: one of four keys hidden on tracks, one per world, that open the Wish Doors. See
[Wish Key](Wish_Key.md).

**Wish Race**: a race against T.T. on a track you draw yourself. See [Wish Race](Wish_Race.md) and
[Track Editor](Track_Editor.md).

**Wishes menu**: Taj's shop. See [Taj's Wishes Menu](Taj_Wishes_Menu.md).

**Zipper**: a boost pad on the track. See [Zipper](Zipper.md).

## Technical details

For ROM hackers and the curious:

**ARM9 / ARM7**: the DS's two processors. The game runs on the ARM9; the ARM7 handles sound, touch screen and
wireless hardware.

**Asset**: one numbered item in `assets.bin` (a model, texture bundle, sprite set, text table...). Its number is the
**asset ID**, written in hex, such as `0x0320` for Walrus Cove's world. See [File formats](File_formats.md).

**Asset type**: the build tool's tag in each asset header (`0x00`, `0x0C`, `0x17`, `0x18`, `0x2E`, `0x63`, `0x9A`).
The game itself never reads it.

**Bank (SBNK)**: a sound bank: the instruments a piece of music or the sound effects use.

**Billboard quad**: a flat textured square that always faces the camera (trees, balloons, signs).

**BGR555**: the DS colour format, 5 bits each of red, green and blue.

**Deps (exclusion list)**: the list of assets and sounds a scene declares it does not need, so one level file can
serve every character and vehicle.

**DWC**: Nintendo's Wi-Fi Connection library, which the game uses together with GameSpy code for online play.

**fx32**: the DS's fixed-point number format, where 1.0 is `0x1000`.

**glTF**: the open 3D file format the extractor writes models and tracks to.

**Huffman / LZ77 / RLE**: the three compression methods the DS BIOS supports. Most compressed assets use **LZ77**.

**IS-NITRO**: Nintendo's DS development hardware. The 2004 prototype is a memory image for it, not a cartridge ROM.

**ITCM / DTCM**: small fast memories next to the ARM9, where the game keeps some speed-critical code and data.

**Level file (`.lev`) / manifest**: a scene's list of asset IDs and sound-effect IDs to load.

**Matching disassembly**: source that rebuilds the original program byte for byte. All four builds covered here
match.

**Metatile / tilemap / tile set**: the pieces of a 2D background: 8x8-pixel tiles, grouped 4x4 into metatiles,
arranged by a tilemap.

**NitroSDK**: Nintendo's DS development kit, whose library functions make up much of the code.

**Object**: anything in a level that has behaviour: racers, balloons, coins, doors, bosses. Created by number through
the **object factory**. See [Engine](Engine.md).

**Orphan asset**: an asset listed only by level files that no scene loads.

**Overlay**: a piece of code loaded into memory only while it is needed. The game has eight (0-7).

**Placement list**: an asset holding a level's object layout, paths, checkpoints and cameras. Records can belong to a
**spawn group** that only appears in some modes.

**Progress record**: the save data block for an adventure at `0x020D14BC`.

**Scene**: one screen or level of the game (menu, race, hub, cutscene), identified by a **scene ID** such as `0x1A`
(the Walrus Cove race). Defined by a **SceneDef**. See [`scenes.md`](../docs/scenes.md).

**SDAT**: the NitroSDK sound archive format of `sound_data.sdat`. It holds **SSEQ** sequences (music), an **SSAR**
sequence archive (sound effects), **SBNK** banks and **SWAR** wave archives (samples).

**Segment**: one section of a track world, with its own visibility mask.

**`SE_*` / `TUNE_*`**: the original names of sound effects and music pieces in the sound archive.

**Sprite cells**: the 2D graphics format for hardware sprites (HUD, menus), in 4-bit or 8-bit colour.

**State machine**: how objects and menus run: one routine at a time, switching when something happens.

**Texture bundle**: an asset holding named textures and palettes (type `0x0C`).

**Type `0x17`**: dead animation clips written by a debug build of the export tool; never loaded.

**Vtable**: a C++ table of method addresses. Classes in the disassembly are identified by their vtables.

**World**: a track, hub, arena or boss level's geometry (type `0x9A`).

## See also

- [Engine](Engine.md), [File formats](File_formats.md), [Unused content](Unused_content.md)
- [Home](Home.md)
