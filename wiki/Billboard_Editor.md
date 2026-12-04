# Billboard Editor

The Billboard Editor lets you paint your own picture with the stylus and put it up on the advertising billboards beside the racetracks. Every time you race, the billboard shows your artwork instead of the standard picture. You buy the tool from [Taj](Taj.md) for 50 [Rare Coins](Rare_Coin.md). After that it sits under **Personalize Game** in [Taj's Wishes Menu](Taj_Wishes_Menu.md), next to the player icon editor, which works the same way.

| | |
|---|---|
| Type | Mode / tool |
| First appearance | New in DS |
| Unlock | 50 coins in Taj's Wishes Menu (Unlockables) |
| Canvas | 64 x 64 pixels, 16 colours |
| Storage | Up to 7 saved billboards |
| Shown in | Races, time trials, battles, Token Tussle, Silver Coin and Balloon Touch challenges |
| Asset IDs | editor object `0xF2`; save record type 6; in-race asset `0x10FF` |

## In the game

Once bought, open Taj's Wishes Menu and choose Personalize Game, then Edit Billboard.

**Picking a billboard.** A grid shows "Your billboards" (and those made in your other save slots). From here you can:

- pick the billboard to use in races
- start a new one
- edit an existing one
- delete one ("DELETE THIS BILLBOARD?")

**Painting.** The canvas is a 64 x 64 picture in 16 colours. The tools are:

- draw
- erase
- fill (floods an area of one colour)
- a colour picker (copies a colour from the picture)

Brushes come in three sizes: 1 pixel, 2 x 2 and 3 x 3. Drawing makes a scratchy carving sound.

**On the track.** The billboard you mark as your favourite replaces the stock billboard picture on the courses. It shows up in:

- normal races and Time Trials
- battles and Token Tussle
- Silver Coin and Balloon Touch challenges

It does not show in Wish Races.

**Sharing.** Billboards are saved items, so you can send them to friends nearby from the data browser in the Options menu. A received billboard lands in your Billboard folder ("You have received a gift!"). See [Options and saving](Options_and_saving.md).

Tips:

- The fill tool makes big backgrounds quick. Paint the background first and the details on top.
- The colours are a fixed set of 16, the same set for every billboard, so a design looks the same on a friend's game.

## Differences from the N64 version

The N64 game had no editors of any kind; this is new in DS.

## Technical details

For ROM hackers and the curious:

- **Editor:**
  - `IconEditor` (object `0xF2`, ARM9 `0x0204CDE4`) is shared with the icon editor.
  - `WishesScene_BillboardEditorEnter` (ov07 `0x02106D90`, page 8) opens it in billboard mode. The icon editor is page 20, at 32 x 32.
  - The picker is page 22 (`BillboardPicker_*`, built on `GridPicker`). It adds the billboards of the other game slots with `Save_GetOtherSlotBillboards` (`0x02040C9C`, profile `+0x1F2`).
  - Drawing plays `SE_carve_01` (`IconEditor_UpdateDrawSound`).
- **Unlock:** shop item 17, misc flag `0x20000`. Personalize menu `0x19` hides the entry until that flag is set.
- **Save format:** record type 6, `0x800` bytes (64 x 64 at 4 bits per pixel), 7 slots of `0x818` bytes from offset `0x8400`. See [Options and saving](Options_and_saving.md).
- **Choosing the billboard:** the chosen billboard's record ID is the profile field `0x020D1230 + 0x32` (`DataBrowser_SetFavoriteId`).
- **Loading in a race:** when a gameplay scene loads, `RootScene_Update` (`0x02046D20`) calls `AssetCache_Add(6, id, 0x10FF)`.
  - It does this for races (except Wish Races), Token Tussle and battles, Silver Coin challenges, Balloon Touch challenges and the balloon-win cutscene `0x92`.
  - It does not do it while a link session is active (bytes `0x027E0B88`/`0x027E0B98`).
  - `SaveRecord_Decode` (`0x0205DC48`) turns the record into a 64 x 64 4bpp image (`Image_Build4bpp`).
- **Drawing it on the track:** `LevelWorld_InitTexScroll` (`0x02048180`) looks up asset `0x10FF`. If the level has the texture with hash `0x802DB846`, it replaces that texture's pixels with the billboard. It takes the palette (`0x20` bytes) from asset `0x61E` (`Texture_ReplaceDataAndPalette`). That shared palette is why every billboard uses the same 16 colours.
- **Texts:** `0x127B` (shop description), `0x1435` ("Your billboards"), `0x14D7` (delete prompt), `0x148D`.

Do not confuse these with the "billboard quads" in [docs/formats.md](../docs/formats.md): those are the camera-facing sprites (trees, flowers, flames) of the 3D engine.

## Unused and cut content

[docs/unused.md](../docs/unused.md) lists two unused gold car and gold plane billboard *quads*, but those are 3D sprites, not part of this editor. No unused content specific to the editor is known.

## See also

- [Taj's Wishes Menu](Taj_Wishes_Menu.md), [Sound Recorder](Sound_Recorder.md)
- [Options and saving](Options_and_saving.md), [Multiplayer](Multiplayer.md)
