# Options and saving

This page covers the game's settings menus and how Diddy Kong Racing DS saves your progress. The cartridge has four save slots for adventures, plus a shared store for the things you make or collect: player icons, billboards, recorded sounds, Wish Race tracks and time trial ghosts. All of these can be browsed, deleted or sent to friends. The game saves automatically, and the European version adds a language setting.

| | |
|---|---|
| Type | Menu / system |
| First appearance | Diddy Kong Racing (N64, 1997), which saved to the cartridge and the Controller Pak; this menu is new in DS |
| Save slots | 4 game slots, plus shared data |
| Saves | Automatically ("Saving. Do not power off!") |
| Settings | Music volume, effects volume, Rumble Pak, plane controls; Language (Europe only) |
| Languages | USA: English. Europe: English, French, German, Italian, Spanish |
| Asset IDs | front-end scene `0x09`; save chip 2 Mbit flash |

## In the game

### Game Settings

| Setting | Values |
|---|---|
| Music volume | 0-5 (default 4) |
| FX volume | 0-5 (default 4) |
| Rumble Pak | On / Off. It only switches on with a Rumble Pak in the Game Pak slot, and gives a short rumble as a test. |
| Plane controls | Normal or inverted up/down ("Invert Y axis") |
| Language | Europe only: English, French, German, Italian, Spanish |

The European version starts in the language your DS is set to (if it is one of the five) and otherwise uses English. You can change it at any time in Game Settings. The words "Go!", "Get Ready", "Final Lap", "Lap Two" and "Wrong Way" on the race screen are translated too.

There is also a **Multiplayer Options** page (see [Multiplayer](Multiplayer.md)) and a **Statistics** page. Statistics tracks your total game time, time spent racing and exploring, time in each vehicle, race wins and losses, and your most used character and weapon.

### Save slots

There are four save slots ("SAVE SLOT 1" to "4"). Each holds one adventure with its own name, profile, balloons, coins, upgrades and unlocks. The game saves by itself at key moments, for example after a race, after buying a wish or after changing vehicle with Taj, and shows "Saving. Do not power off!" while it writes.

### Your saved items

Everything you make or collect is kept in a shared store that every slot can use:

| Item | How many fit |
|---|---|
| Player icons | 39 |
| Billboards | 7 |
| Recorded sounds | 6 |
| Wish Race tracks | 31 |
| Your Time Trial ghosts | 73 |
| Friends' Time Trial ghosts | 31 |

The **data browser** sorts them into these six folders. For each item you can:

- **Erase** it
- mark it as your **Favorite** (for example, the icon or billboard you use)
- **Send** it, or **Send All**, to a friend nearby
- **Play SFX** to hear a recorded sound

A friend's item arrives with "You have received a gift!". If you already have it, or have no room for it, you are told so.

### Erasing

The save data page lets you:

- **erase a single save game**
- **Restore Factory Defaults**, which wipes everything: all four save games, your settings and every saved item (the game warns that all data will be lost)

If the game finds damaged data when it starts, it says so, removes the broken entries and keeps the rest.

## Differences from the N64 version

- The N64 version saved adventures to the cartridge and time trial ghosts to a Controller Pak.
- The shared store of icons, billboards, sounds, tracks and ghosts, and sending them to friends, are new in DS.

## Technical details

For ROM hackers and the curious:

### Save chip and file system

- **Chip:** identified as `0x1202` (2 Mbit / 256 KB flash). `SaveFS_Mount` (`0x02003008`) checks that the layout ends below `0x40000` (it ends at `0x3F004`).
- **Page 0:** the signature `DKR07` plus a generation word, which `SaveFS_EraseAll` increments.
- **Records:** each record has a `0x18`-byte header. `SaveRecord_GetTypeSize` is at `0x0205DB80` and `SaveFS_GetTypeLayout` at `0x02003718`.

  | type | contents | size | first slot | slot size | slots |
  |---|---|---|---|---|---|
  | 8 | system data | `0xDC8` | `0x100` | `0xE00` | 2 |
  | 7 | game slot | `0x328` | `0x1D00` | `0x400` | 4 |
  | 1 | player icon (32 x 32) | `0x220` | `0x2D00` | `0x238` | 39 |
  | 6 | billboard (64 x 64, 4 bpp) | `0x800` | `0x8400` | `0x818` | 7 |
  | 3 | own ghost | `0x4FC` | `0xBD00` | `0x514` | 73 |
  | 4 | friend's ghost | `0x4FC` | `0x23000` | `0x514` | 31 |
  | 5 | Wish Race track | `0x24` | `0x2CE00` | `0x3C` | 31 |
  | 2 | recorded sound | `0x2EE0` | `0x2D600` | `0x2EF8` | 6 |
- **Game slot:** `SaveGame_Serialize`, version `0x30328`. It holds the profile at `0x020D1070` (`0x20C` bytes), followed by the progress data.
- **System data:** `Save_Serialize` / `Save_Deserialize` (`0x02040B3C`), version `0x30DC8`. It holds the language (first field), the `0x400`-byte block at `0x020D15D4`, and the DWC user data at `0x020D1A50`.
- **Boot check and repair:** at boot, `EsrbScene_StateMain` runs `SaveFS_Repair`, which drops bad records. If no system data can be loaded (a blank or ruined chip), it then calls `SaveFS_EraseAllChecked` and writes fresh defaults. Text `0x1503` reports damaged data.
- **Autosave:** `Game_AutoSave` (`0x0203F7D8`). `SavingNotice_Update` shows text `0xCC7`.

### Menus

- **Game Settings:** `FrontEndScene_OptionsEnter` (ov02 `0x020E241C`, page 1).
  - `FrontEndScene_OptionsChangeValue` toggles the rumble and plane-control bytes `0x020D1070` `+3` / `+2` and steps the volumes `+0` / `+1` from 0 to 5.
  - `FrontEndScene_VolumeToLevel` divides the stored volume by 25.4.
  - `Profile_SetDefaults` (`0x0203E824`) sets both volumes to level 4.
- **Save data page:** `FrontEndScene_SaveDataEnter` (`0x020E3CF8`, page `0x10`). Texts `0x136D` (erase a save game) and `0x134A` / `0x1363` (factory defaults: `Progress_ResetAll` plus `SaveFS_EraseAll`, which bumps the generation word so every record goes stale). The similar texts "ERASE ALL SAVE DATA" (`0x10E0`) and its warning `0x10E4` are not loaded directly by any code.
- **Data browser:**
  - `DataBrowser_Ctor` (`0x0204ACB4`, page `0xF`).
  - Its six-folder table is at `0x0208D098`: types 1, 6, 5, 2, 3, 4.
  - Favourites go to the profile `0x020D1230` `+0x34` (icon) and `+0x32` (billboard).
  - Sending uses `DataTransfer` (link messages `0x29`/`0x2A`). Texts `0x1148`, `0x1234`, `0x1237`.

### Languages

- **Picking the language:** `Game_InitLanguage` (USA `0x0203E8D8`, EUR `0x0203EC44`) picks the language from the region word set by `Game_SetRegionId` (USA 1, EUR 2).
  - In USA it always picks English (0).
  - In EUR it maps the DS firmware language: French to 1, German to 2, Italian to 3, Spanish to 4, anything else to 0.
  - A region value of 3 would select language 5 (Japanese).
- **Text tables:** `Text_Get` reads tables `0x030A`-`0x030F`.
- **EUR Language row:**
  - Only EUR's Game Settings page has a fifth row, at the top.
  - Its label is text `0x124B`; its value is the current table's own language name, text `0x1225` (e.g. "ENGLISH").
  - EUR `FrontEndScene_OptionsChangeValue` (`0x020E5750`) row 0 steps the language word `0x020D3570` through 0-4, wrapping around.
  - Its help line is `0x14BB` ("CHANGE THE LANGUAGE").
- **Translated race words:** EUR-only functions pick per-language versions of them:
  - "Go" and "Get Ready": `Hud_GetGoSpriteAssetId`, `Hud_GetReadySpriteAssetId`, using sprites `0x1530`-`0x1537`
  - "Final Lap", "Wrong Way" and "Lap Two": the matching HUD defs

## Unused and cut content

- **Unused languages:**
  - The USA cartridge carries complete French, German, Italian and Spanish text tables that it can never load.
  - Both versions keep a slot for Japanese, and the EUR cartridge has a placeholder Japanese table.
  - See [docs/unused.md](../docs/unused.md).
- **Unused text:** "Choose Language" (`0x580`, the very first string ID, present in USA as well) and "Placeholder copyright message" (`0x11F7`) are in the text table, but no code loads either one directly.

## See also

- [Billboard Editor](Billboard_Editor.md), [Sound Recorder](Sound_Recorder.md), [Time Trial](Time_Trial.md), [Wish Race](Wish_Race.md)
- [Multiplayer](Multiplayer.md), [Nintendo Wi-Fi Connection](Nintendo_Wi-Fi_Connection.md)
- [Versions](Versions.md), [docs/formats.md](../docs/formats.md)
