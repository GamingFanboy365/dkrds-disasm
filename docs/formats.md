# File formats

Status of every data format found in the ROM filesystems. Feeds the
"file formats documented" column in the README (`tools/progress.py`).

## ROM container (all versions) -- documented

Handled by `tools/nds.py` / `tools/extract.py`. Retail ROMs use the
standard NDS layout (header, ARM9 + "nitrocode" footer, ARM9 overlay
table, overlays, ARM7, FNT, FAT, banner, files). Every byte of each ROM is
accounted for: `build/<ver>/extract/layout.json` lists each region and
each gap (gaps are either a single fill byte or saved as a blob), and
`tools/rombuild.py` rebuilds the exact image.

- USA/EUR end with a 0x88-byte RSA signature block (`ac 01 00 ...`) right
  after the last file, before the 0xFF padding up to 32 MiB.
- The Download Station demo has the same kind of signature after its
  banner (multiboot images must be signed).
- The prototype is an IS-NITRO debugger image ("NitroDefault"): a 0x200
  byte header holding only ARM9/ARM7 `rom start, rom end, ram address,
  size` quads, followed by the two binaries, zero padded.

### Code module layout (NitroSDK)

The ARM9 binary carries the SDK "module params" block (located via the
`0xDEC00621 0x2106C0DE` magic) that describes the autoload segments:

| version | ARM9 static | ITCM (0x01FF8000) | DTCM (0x027E0000) | SDK |
|---|---|---|---|---|
| USA  | 0x02000000-0x0209E2A0 | 0x7F60 + 0x20 bss | 0x80 + 0xC20 bss | 3.2 (`0x03027530`) |
| EUR  | 0x02000000-0x020A0FC0 | 0x7F60 + 0x20 bss | 0x80 + 0xC20 bss | 3.2 (`0x03027531`) |
| demo | 0x02000000-0x02240560 | autoloads as retail | | 3.2 (`0x03027531`) |
| proto| 0x02004000-0x02061994 (no autoloads) | | | pre-release SDK |

The retail ARM7 binary (0x02380000) is only a 0x1B0-byte loader; its code
lives in two autoloads: WRAM 0x037F8000 (0xD944 + 0x3A4C bss) and main
memory 0x027E0000 (0x184F0 + 0x1968 bss). The module-params pointer is the
word at 0x023800EC.

## ARM9 overlays (USA/EUR)

| ov | load addr (USA) | contents (first impressions) |
|---|---|---|
| 0-4 | 0x020E2200 (shared region A) | game modes / front end; ov04 holds the cutscene level names (`LEVEL_BALLOON_WIN.lev`, ...) |
| 5 | 0x02101... (region B) | Nintendo Wi-Fi Connection: DWC + GameSpy (gp*, gt2*, natneg, darray/hashtable) |
| 6 | region B | **no code**: 277,536 bytes of zeros except a single `01` at offset 0x20 -- a preinitialised memory pool that replaces ov05 when Wi-Fi is not loaded |
| 7 | region B | small module (0x7B60 bytes) |

All overlays have flag `0x02` (digest-checked) and none are compressed.

## `game/*.lev` -- documented

Level/scene manifests. Two consecutive lists, each a little-endian `u16`
count followed by that many `u16` values:

1. asset IDs to load from `game/assets.bin` (USA max ID `0x1511`);
2. **sound-effect IDs** (indices into `SEQ_SE`, see [`sound.md`](sound.md);
   0-0x11E). `Sound_LoadScene` reads this list (it reloads the `.lev`
   file) and loads exactly these effects; an effect in no reachable list
   can never play (see [`sound.md`](sound.md)). Track levels list the
   engine, weapon, character hit/laugh and track-specific effects
   (`forward_ancient_lake.lev`: 142, among them `SE_dino_roar` and
   `SE_splash`); front-end manifests 7-41 (only `ESRB_SCREEN` has none);
   27 of the 52 cutscenes list only `SE_egg_pickup` (the text-box sound),
   5 none, and the boss / Wizpig / balloon-win / player-lose cutscenes a
   full race set; `SFXTESTLEVEL.lev` lists 229. The asset loader
   (`AssetSet_ReadAll`) walks only the first list.

All 146 `.lev` files in USA and EUR parse exactly this way with no
trailing bytes. Example: `LEVEL_TEXT_MENU.lev` = `01 00 0a 03 00 00`
(one asset, 0x030A; no objects).

## `game/assets.bin` -- container documented

17 MB (USA) / 17.6 MB (EUR) archive holding nearly all graphics, models
and level geometry. Read by `AssetArchive_Open` (open: reads the count, then
the ID list and table in one go, 10 bytes per entry) and
`AssetArchive_Read(id, dst, max, &size)` (binary-searches the ID list via the
ITCM helper at `0x01FFB344`, then seeks and reads the stored entry).
`tools/assets.py` reads it.

```
u32  count                      USA 2247, EUR 2305
u16  id[count]                  ascending, sparse (0x0006 .. 0x1511)
     (pad to 4 bytes)
struct { u32 offset, size; } entry[count]   absolute offsets, stored back to back
...  entry data
```

How the game loads assets (USA addresses; names in
`config/usa/names_arm9.txt`): an *asset set* is filled from a `.lev`
manifest by `AssetSet_AddManifest`, then `AssetSet_ReadAll` reads every
listed entry through `AssetArchive_Read` and `AssetSet_Decompress`
unpacks them in place (`flags & 2` LZ77, `& 1` Huffman, `& 4` RLE, else
plain copy). `ALWAYS_LOADED.lev` goes into a permanent set at
`0x020A2DF0`; level manifests go into a second set at `0x020A2DC0`. There
is no other reader of `assets.bin`, so assets missing from every manifest
are never loaded. Game code fetches loaded assets with
`Asset_Get(id)` (`0x0200E09C`), which searches the level set, then the
ALWAYS_LOADED set (`AssetSet_Find`, returning a pointer just past the
8-byte header), then a small separate keyed cache.

If a set's buffer overflows while loading, `AssetSet_ReadAll` stops in the
hardware debugger (`mov r8, r8; mov r8, r8; bkpt #0`), then formats
`"%d.bin"` for every remaining manifest ID, adds up `File_GetSize` of those
loose files and breaks again -- a developer report of how much memory the
level would need. So during development every asset also existed as a
loose file named by its decimal ID; `game/2264.bin` and `game/2265.bin`
are the two that remained in the shipped filesystem, because the
Download Play code opens them by path (see "`game/2264.bin`" below).

Separately, the scene's deps object collects IDs with
`AssetDeps_Add(deps, id, list)` -- list 0 asset IDs, list 1 sound-effect
IDs; 496 calls in USA. These are **exclusion** lists: `AssetDeps_Lacks`
returns 1 when an ID is *not* listed, and `AssetSet_ReadAll` /
`Sound_LoadScene` load a manifest entry only then. The builders declare
what the current race does not need: `RaceDeps_Collect` passes
`Vehicle_DeclareAssets` the mask of vehicles not in use and declares the
characters not racing (`Character_DeclareVoiceSounds` adds their voice
lines), so one manifest per track serves every vehicle and character
combination.

Each stored entry normally starts with an 8-byte header:

| offset | type | meaning |
|---|---|---|
| 0x00 | u16 | flags: bits 0-3 = compression (0 none, 1 Huffman, 2 LZ77, 4 RLE -- the DS BIOS formats, so the payload starts with the usual `0x24/0x28`, `0x10`, `0x30` header); bit 15 = a build-tool flag that the game never reads (set in 1,324 of the 2,245 USA entries; it differs between USA and EUR on 128 entries whose payloads are byte-identical, so it says nothing about the content) |
| 0x02 | u16 | asset type (below) |
| 0x04 | u32 | unpacked size including this header, rounded up to 4 |

followed by the (possibly compressed) payload. Exceptions: entries
`0x08D8` and `0x08D9` have no header -- they are raw 512-byte tile data and
a 32-byte palette, and are byte-identical to the loose files
`game/2264.bin` and `game/2265.bin` (2264 = 0x8D8, 2265 = 0x8D9).

Asset types (USA counts; usage from the level manifests):

| type | count | what it is |
|---|---|---|
| `0x00` | 1480 | generic (graphics, palettes, tables ...); most assets |
| `0x0C` | 26 | used by race, battle, boss and hub levels (3-15 each) |
| `0x17` | 46 | **no live level uses this type**; data padded with `0xCC` bytes (looks like uninitialised memory from a debug-built converter); 4 are listed by `ROBTESTLEVEL` |
| `0x18` | 374 | **3D models** (363 in the current layout, 11 unused in an older 0x2C-byte-header layout; see "Type `0x18`" below); used by races, hubs, cutscenes and menus |
| `0x2E` | 275 | ~170 per race, battle, boss and hub level (1 for a Balloon Touch Challenge); payload always starts with `u32 2` |
| `0x63` | 1 | a single asset loaded by every race, battle, boss and hub level |
| `0x9A` | 44 | **level world geometry**: exactly one per playable level; the scene record's `+0x10` u16 is this ID (Ancient Lake -> `0x0216`) |

### Inside the asset types

`tools/assets.py <ver> classify` sorts unpacked assets into sub-formats.
Established so far (USA counts):

Type `0x00` is a family of 2D formats:

| sub-format | count | how it is recognised |
|---|---|---|
| palette | 364 | 32..512 bytes of BGR555 colours; many start with `0x7C1F` (magenta, the transparent key). Bit 15 is clear except in a few 256-colour palettes, where it is set in some entries (the hardware ignores it) |
| sprite cells, 4bpp | 406 | starts `00 00 01 00`; see "Sprite cell sets" below |
| sprite cells, 8bpp | 187 | starts `00 00 01 01`; the same format with 256-colour pixels (earlier taken for "sprite animations") |
| metatile set / 4bpp tile set | 124 | `u32 count`, then `count` x 32 bytes. Two formats share this shape: **metatile sets** (4x4 BG tile entries each: tile in bits 0-9, h/v flip in bits 10/11, palette in bits 12-15) and **4bpp tile sets** (one 8x8 tile of 4-bit pixels each, low nibble first). See "Backgrounds" below |
| tilemap | 86 | `u16 width, u16 height`, then `width*height` u16 entries -- **indices into a metatile set** (most are 8x6 = one 256x192 screen of 32-pixel blocks; also 48x48, 64x56, 92x99). In all 287 level uses, a metatile set loaded by the same level has enough entries |
| ghost record | 72 | 1,276 bytes: T.T.'s built-in Time Trial ghosts (held keys, run-length coded), three per course; see "Ghost records" below. Ten unused 3,608-byte assets are an older ghost format |
| cutscene animation | 61 | one cutscene shot: baked node animation (camera + skeletons) and the models it drives; see "Cutscene animations" below (includes `0x0D1A`/`0x1196` and `0x0F5A`/`0x0F7F`, earlier listed under "other") |
| 8bpp tile set | 7 | `u32 count`, then `count` x 64 bytes = 8x8 tiles at 8 bits per pixel (the pixel data behind tilemaps/metatiles; e.g. `0x0819` belongs to the unused two-screen forest background) |
| text table | 5 (EUR 6) | the per-language string tables `0x030A`-`0x030F`, see "Text tables" below |
| object placements | 65 | the object layout of a level, see "Object placements" below |
| billboard quad | 47 | a rigid type-`0x18`-layout model holding one textured quad, drawn as a camera-facing sprite (trees, balloons, fish, flowers, signs ...); see "Billboard quads" below |
| 48-byte metatile set | 39 | `u32 count`, then `count` x 16 u16 tile numbers (4x4, row-major), then `count` x 16 attribute bytes (shifted left by 10 by the game: h/v flip in bits 0/1, palette in bits 2-5). The split form lets tile numbers go past 1023: used by the scrolling full-course maps (one per course, hub and boss), whose tile sets are bigger than VRAM. See "Backgrounds" below |
| font sheet / canvas art / icon | 7 | headerless: the 4bpp glyph sheets `0x005E`, `0x005F`, `0x0060`, `0x0F02`, `0x11F4` ("Fonts" below), the track-editor cell art `0x0FB5`, and the banner icon `0x08D8`. No type-`0x00` asset is unidentified any more |

### Ghost records (track recordings, type `0x00`, 1,276 bytes)

The 72 "track recordings" are **Time Trial ghosts: T.T.'s built-in ghost
for each course and vehicle**. They are not AI paths or attract-mode
runs: they hold the *buttons* pressed on each racer update, run-length
coded, and the game replays them through a racer's normal input handler.
The 1,276-byte (`0x4FC`) layout is the same one the game uses for the
player's own saved ghost (save record type 3) and for ghosts received
through the Data Browser (type 4; `SaveRecord_GetTypeSize` `0x0205DB80`
gives `0x4FC` for both).

Code (USA):

- `RaceScene_SpawnRacers` (ov00 `0x020E5074`): when the Time Trial option
  byte `0x027E0B90` is set, it fills the eight racer slots like this:

  | racer | ghost |
  |---|---|
  | 0 | the player. It records into a fresh `0x4FC` heap buffer (`Racer_StartGhostRecording` `0x02036A6C`) |
  | 1 | the player's best ghost for this track and vehicle: cache ID `0x1118`, save type 3, which `RootScene_Update` (`0x02046D20`) loads with `AssetCache_Add(3, GhostKey_Make(0, track, vehicle), 0x1118)` |
  | 2 | **T.T.'s ghost**: `Asset_Get` of the scene definition's `+0x1A` (vehicle 0, car), `+0x1E` (vehicle 1, hovercraft) or `+0x1C` (vehicle 2, plane), picked by the current vehicle `0x027E0BD0`. This racer also gets bit 2 of `+0x1C8` |
  | 3-7 | up to five received ghosts: cache IDs `0x111B`-`0x111F` (`GhostSlot_GetAssetId` `0x0205DD28`, save type 4) |

  Every non-null ghost goes to `Racer_SetupGhostPlayback` (`0x02036B20`).
  Before that, the ghost's look `+0x38..+0x4B` is copied into the racer's
  PlayerInfo `+0x34..+0x47`.
- `Racer_SetupGhostPlayback` sets racer `+0x1C8` bit 1 (ghost), stores
  the record at racer `+0x1CC`, sets the input stream to play back from
  `rec+0x4C` with size `0x4B0`, calls `Racer_SetControlScheme(rec+0x14)`,
  removes the ghost's collisions and makes the model translucent.
- `Racer_SetControlMode` (`0x02034AD8`): mode 3 (racing) starts the
  stream (`RacerInput_StartStream`). For a ghost it also replays the
  recorded start boost through `Racer_StartScaledBoost(rec+0x0C)`
  (`0x0203411C`). For the recording racer, that function stores the
  scale into `rec+0x0C` instead.
- `RacerInput_Update` (`0x0203AC54`), `RacerInput_SetupRecorder`
  (`0x0203ACF0`), `RacerInput_PackKeys`/`UnpackKeys` (`0x0203ADAC`/`0x0203AE00`),
  `KeyRecorder_Record`/`Play` (`0x0200862C`/`0x020086A4`): the byte stream
  (below).
- `RaceScene_SaveResults` (ov00 `0x020E35B8`) runs after a Time Trial
  finish:
  - `Racer_FillGhostHeader` (`0x02036AA4`) fills the header.
  - If there is no ghost `0x1118` yet, or the new time is not slower
    than its `+0x10`, it stores the time in `+0x10` and saves the ghost
    with `GhostRecord_Save` (`0x020552EC`). That writes `+0x30` = 0 and
    saves the record as type 3 under the key
    `slot | track << 8 | vehicle << 14` (`GhostKey_Make` `0x020552C4`).
  - It then compares the player's time with T.T.'s ghost
    (racer 2) `+0x10`. Beating it, or racing with no T.T. ghost, sets the
    per-track/vehicle progress bit (`Progress_SetBit2C`). Once every
    allowed vehicle on tracks 0-19 has that bit
    (`Progress_HasBit2CForAllTracks` `0x0203FFAC`), the game sets misc
    flag `0x100` and queues scene `0xCD` (`LEVEL_TT_UNLOCKED`).
- `RaceScene_FinishRemainingRacers` (ov00 `0x020E5528`) gives an
  unfinished ghost its recorded `+0x10` as its finishing time.
  `Racer_CopyGhostNameToPlayer` (`0x0203BA6C`) shows the name at `+0x18`.
  `GhostRecord_PickSaveSlot` (`0x02055320`) keeps at most five received
  ghosts per track and vehicle and replaces the slowest (`+0x14` of
  the directory entry).

**Assets.** Only the 24 ARM9 race scene definitions name these assets:
the 20 N64 courses (`0x15`-`0x28`) and the four DK Island courses
(`0xC0`-`0xC3`, repeated in `0xC8`-`0xCB`). Each course has three IDs,
72 in all: `0x10C8` and `0x13BD`-`0x1403`. Each is loaded only by its own
`forward_*` manifest (`0x10C8` is also in `ROBTESTLEVEL`). The twin
scenes `0x3D`-`0x50` have zeros in those fields. The ov00 race scenes
(`0x51`-`0x64`, `0xC4`-`0xC7`) use word-sized fields from `+0x10` on,
and none of them holds a ghost ID.
The boss scenes `0x84`-`0x89` use `+0x1C`/`+0x1E` for something else
(`0xFFFF`, `0x6B`, `0x69`/`0x6A`).

| offset | type | meaning |
|---|---|---|
| `+0x00` | u32 | track index (`Track_FromScene`): 0-19 N64 courses, 20-23 DK Island |
| `+0x04` | u32 | character, copied from player 0's PlayerInfo `+0x24`; **10 (T.T.) in all 72** (`RaceDeps_IsCharacterInRace` loads character 10 whenever Time Trial is on) |
| `+0x08` | u32 | vehicle `0x027E0BD0`: 0 car, 1 hovercraft, 2 plane (also part of the save key) |
| `+0x0C` | s16 | start-boost scale, fx12 (`0x1000` = 1.0). Recorded by `Racer_StartScaledBoost`, replayed when the race starts. 0 means no start boost. Values 0-4096 in the data (4096 in 11 ghosts, 0 in 2) |
| `+0x0E` | u16 | padding (0) |
| `+0x10` | u32 | finishing time in 1/60 s (`Time_Format` 60 fps); 4,168-11,015 (1:09.47-3:03.58) |
| `+0x14` | u32 | control scheme (PlayerInfo `+0x28`, default 3); 3 in all 72. Playback re-applies it so the packed bits mean the same buttons |
| `+0x18` | u16[11] | racer name (UTF-16, `WStr_Copy` from the 0x16-byte player name table `0x020D0EE0`); `"TT"` in all 72 |
| `+0x2E` | u16 | padding (0) |
| `+0x30` | u32 | "reject" flag for received ghosts: `DataBrowser_Update` (`0x0204B608`) only looks for a slot (`GhostRecord_PickSaveSlot`) when it is 0 (`GhostRecord_IsField30Zero` `0x020553C4`); a non-zero value takes the "no slot" path and shows text `0x1235` "Time trial ghost not good enough to save!". `GhostRecord_Save` clears it; no code sets it. 0 in all 72 |
| `+0x34` | u32 | never read and never written (checked: `RaceScene_SpawnRacers`, `Racer_StartGhostRecording`, `Racer_FillGhostHeader`, `Racer_SetupGhostPlayback`, `Racer_StartScaledBoost`, `Racer_CopyGhostNameToPlayer`, `RaceScene_SaveResults`, `RaceScene_FinishRemainingRacers`, `GhostRecord_Save`, `GhostRecord_IsField30Zero`, `DataBrowser_Update`, `DataBrowser_ShowEntry`; the save and Data Browser transfer code copies or compares whole records). A player's ghost keeps whatever its fresh `Heap_Alloc` buffer held there. 0 in all 72 |
| `+0x38` | 0x14 bytes | vehicle look (PlayerInfo `+0x34`, `VehicleLook`): three s16 colour factors (`0x1000` = 1.0), u16 pad, u32 body-part index `+0x08` (`Racer_ApplyVehicleLook`), two u32 `+0x0C`/`+0x10` that are always 0 and unused: `VehicleLook_Reset` zeroes them, whole-look copies carry them along (`Racer_FillGhostHeader`, `LobbySync_FillLocal`, `PreviewVehicle_SetVehicleLook`), and no code sets or interprets them. All 72: `1.0, 1.0, 1.0`, part 0, zeros |
| `+0x4C` | 0x4B0 bytes | input stream (below), zero-padded |

**Input stream.** Each racer update produces one byte, held keys packed
by `RacerInput_PackKeys`:

| bit | key |
|---|---|
| 0-3 | d-pad up, down, left, right |
| 4 | button mask 0 of the control scheme (scheme 3: A, accelerate) |
| 5 | mask 1 (scheme 3: B, brake) |
| 6 | mask 2 (scheme 3: R, hop/slide) |

The masks come from table `0x0209793C` (`Racer_SetControlScheme`
`0x02034164`). `Racer_DecodeButtons` tests these three masks as *held*
keys. Item use and the other masks are not recorded. "Accelerate,
brake, hop" is the usual meaning of A/B/R; the code only shows the
masks.

`KeyRecorder` run-length codes the bytes:

- Pairs are `(value, count)` with count 1-255. A count of 255 starts a
  new pair with the same value.
- The recorder uses bit 7 as the single-frame flag
  (`KeyRecorder_SetSingleFrameBit(7)`): a run of exactly one frame is
  stored as the single byte `value | 0x80`, with no count byte. The
  recorder does this when it closes the run, by overwriting the count
  byte, so only the last open run can show count 1.
- Playback (`KeyRecorder_Play`) accepts both forms, and also a leading
  `(0, 0)` pair, which the recorder leaves when the first input is not 0.
- Recording stops when fewer than 4 bytes are left. This sets
  `RacerInput +0x14` bit 3, which is racer `+0x19C` bit 3, and
  `Racer_FillGhostHeader` then refuses to save the ghost (returns 0).

Checks (script over all 72):

- Each unpacks to exactly `0x4FC` bytes.
- Each header track index equals `Track_FromScene` of the scene that
  names it.
- Every stream decodes with nothing left over. A count of 1 shows up
  only in the final run, there are no zero counts, and no two neighbour
  runs share a value. Streams use 333-1,193 of the 1,200 bytes, then
  zeros to the end.
- The decoded frame count `f` matches the time: `+0x10 == 2*f` in 68
  records and `2*f + 1` in 4. So there is one stream entry per
  two 1/60 s timer ticks.
- The 7-bit values never combine left+right or up+down.
- The header vehicle matches the slot (`+0x1A`/`+0x1E`/`+0x1C`) for all
  57 slots that `Track_IsVehicleAllowed` (`0x02041224`, table
  `0x0208CF7C`) allows.

**Unused / odd:** the 15 slots for vehicles a course does not allow are
**byte-identical copies** of an allowed vehicle's ghost. Their headers
keep the original vehicle, so only 57 distinct T.T. ghosts exist. Time
Trial never loads the copies: its vehicle choice starts at the course's
default vehicle and left/right only steps to vehicles
`Track_IsVehicleAllowed` accepts (`TrackSelectScene_InfoPageUpdate`, ov02
`0x020EECD0`):

| course | slot -> copy of |
|---|---|
| Hot Top Volcano | car `0x13C5` = hover `0x13C6` |
| Everfrost Peak | car `0x13C8` = plane `0x13CA` |
| Walrus Cove | plane `0x13CD` = car `0x13CB` |
| Snowball Valley | plane `0x13D0` = car `0x13CE` |
| Whale Bay | car `0x13D4`, plane `0x13D6` = hover `0x13D5` |
| Pirate Lagoon | car `0x13D7`, plane `0x13D9` = hover `0x13D8` |
| Crescent Island | plane `0x13DC` = car `0x13DA` |
| Boulder Canyon | car `0x13E0`, plane `0x13E2` = hover `0x13E1` |
| Greenwood Village | plane `0x13E5` = car `0x13E3` |
| Haunted Woods | plane `0x13EB` = car `0x13E9` |
| Darkmoon Caverns | plane `0x13F1` = car `0x13EF` |
| Strangled Shrine | car `0x1401` = hover `0x1402` |

The asset IDs run car, hover, plane per course, except Meandering Mount
(`0x13FB` car, `0x13FC` plane, `0x13FD` hover). The Ancient Lake car
ghost is the odd one out at `0x10C8`, right before the ten unused
recordings below. T.T.'s times (car / hover / plane):

| track | scene | car `+0x1A` | hover `+0x1E` | plane `+0x1C` |
|---|---|---|---|---|
| 0 | `0x15` Ancient Lake | `0x10C8` 1:14.30 | `0x13BD` 1:21.97 | `0x13BE` 1:09.47 |
| 1 | `0x16` Fossil Canyon | `0x13BF` 1:48.80 | `0x13C0` 2:06.93 | `0x13C1` 1:43.03 |
| 2 | `0x17` Jungle Falls | `0x13C2` 1:20.67 | `0x13C3` 1:32.17 | `0x13C4` 1:17.43 |
| 3 | `0x18` Hot Top Volcano | (copy) | `0x13C6` 2:11.70 | `0x13C7` 1:45.50 |
| 4 | `0x19` Everfrost Peak | (copy) | `0x13C9` 2:13.47 | `0x13CA` 1:51.43 |
| 5 | `0x1A` Walrus Cove | `0x13CB` 2:21.70 | `0x13CC` 2:43.50 | (copy) |
| 6 | `0x1B` Snowball Valley | `0x13CE` 1:10.83 | `0x13CF` 1:25.80 | (copy) |
| 7 | `0x1C` Frosty Village | `0x13D1` 2:03.30 | `0x13D2` 2:33.10 | `0x13D3` 1:56.52 |
| 8 | `0x1D` Whale Bay | (copy) | `0x13D5` 1:33.57 | (copy) |
| 9 | `0x1F` Crescent Island | `0x13DA` 1:49.53 | `0x13DB` 2:09.23 | (copy) |
| 10 | `0x1E` Pirate Lagoon | (copy) | `0x13D8` 1:28.03 | (copy) |
| 11 | `0x20` Treasure Caves | `0x13DD` 1:17.77 | `0x13DE` 1:27.53 | `0x13DF` 1:14.80 |
| 12 | `0x23` Windmill Plains | `0x13E6` 2:31.55 | `0x13E7` 2:54.80 | `0x13E8` 2:31.07 |
| 13 | `0x22` Greenwood Village | `0x13E3` 1:54.60 | `0x13E4` 2:19.97 | (copy) |
| 14 | `0x21` Boulder Canyon | (copy) | `0x13E1` 2:11.40 | (copy) |
| 15 | `0x24` Haunted Woods | `0x13E9` 1:18.60 | `0x13EA` 1:34.60 | (copy) |
| 16 | `0x25` Spacedust Alley | `0x13EC` 2:26.05 | `0x13ED` 2:47.00 | `0x13EE` 2:17.33 |
| 17 | `0x26` Darkmoon Caverns | `0x13EF` 2:24.87 | `0x13F0` 2:55.67 | (copy) |
| 18 | `0x27` Spaceport Alpha | `0x13F2` 2:14.77 | `0x13F3` 2:37.27 | `0x13F4` 2:06.97 |
| 19 | `0x28` Star City | `0x13F5` 2:13.97 | `0x13F6` 2:42.13 | `0x13F7` 2:07.70 |
| 20 | `0xC0` Thunder Cove | `0x13F8` 2:40.33 | `0x13F9` 3:03.58 | `0x13FA` 2:24.37 |
| 21 | `0xC1` Meandering Mount | `0x13FB` 2:07.87 | `0x13FD` 2:25.70 | `0x13FC` 1:57.47 |
| 22 | `0xC2` Splashdown Pass | `0x13FE` 2:11.10 | `0x13FF` 2:43.23 | `0x1400` 2:11.83 |
| 23 | `0xC3` Strangled Shrine | (copy) | `0x1402` 2:11.13 | `0x1403` 1:36.40 |

The section on `docs/formats.md` line 155 should change: `+0x04` is the
character (10 = T.T.), not a constant. `+0x0C` is the start-boost scale,
not a smaller time. `+0x14` is the control scheme, not a lap count.

### Unused older ghost recordings `0x10C9`, `0x10CA`, `0x1110`-`0x1117`

Ten type-`0x00` assets, each 3,608 bytes when unpacked. All are stored
RLE-compressed (flags `0x8004`). No manifest lists them. No code or data
names their IDs either: the `0x1110`/`0x1114` constants in ov05 are
struct offsets inside `DWCi_Netcheck_*` (Nintendo Wi-Fi library), not
asset IDs. No scene definition names them.

| offset | type | meaning |
|---|---|---|
| `+0x00` | u32 | never read (no code can load these assets, see below); 2,145-3,469. Not the stream length or twice it, not the decoded length at any fixed rate (ratio 0.74-1.6), not a lap time (ratio 0.75-2.0 to the steering period at two ticks per entry), and not the number of runs or frames with any key pattern |
| `+0x04` | u32 | never read; 3 in all ten |
| `+0x08` | 3,600 bytes | input stream, zero-padded (3,600 = 3 x the retail 1,200-byte buffer) |

The stream uses the **same 7-bit key packing** as the retail ghosts: the
values seen are `0x00 0x04 0x08 0x10 0x11 0x12 0x14 0x15 0x16 0x18 0x19
0x1A 0x30 0x38 0x50 0x51 0x54 0x55 0x58 0x59 0x5A 0x78`. They never
combine left+right or up+down, and the "accelerate" bit 4 is held most
of the time. The run coding is older and simpler:

- pairs are **`(count, value)`**, with the count first;
- there is no bit-7 single-frame form (no byte has bit 7 set, and
  single frames are stored as `(1, value)`);
- counts are 1-147, with no zero counts;
- no two neighbour runs share a value;
- the first run is always value 0, for 10-40 frames.

Checks (all ten):

- The streams use 584-1,028 bytes and decode to 2,377-4,709 entries,
  which is about 79-157 s at one entry per two ticks, like the retail
  ghosts.
- The steering signal autocorrelates at about one third of the run
  length in all ten. The retail ghosts show the same, so these look
  like complete 3-lap races.
- There is no track, vehicle, character or name field, and the inputs do
  not tell the course. A dynamic-time-warping match of the steering signal
  (right minus left per entry, smoothed over 20 entries, leading idle run
  removed) puts the right course first for 39 of the 54 retail T.T.
  ghosts that have another vehicle's ghost on the same course, but the
  best right-course and best wrong-course distances overlap (0.048-0.095
  against 0.050-0.096). The ten older streams score 0.064-0.083 against
  their best retail match, with five other courses within 0.01, and no
  clearer with the steering mirrored. So no course can be named. They
  also hold R (bit 6) in 12-33% of their entries, the retail ghosts in at
  most 11%.

**Can retail code read them? No.**

1. Nothing can load them. `Asset_Get` only finds assets of loaded
   manifests, `ALWAYS_LOADED`, or the runtime cache (`0x1118`,
   `0x111B`-`0x111F` and the like), and none of the ten is in any of
   these.
2. Even if a scene definition named one, the playback path would
   misread it:
   - it reads a fixed 0x4C-byte header (track, character, start boost,
     time, control scheme and name would come out of the old stream);
   - it starts the stream at `+0x4C`, partway into the old stream;
   - `KeyRecorder_Play` reads `(value, count)` pairs, the reverse of
     the old order.

They are an earlier ghost format that was left in the archive. Turning
one into a retail record should only take a 0x4C-byte header and
swapping each pair. `Play` accepts plain `(value, 1)` pairs, and every
old stream fits in 1,200 bytes. This conversion is untested.

### Cutscene animations (type `0x00` "cutscene set") -- documented

Every in-engine cutscene shot is one of these assets: a baked node
animation (camera plus every animated model's skeleton) together with
the list of models it drives. 61 assets in USA, byte-identical in EUR:
the 57 already classified as "cutscene set" plus four that
`classify()` puts under "other" because their rate field is not 20:
`0x0D1A` (intro) and `0x1196` (credits; byte-identical to `0x0D1A`) at
60, and `0x0F5A`/`0x0F7F` (final cutscene) at 30.

Code (USA addresses): the cutscene scene base class (ov04) plays a list of
these assets one after the other. Each cutscene's `Cut<Name>_Run` calls
`CutsceneScene_UpdateInput(scene, ids, count, &index)` (`0x020E29F4`)
with a table of u32 asset IDs in ov04 (`0x020E7494`..`0x020E78DC`). For
each shot it gets the asset with `Asset_Get`, builds a `CutAnimation`
(`CutAnimation_Ctor` `0x02019C2C`, 0x94-byte object), sets its speed
(`CutAnimation_ScaleSpeed`, `Cutscene_GetAssetScale` = 2.0 for `0x0F5A`,
else 1.0) and starts a worker thread (`CutsceneScene_DecodeThread` ->
`CutAnimation_DecodeLoop`) that unpacks key-frame chunks ahead of
playback. `CutsceneScene_Update` calls `CutAnimation_Update`
(`0x02019F14`) and hands the camera (`CutAnimation_GetCamera`) to the
world view. When `CutAnimation_GetFramesLeft` drops below 15 the scene
starts its fade-out, then the next shot starts. Accessors:
`CutAnimData_GetPropRecord` (`0x0201A830`), `..._GetModelRecord`
(`0x0201A83C`), `..._GetNodeParents` (`0x0201A848`), `..._GetChunk`
(`0x0201A850`); decoding `CutAnimation_DecodeChunk` (`0x0201A350`),
`CutAnimation_ReadFrame` (`0x0201A224`).

#### Header (0x20 bytes)

| offset | type | meaning |
|---|---|---|
| `+0x00` | s16 | number of animated models (8-byte records) |
| `+0x02` | s16 | key-frame rate: 20 (57 assets), 30 (`0x0F5A`, `0x0F7F`), 60 (`0x0D1A`, `0x1196`). The playhead advances by `rate/60` frames per `CutAnimation_Update` (x2 for `0x0F5A`), and `GetFramesLeft` = `(frames - frame) * 30 / rate`. `CutsceneScene_Update` (the only caller of `CutAnimation_Update`) runs once every two VBlanks (about 29.9 Hz, dropping to 15 Hz when a frame overruns, with no catch-up). So the playhead moves `rate/2` key frames per second (`0x0F5A`: 30), a shot lasts `2 * frames / rate` seconds, and `GetFramesLeft` counts 1/15 s (1/30 s for `0x0F5A`) |
| `+0x04` | s16 | frame count (20..666) |
| `+0x06` | s16 | node count (2..222): the camera plus every animated model's skeleton |
| `+0x08` | s16 | number of static models (52-byte records), 0..3 |
| `+0x0A` | s16 | camera node index (0 in 53 assets; 1, 6, 12, 29 in the others) |
| `+0x0C` | s16 | frames per chunk: 16 or 32 |
| `+0x0E` | u16 | always `0xCCCC` (MSVC debug fill for uninitialised memory, as in type `0x17`); never read |
| `+0x10` | u32 | offset of the animated-model records (always `0x20`) |
| `+0x14` | u32 | offset of the static-model records (= `0x20 + 8 * count`) |
| `+0x18` | u32 | offset of the key-frame chunks (= previous + `52 * count`) |
| `+0x1C` | u32 | offset of the node parent table (right after the last chunk) |

(An earlier description, `u16 n, u16 0x14, u16, u16, u32 1`, covered
`+0x00`-`+0x0B`: the model count, rate, frame count and node count, then
the static-model count and camera node as one `u32 1`.)

#### Animated-model records (8 bytes each, at `+0x10`)

| offset | type | meaning |
|---|---|---|
| `+0x00` | u32 | model asset ID (type `0x18`) |
| `+0x04` | s16 | number of nodes the model uses = the model's skeleton node count, or 1 for a rigid model |
| `+0x06` | s16 | first node index. The model's nodes are `first .. first+count-1` |

`Cutscene_CreateProp` (`0x0205D7D4`) makes a `ModelProp` for each record.
`ModelProp_Draw` asks `CutAnimation_GetPropNode` for the matrix of node
`+0x06` and draws the model skinned with the matrices that start there.
Special cases chosen by asset ID: `0x10A1` in scenes `0xB2`/`0xB8` ->
`CutBlinkProp` (drawn every other frame); `0x116B` -> `CutAnimProp`
(texture animation at a fixed rate); `0xF54` in scene `0xB1` ->
`CutBlinkProp2`.

#### Static-model records (52 bytes each, at `+0x14`)

| offset | type | meaning |
|---|---|---|
| `+0x00` | u32 | model asset ID (type `0x18`) |
| `+0x04` | fx32[4][3] | placement matrix: 3x3 rotation (rows of length 1.0 in all 70 records), then the translation at `+0x28` |

`CutAnimation_Ctor` multiplies the matrix by the root matrix and calls
`Cutscene_CreateActor` (`0x0205D750`):
- **`0x0E28`**: a tiny model, used as a marker. It becomes a
  `CutActorBase`, which does nothing (no model is drawn).
- **`0x0E29`**: a tiny model, used as a marker. When a track world is
  loaded (`0x027E0BEC`->`+4`) it becomes a `CutActor`: it spawns the
  player's own vehicle (`Racer_GetObjectType`, `PlayerInfo_CopyVehicleLook`)
  at the marker's translation, snapped to the ground, with its heading
  taken from the type-`0x24` placement `0x29A` and a few per-scene
  adjustments. Without a world the marker is drawn as an ordinary model.
- **Any other ID**: a `CutModel` (`0x0201A68C`), drawn at the fixed
  matrix.

These records are scenery, not the cast. The characters are the animated models.

#### Node parent table (at `+0x1C`)

`s16 parent[node count]`, -1 = root, then zero padding to 4 bytes (the
asset ends 0 or 2 bytes later). In all 61 assets every parent has a lower
index, the first node of each animated model and the camera node are
roots, and every other node's parent lies inside its own model's range.

#### Key-frame chunks (the "packed data block", at `+0x18`)

`ceil(frames / frames_per_chunk)` blocks, back to back, each
`u32 size` + `size` bytes, where `size` is the compressed stream padded to 4
bytes (`GetChunk` steps by `((size >> 2) + 1) * 4`). The last chunk holds
`frames % frames_per_chunk` frames (never 0 in the data; the code would
get 0 if it were). Decoding one chunk of `n` frames (`DecodeChunk`):

1. `SVC_UncompressLZ8`: the chunk is a BIOS LZ77 stream (`0x10` header).
   Its output is a BIOS RLE stream (`0x30` header).
2. `SVC_UncompressRL8` gives exactly `nodes * n * 36` bytes = `nodes * n * 9`
   32-bit words.
3. Every **even-indexed** word (0, 2, 4, ... counted from the start of the
   chunk) is stored big-endian and is byte-swapped. Odd words are already
   little-endian.
4. The words are planar: for each node, for each of the 9 components, `n`
   values (one per frame). The code transposes them to
   `[frame][node][9]`.
5. Frame 0 of each chunk holds absolute values. Every later frame holds
   deltas that are added to the previous frame (`ReadFrame`).

The 9 components of a node key (36 bytes, the same layout as the
decoded frames of type-`0x2E` clips):

| offset | type | meaning |
|---|---|---|
| `+0x00` | fx32[3] | translation |
| `+0x0C` | s32[3] | rotation x, y, z: 20-bit angles (`0x100000` = 360 degrees, interpolated with `Math_LerpAngle`, so values outside +-`0x80000` simply wrap) |
| `+0x18` | fx32[3] | scale (`0x1000` = 1.0) |

`CutAnimation_Update` reads frames `f` and `f+1` (the integer part of the
fx32 playhead `+0x54`) and interpolates with the playhead's fraction
(`VEC_Lerp` for translation and scale, `Math_LerpAngle` for rotation). It
builds each node's matrix with `Mtx_FromSRT(scale, rotation, translation,
order 0)` and multiplies it by the parent's matrix (`MTX_Concat43(node,
parent)`), then by the root matrix. For the **camera node** the scale is
ignored: its translation is the eye position, and the view matrix is
`Mtx_FromRotationPreTranslate(-rotation, -translation, order 1)`. The
root matrix is identity, except that cutscenes set in a track
(`CutsceneScene_LoadWorld`) use the inverse view of the placed camera
`0x29A`, turned 180 degrees about Y. So those shots are authored relative
to that marker. A loop flag (CutAnimation `+0x50` bit 1, from scene byte
`+0x498`) makes the playhead wrap at the frame count.

Playback memory: three ring slots of `nodes * frames_per_chunk * 36`
bytes, plus one scratch buffer of that size + 8 for the LZ output.

#### Which scene plays which asset

| asset | played by | rate | frames | s | nodes | anim. | static | cam |
|---|---|---|---|---|---|---|---|---|
| `0x0C6D`, `0x0CC3`, `0x0CB6`, `0x0CB7`, `0x0CC2`, `0x0CB0`, `0x0D08`, `0x0D07` | CutStory (8 shots in this order) | 20 | 36-203 | 3.6-20.3 | 27-175 | 2-9 | 1 | 0 |
| `0x0D1A` / `0x1196` (identical) | CutIntro / CutCredits | 60 | 84 | 2.8 | 111 | 42 | 1 | 0 |
| `0x0E07` | **nothing** (only `LEVEL_INTRO_PART2`, an orphan manifest) | 20 | 106 | 10.6 | 38 | 3 | 3 | 0 |
| `0x0E17` | CutWizpigDefeated | 20 | 666 | 66.6 | 194 | 10 | 1 | 0 |
| `0x0E2C` | CutBalloonWin | 20 | 166 | 16.6 | 53 | 3 | 2 | 0 |
| `0x0F5A`, `0x0F7F` | CutFinalCutscene (2 shots) | 30 | 450, 300 | 15.0, 20.0 | 222, 144 | 12, 14 | 1 | 0, 6 |
| `0x0FAE` | CutWizpigendBeforespace | 20 | 266 | 26.6 | 97 | 5 | 0 | 0 |
| `0x0FDB` | CutTajStartgame | 20 | 324 | 32.4 | 64 | 6 | 2 | 12 |
| `0x0FE2`/`0x0FE3`/`0x0FE4`/`0x0FE5` | CutDinokey / Dragonkey / Icekey / Beachkey | 20 | 100 | 10.0 | 5 | 2 | 1 | 0 |
| `0x0FED` | CutDrumstickUnlocked | 20 | 100 | 10.0 | 28 | 1 | 1 | 0 |
| `0x1035` | CutLighthouseLaunch | 20 | 133 | 13.3 | 14 | 2 | 1 | 0 |
| `0x1041`, `0x105D`, `0x105E`, `0x105F` | Tricky/Wally/Bubbler/Smokey boss before race | 20 | 66-73 | 6.6-7.3 | 23-30 | 1 | 1 (`0x0E29`) | 0 |
| `0x1072`-`0x1079` | the 4 bosses' Win / Lose (in that order) | 20 | 66 | 6.6 | 23-30 | 1 | 1 (`0x0E29`) | 0 |
| `0x1087`-`0x108A`, `0x108B`-`0x108E` | CutTtAmuletPart1-4, CutWizpigAmuletPart1-4 | 20 | 20 | 2.0 | 2 | 1 | 1 | 0 or 1 |
| `0x1097` | CutWizpigPrerace | 20 | 100 | 10.0 | 32 | 3 | 2 | 0 |
| `0x10C5`, `0x10D6`, `0x10D7` | CutWizpig2Prerace / Win / Lose | 20 | 66 | 6.6 | 30-39 | 1-3 | 1 | 0 |
| `0x110B` | CutWizpigheadopen | 20 | 50 | 5.0 | 9 | 1 | 2 | 0 |
| `0x1128` | CutPlayerlose | 20 | 56 | 5.6 | 30 | 1 | 3 | 0 |
| `0x12B1` | CutWizpig2defeated | 20 | 61 | 6.1 | 38 | 2 | 1 | 0 |
| `0x12D3`, `0x12D4` | CutWizpig2defeatedpart2 (both), part3 (`0x12D4` only) | 20 | 166, 150 | 16.6, 15.0 | 186, 198 | 8, 13 | 2 | 29, 0 |
| `0x1301`-`0x1304` | CutTrophysign1-4 | 20 | 116 | 11.6 | 10-11 | 9-10 | 1 | 0 |
| `0x133B` | CutWizpigbossLose | 20 | 56 | 5.6 | 30 | 1 | 1 | 0 |
| `0x148F`, `0x1490`, `0x1491`, `0x14FF` | CutTtUnlocked / TajUnlocked / WizpigUnlocked / SilvercoinUnlocked | 20 | 100, 100, 100, 20 | 10.0, 10.0, 10.0, 2.0 | 16, 27, 30, 2 | 1 | 1 | 0 |

Each asset is listed only by the manifest of the level its scene loads
(`config/usa/asset_usage.txt`). The `LEVEL_STORY_PART2`/`PART3`
manifests also list `0x0CC2`/`0x0CC3` and `0x0D07`/`0x0D08`.

#### Checks

Checked with a script against every asset, USA and EUR:
- All 61 parse to their exact size: the offsets chain exactly
  (`+0x14 = 0x20 + 8n`, `+0x18 = +0x14 + 52m`), the chunk walk ends exactly
  at `+0x1C`, and the parent table plus 0/2 bytes of padding ends the asset.
- A structural scan of all type-`0x00` assets finds exactly these 61.
- All 336 chunks are LZ77 (`0x10`) of RLE (`0x30`) and unpack to exactly
  `nodes * n * 36` bytes. Every `size` field is a multiple of 4 and exceeds
  the bytes the LZ decoder consumes by 0-3. The LZ output always fits the
  code's scratch buffer (at most 39% of it).
- After the even-word byte swap, the scale keys of the model nodes are
  exactly `0x1000` throughout in most assets. Without the swap they would
  be garbage, so the swap and the component order are confirmed.
- Camera translation is as smooth across chunk boundaries (absolute key)
  as inside chunks (deltas) in all 61, which confirms the delta scheme.
- Model node ranges never overlap and cover every node except the camera
  node. The animated-model node count equals the model's skeleton node
  count (or 1 for a rigid model) in 277 of 279 records.
- All 349 model references (279 animated, 70 static) point to type-`0x18`
  models (98 distinct), except one (below).

#### Unused and odd content

- **`0x0E07` is an unused shot.** It is listed only by the orphan manifest
  `LEVEL_INTRO_PART2` and is in no `Run` table: 106 frames (10.6 s) with
  animated models `0x0D1F` (3 nodes), `0x04CB` (29) and `0x0F12` (5), and
  static models `0x0DFD`, `0x1037`, `0x0DFC`. It decodes cleanly.
- **Dangling reference:** `0x0E17` (Wizpig defeated) has static model
  `0x0E14`, which is in neither the USA nor the EUR archive.
  `Asset_Get` would return 0, and `CutModel_Ctor` passes it on unchecked.
  Scene `0x93` (`CutWizpigDefeated`, the only scene that plays `0x0E17`) is
  never requested in the retail game, so neither the shot nor the missing
  model is ever loaded. The first Wizpig defeat plays scene `0x95`
  (`BossScene_GetEndCutscene`).
- **Rig mismatch (drawn wrong in the game):** two animated records give 36
  nodes for the 29-node robed Wizpig: `0x0339` in `0x0E17` (Wizpig
  defeated, never played, see above) and `0x10C2` in `0x12B1` (Wizpig 2
  defeated, the only one seen in the game). These shots
  animate a 36-node version of his rig: nodes 0-18 as in the 29-node rig,
  seven extra nodes (19-21 and 25-27 under node 12, 35 under node 34), and
  the 29-node rig's nodes 19-28 at 22-24 and 28-34. Parent table and bone
  offsets are those of the 36-node clips `0x03DD`/`0x03DE` (type `0x2E`,
  never played, see type `0x17` below). Remapped that way, the shots hold
  the model together as well as the native 29-node shots `0x0F5A`/`0x0F7F`
  do (`_pose_fit` 0.076-0.078 and 0.032-0.066 at the first, middle and
  last frame, against 0.072-0.078). The game does not remap:
  `ModelProp_Draw` (`0x0201A614`) takes the matrices from the record's
  first node on (`CutAnimation_GetPropNode`, stored at model instance
  `+0x1C`) and ignores the count, so model nodes 19-28 (97 of 444 vertices
  in `0x0339`, 79 of 451 in `0x10C2`) are drawn on the wrong bones in
  these two shots (0.134-0.141 and 0.054-0.121 as drawn); nodes 29-35 are
  animated but drive nothing.
- The camera node's three "scale" components are never used.
  `CutAnimation_ReadFrame` decodes them and `CutAnimation_Update`
  interpolates them like every node's, but for the camera node it builds
  the view from rotation and translation only, and `CutAnimation_GetCamera`
  hands out only that matrix and the position. (The other users of a
  `CutAnimation`, `CutsceneScene_Update`, `ModelProp_Draw` and
  `CutBalloonWin_Run`, see only matrices or the frame number.) In the data
  x = y = z, constant within each asset: `0x3051E` (48.32) in 33 assets,
  `0x1000` (1.0) in 27 (the eight CutStory shots, the four key shots,
  `0x0FED`, the eight amulet shots, `0x10C5`, `0x12B1`, `0x148F`-`0x1491`,
  `0x14FF`), `0x121C6C` (289.8) in `0x1097`.
- Header `+0x0E` is always `0xCCCC`.
- 1,299 of the 2,812 nodes never move (all deltas 0).
- `0x0D1A` and `0x1196` are byte-identical: the intro and the credits use
  the same animation. Both are Huffman-compressed in the archive
  (flags `0x8001`).
- `classify()` should use a structural test (as below) instead of
  `rate == 20`, so the four 30/60-rate assets leave "other".

### Billboard quads (type `0x00` "graphics block", 47) -- documented

The 47 "graphics blocks" are **not a separate format**: each is a complete
rigid model in the current model layout (the one type `0x18` uses, parsed by
`model()` in `tools/assets.py`), holding exactly one textured quad. The type
code in the asset header plays no part in loading (`Asset_Get`, `0x0200E09C`,
never looks at it), and 77 type-`0x18` assets are quads with byte-for-byte the
same layout (e.g. `0x03B0`, `0x08D5`, the clouds `0x1286`-`0x1293`), so
the converter simply filed these under type 0. The game uses them as
camera-facing sprites in 3D: `BillboardSprite_SetModel` (`0x02011194`) takes
the model, measures the vertex extents (x and y, or x and z when vertex 0 has
a non-zero z) and stores them times 64 as the sprite's width and height,
registers the embedded texture bundle, and looks up the texture through the
first hash of the `+0x24` table (`Model_GetSection24`, `Texture_Find`). Others
are loaded as ordinary models (`ModelObject_LoadModel` `0x0200ECB0`,
`ModelTrigger_LoadModel` `0x0200FC10`).

"Header `0, 1, 1`" is the model header read as u32s: no skeleton, one mesh,
one texture.

| offset | type | value | meaning |
|---|---|---|---|
| `+0x00` | u16 | 0 | 1 for skinned models, 0 for rigid ones (see note below) |
| `+0x02` | u16 | 0 | skeleton node count (rigid) |
| `+0x04` | u16 | 1 | mesh count |
| `+0x08` | u16 | 1 | texture count in the bundle |
| `+0x0C` | u16 | 0 | animated-texture count |
| `+0x0E`..`+0x1B` | | 0 | |
| `+0x1C` | u32 | `0x30` | mesh records |
| `+0x20` | u32 | `0x8C` | texture bundle (type-`0x0C` layout): 1 texture, 0 or 1 palette |
| `+0x24` | u32 | size - 4 | texture-hash table: one u32, the texture's name hash, the last 4 bytes of the asset |
| `+0x28` | u32 | size - 4 | 6-byte-entry table: empty (same offset as `+0x24`) |
| `+0x2C` | u32 | 0 | animated textures: none (`0x0E70`/`0x0E71`: the asset size, also empty) |

Fixed layout of the body: mesh record at `+0x30` (`vertex_count 4,
face_count 2, vertices +0x44 -> 0x74, faces +0x10 -> 0x40, part 0xFFFF,
render flags 1`), the two 26-byte faces at `+0x40`, the four 6-byte vertices
at `+0x74`, the bundle at `+0x8C`. The quad always lies in the XY plane
(z = 0 for all 188 vertices), usually with its bottom edge near y = 0 so the
sprite stands on its position; all vertex colours are white (`0x7FFF`) and
the faces use texture 0 with UVs 0..4096 (in the six weapon balloons and
three other quads the UVs are shifted or inset by 47-140 units).

Textures: 34 x format 4 (256-colour, 512-byte palette), 8 x A3I5 (format 1),
4 x direct colour (format 7, no palette), 1 x A5I3 (format 6); sizes 16x16
to 64x128 / 128x64, and one 16x256. Texture flags are 3 (repeat S/T) except
`0x116D` and `0x140B` (0).

What they are and who loads them (USA addresses, current names):

| assets | picture | loaded by |
|---|---|---|
| `0x0385`, `0x0FC9` | palm trees | `ShakeProp_Init` (`0x020332D8`, hub/course props rubbed with the stylus) via `ModelTrigger_LoadModel` |
| `0x038A`, `0x0391`, `0x0392`, `0x0603` | snowy firs (`0x0392` with lights) | `ShakeProp_Init` |
| `0x038B`, `0x038C`, `0x038D`, `0x038F`, `0x0390` | bush, fir, round leafy trees | `ShakeProp_Init` (`0x038C`, `0x0390` built as `movs`/`lsls` constants) |
| `0x044C`, `0x0476`, `0x0605`, `0x061A` | lamp post, snowman, cactus, blue space tower | `ShakeProp_Init` |
| `0x0387`, `0x047A`, `0x0870`, `0x0895`-`0x0898`, `0x044D`, `0x0475` | palm fronds, smiling ball, smoke puff, four flower clumps, fish, flame | `BillboardProp_Init` (`0x0202E274`): object type `0x2F`->`0x0895`, `0x30`->`0x0897`, `0x31`->`0x0896`, `0x32`->`0x0898`, `0x53`->`0x0870`, `0x5B`->`0x0475`, `0x8B`->`0x047A`, `0x8E`->`0x0387`, `0xBA`->`0x044D` |
| `0x044D`, `0x047C` | two fish | `JumpingFish_LoadTexture` (`0x02022F8C`) |
| `0x0475` | torch flame | `BlowOutTorch_Init` (ov01 `0x020E8F44`) |
| `0x03CD`, `0x03CE`, `0x03CF`, `0x03D0`, `0x0432`, `0x140B` | blue, green, yellow, red, rainbow and "H" weapon balloons | `WeaponBalloon_Init` (`0x020218A8`; `0x140B` on one boss-scene path) |
| `0x060B` | golden balloon | `GoldenBalloon_Init` (`0x02042C34`), `GoldenBalloonReveal_Init` (ov01 `0x020E7214`), `TouchBalloon_Init` (ov00 `0x020F1E58`) |
| `0x0618` | banana in a bubble | `Banana_Init` (`0x0202B3FC`) |
| `0x0DF0` | red balloon | `BattleLifeToken_Init` (ov00 `0x020E9AE0`) |
| `0x0454` | ghost head | `WizpigGhostHead_Init` (ov00 `0x020E7FDC`) |
| `0x0455`, `0x0456` | chain, chain with bell | `HangingBell_Init` (ov00 `0x020E7888`) |
| `0x0E6B` | arrow sign | `TrackItem_Init` (`0x0202FE58`) |
| `0x0E6F` | chequered sign | `TajRaceCheckpoint_Activate` (ov01 `0x020E37D0`) |
| `0x113E` | snowball | `BreakableWall_Init` (ov03 `0x020ED880`) |
| `0x116D` | ice shard | `IceBlock_Init` (ov03 `0x020EE048`) |
| `0x117C` | spark | `WeaponExplosion_Init` (`0x02022ADC`) |
| `0x140D`, `0x1419`, `0x141A` | three clouds | `WishSceneryCluster_Init` (ov00 `0x020F5EEC`), picked from an s16 table at ov00 `0x020F9290` |
| `0x0E70`, `0x0E71` | gold car and gold plane icons | **nothing** (see below) |

Checks: all 47 assets in USA and in EUR parse with `model()` to exactly
their size -- header values as in the table, texture bundle ending exactly at
`+0x24`, the single hash at `+0x24` equal to the texture's name hash, texel
data exactly `width*height*bpp/8`, the palette hash matching the texture's
(none for format 7), every face index inside the 4 vertices. 45 of the 47
have a code loader found (literal or composed constant, or a data table);
those 45 are all in level manifests, and `0x0E70`/`0x0E71` in none.

Unused / odd:

- **`0x0E70` and `0x0E71`** (a gold car, 32x32 direct colour, and a gold
  plane, 32x32 A3I5, on the same 234x234-unit quad) are in no manifest and no
  code. They are the only quads whose `+0x2C` holds the asset size instead of
  0, and `0x0E70` is the only one stored without bit 15 in its asset-header
  flags -- probably exported by a slightly different converter run. They look
  like vehicle-selection or trophy icons that were dropped.
- `BillboardProp_Init` has cases for object types `0x33` and `0x34` that load
  assets **`0x089F` and `0x08A0`, which are not in `assets.bin`** at all;
  the object factory never creates those two types (`Obj02F_Ctor` covers
  `0x2F`-`0x32`, `0x53`, `0x8E`), so the cases are dead.
- Two corrections for the model section, checked against all 411 current-
  layout models (364 type `0x18`/`0x63` + these 47): `+0x00` is not always 1
  -- it is 1 exactly when the model has a skeleton (410 of 411; `0x12F0` has 1
  with 0 nodes); `+0x08` (u16) is the texture count of the embedded bundle
  (all 411; the u16 at `+0x0A` is the number of attach points in the `+0x28`
table, non-zero in 4 models -- see "Type `0x18`").

`classify()` can drop the separate "gfx-block" class and accept type `0x00`
in the model test (`+0x1C == 0x30` plus a plausible mesh count), so the
extractor renders these through the normal model path.

### Fonts (assets `0x005E`, `0x005F`, `0x0060`, `0x0F02`, `0x11F4`) -- documented

Five of the "other" blobs are **glyph sheets**, the pixel data of the game's
bitmap fonts. They have no header: the font descriptions live in the ARM9
binary. `Font_Get(id)` (`0x02015578`) indexes a table of six pointers at
`0x02093DC0` (USA) to 20-byte font records:

| offset | type | meaning |
|---|---|---|
| `+0x00` | ptr | character code table: u16 UTF-16 codes, sorted (`Font_FindGlyph`, `0x02015588`, binary-searches it) |
| `+0x04` | ptr | glyph table, parallel to the codes: `u16 cell, u16 advance` (advance in pixels; a space only moves the pen by it) |
| `+0x08` | u16 | number of codes |
| `+0x0A` | u16 | glyph-sheet asset ID (`TextSprite_DrawGlyph`, `0x020150B8`, `Asset_Get`s it per glyph) |
| `+0x0C` | u16 | palette asset ID (`SpriteList_AddText`, `0x02014274`, loads it with `ObjPalette_LoadMain`) |
| `+0x0E` | u16 | fallback character: `TextLayout_ReplaceMissingChars` (`0x02015ABC`) puts it in place of characters the font lacks |
| `+0x10` | u8 | cell width in pixels |
| `+0x11` | u8 | cell height = line height (`Text_GetHeight`) |
| `+0x12` | u8 | 8x8 tiles per cell (= width/8 * height/8) |
| `+0x13` | u8 | 0 |

The glyph sheet is plain 4bpp 8x8 tile data (32 bytes a tile, low nibble =
left pixel, colour 0 transparent); cell *n* starts at byte
`n * tiles * 32` and its tiles are stored row by row. `TextSprite_DrawGlyph`
ORs each tile into the text sprite's pixel buffer (`TextSprite_BlitGlyphTile`).

| font id | record | sheet | palette | cell | codes | cells | fallback | used by levels |
|---|---|---|---|---|---|---|---|---|
| 0, 1 (same record) | `0x02093D84` | `0x005E` | `0x0062` | 8x8 | 396 | 341 | `?` (U+003F) | `ALWAYS_LOADED` |
| 2 | `0x02093D98` | `0x005F` | `0x0063` | 16x16 | 395 | 329 | `■` U+25A0 | nearly all |
| 3 | `0x02093D70` | `0x0F02` | `0x0F03` | 24x24 | 64 | 37 | space | front end, results |
| 4 | `0x02093DAC` | `0x0060` | `0x0064` | 32x32 | 69 | 42 | `■` | races, battles, bosses, front end |
| 5 | `0x02093D5C` | `0x11F4` | `0x11F5` | 16x16 | 395 | 329 | `■` | character select, front end, track editor, wishes |

Fonts 0/1, 2 and 5 cover ASCII, Latin-1 accents, Œ/œ, punctuation and
symbols (arrows, ★, ♪ ...), hiragana, katakana, full-width punctuation and a
few private-use codes `U+E010`-`U+E0A0` (button icons). Lower case shares the
upper-case cells in every font (all-caps fonts), and accented capitals share
the cells of their lower-case forms. Fonts 3 and 4 are the big title fonts:
A-Z, digits and a little punctuation only. Fonts 2 and 5 have the same
character set with different artwork.

Checks (USA): every sheet is an exact multiple of its cell size (10,912 =
341 x 32; 42,112 = 329 x 128; 10,656 = 37 x 288; 21,504 = 42 x 512); every
code table is sorted; every fallback character is in its own table; every
cell of every sheet is referenced by some code, except as noted below; and
the rendered cells match the code order (A-Z, digits, punctuation).

Odd entries:

- **Font 3 (`0x0F02`) maps the apostrophe to cell 38, but the sheet has only
  37 cells**; its apostrophe is cell 36, which no code references. A `'`
  drawn in this font would read 288 bytes from beyond the end of the sheet.
  This never happens. The call sites that pass font 3 are:
  - `TrackPicker_ShowInfo` (ov02 `0x020E5D5A`), `MpTrackPage_ShowTrack`
    (`0x020EDFE4`) and `MpVehiclePage_Start`. These draw track names from
    the track tables (ov02 `0x020FF4B0`: 24 + 4 + 6 entries, name ID at
    `+0x10`) or a blank `" "`.
  - `ResultsScene_CreateRows`, which passes literal `0x203` (font
    `0x203 & 0xFF` = 3) for world names `0x0EF3`-`0x0EF7` and `0x1043`.

  None of these strings has an apostrophe in any of the five USA text
  tables. No data table holds font 3: the HUD definitions (`0x0209B6D8`)
  use only fonts 0 and 2, name entry uses 5 and 2, and every other call
  site passes 0, 2, 4 or 5. The EUR sheet (62 cells) shows the intended
  layout: `.` 36, `:` 37, `'` 38. The USA sheet drops `.` and `:`, so its
  apostrophe moves to 36 while the table kept 38. Font 4 has the same
  layout with `'` at 40.
- Font 4 maps the space to cell 42, one past its 42 cells -- harmless,
  because spaces are never drawn.
- The code tables of fonts 0/1 (three entries) and 2 and 5 (one each) end
  with code `0xFFFF`, apparently padding.
- EUR: `0x0F02` is larger (17,856 bytes = 62 cells). The EUR font table
  (`data_020955F8`) holds six pointers to 0x1C-byte records: `+0x00` code
  table, `+0x04` glyph table (u16 cell, u16 advance), `+0x08` s32 (not
  traced), `+0x0C` u16 count, `+0x0E` sheet asset, `+0x10` palette asset,
  `+0x12` fallback code, `+0x14`/`+0x15` s8 (not traced), `+0x16`/`+0x17`
  cell width/height, `+0x18` tiles per cell. Font 3 has 111 codes (space,
  `'`, `-`, `.`, digits, `:`, A-Z, a-z and 32 accented letters) over 62
  cells, with the apostrophe at cell 38, so EUR has no overread. As in USA,
  font 4 maps the space to cell 42 of its 42.

### Track-editor cell art (asset `0x0FB5`) -- documented

A headerless **256x10 BGR555 bitmap** (5,120 bytes) holding 16 cells of
16x10 pixels side by side. `TrackCanvas_Init` (`0x0205A008`) keeps a pointer
to it; `TrackCanvas_DrawCell` (`0x0205A0DC`, ARM) draws cell `art` of the
track editor's hexagonal grid (`TrackCanvas_CellToPixel`: x = col*16, +8 on
odd rows; y = row*5) into the canvas bitmap: only pixels equal to `0x83FF`
are painted, in the row's colour (from palette asset `0x0FA1`) with bit 15
set; with alpha below 1.0 the colour is blended (`Color_Blend555`) with the
pixel at the same place in **cell 15**. Pixels `0x001F` lie outside the hex.

Cells 0-14 are a hexagon with one road shape each (the `0x83FF` pixels: the
road pieces linking the hex edges), cell 15 is the bare shaded hexagon used
only as the blend partner. `TrackLayout_MakeThumbnail` (ov02 `0x020F6DDC`)
draws a whole course this way for the saved-track thumbnails. Pixel census:
896 x `0x001F`, 476 x `0x83FF`, the rest five shades of the hex body.
Loaded by `Front_end_car`, the track editor, the wish menus and the wish races.

### Other former "other" entries

- **`0x0D1A`/`0x1196`, `0x0F5A`, `0x0F7F`**: cutscene animations, now
  documented in "Cutscene animations" (independent check here: all four parse
  to their exact size with that header; `CutIntro_Run` `0x020E3724` and
  `CutCredits_Run` `0x020E6248` each play a one-entry list, `[0x0D1A]` /
  `[0x1196]`, through `CutsceneScene_UpdateInput`; `CutFinalCutscene_Run`
  `0x020E3FB4` plays `[0x0F5A, 0x0F7F]`; `Cutscene_GetAssetScale`
  `0x020E2550` doubles the playback speed of `0x0F5A` only).
- **`0x10C9`-`0x1117`**: older ghost recordings, documented in "Unused older
  ghost recordings".
- **`0x084C`**: an **8bpp tile set** (`u32 5` + 5 x 64 bytes; `classify()`
  now files it as such): tile 0 empty, tile 1 a diagonal corner, tile 2 a top
  edge, tile 3 a left edge, tile 4 solid, using only colours 0-2. With
  `0x084A` (10 metatiles, 32-byte form, using h/v-flipped copies of those
  tiles) and `0x084B` (8x6 tilemap) it forms a full screen with one large
  rounded panel. All three are listed by every hub manifest, `Taj_tent` and
  `LEVEL_DWC_TEST`, but **no code or data in ARM9 or any overlay references
  `0x084A`, `0x084B` or `0x084C`** (no literal, composed constant or table
  entry; the BG table does not list them), so the panel looks like a dropped
  hub sub-screen background. Nothing pairs a palette with it either, so
  which palette it was drawn with cannot be determined (the 512-byte
  palette right after it, `0x084D`, is loaded only by front-end manifests).
- **`0x08D8`**: the headerless 512-byte banner-icon bitmap (see
  "`game/2264.bin`"); `Assets.get()` misreads its first 8 bytes as a header,
  so `classify()` should special-case `0x08D8`/`0x08D9`.

After this, no type-`0x00` asset remains unidentified.

Type `0x0C` -- **texture bundle** (confirmed from code and data). Parsed
by `TextureBundle_Register` (`0x02016900`), which registers every texture
(`Texture_Register`, a hash table at `0x020ADDE0` with room for 270) and
palette (`Palette_Register`); code then selects textures by name hash
(e.g. `0xB9CFDB6F` in asset `0x07B1`). Layout (`tools/assets.py`,
`texture_bundle()`):

```
u16 ntex, u16 npal
ntex x { u32 name_hash; u32 palette_hash; u16 format; u16 flags;
         u16 zero; u16 size16; u16 width; u16 height; }
       followed by size16*16 bytes of texels unless flags & 0x4000, 4-aligned
npal x { u32 hash; u16 size; u16 scope; } followed by size bytes of
       colours (BGR555, bit 15 unused), 4-aligned
```

`format` is the DS hardware texture format (1 A3I5, 2 4-colour,
3 16-colour, 4 256-colour, 5 4x4-compressed, 6 A5I3, 7 direct). Check:
all 26 USA bundles (377 textures, 48 palettes) parse to their exact size,
every texel block is exactly `width*height*bpp/8`, and palette sizes are
exactly what the formats need (512 bytes for 256 colours, 64 for A3I5's
32, 32 for 16 colours, 16 for A5I3's 8). Texture name hashes never occur
inside other assets, so bundles hold textures that code asks for by name.

Type `0x17` -- **dead skeletal animation clips** (46 assets, USA and EUR;
none loadable by a live level). The payload is byte-for-byte the type-`0x2E`
clip layout (same header, parent table, codec-2 bitstream and three
codebooks). It differs only in three header fields that the writer left
uninitialised: they hold `0xCC` bytes, the fill pattern of Microsoft's
debug C runtime. Every clip belongs to a playable or hub character, and
almost all of them sit in the same ID runs as that character's live
character-select clips. They look like extra select-screen and hub
animations that were exported once, never re-exported in the clean
`0x2E` form, and left out of every manifest.

**No code handles type `0x17`.** In fact no code reads the asset-type
halfword (`+0x02` of the 8-byte entry header) of any asset:
`AssetSet_ReadAll` (`0x0200DB0C`) reads only the unpacked size,
`AssetSet_Decompress` (`0x0200DC6C`) only the compression flags and the
size, and `AssetSet_Find` (`0x0200DDA8`) / `Asset_Get` (`0x0200E09C`) return
a pointer past the header. So "type `0x17`" is a build-tool tag, not
something the game dispatches on. None of the 46 IDs is declared by
`AssetDeps_Add`, and none is in the `Character_GetInfo` table (below). The
`id-in-code` notes in `config/usa/asset_usage.txt` for 21 of them are
coincidences. Spot-checked in context, they are struct offsets
(`0x5E4`, `0x5DC`), jump-table entries, GameSpy/MSL constants in ov05,
`BitReader`/track-editor offsets in ov00 (`0x90C`, `0x5E0`), a sound
distance value in `HovercraftRacer_UpdateEngineSound` (`0x4A9`) and an `FX_Mul`
factor (`0xF5C`). None is passed to an asset or animation call.

Counts: 46 clips, 1,192 frames in all (5-121 per clip), 126,008 bytes
stored, 149,708 unpacked. 31 are stored raw, 13 LZ77 and 2 Huffman (all
275 `0x2E` clips are raw). `0x04BE`, `0x04C3`, `0x04C4` and `0x04C5` are
listed only by the unused manifests `ROBTESTLEVEL`, `ALL_TRACKS_1` and
`ALL_TRACKS_2`; the other 42 are in no manifest. EUR has the same 46 IDs
with byte-identical payloads.

#### Header (same layout as type `0x2E`)

| offset | type | type `0x2E` | type `0x17` |
|---|---|---|---|
| `+0x00` | u32 | `2` | **`0xCCCCCCCA`**: only the low 3 bits (codec = 2) were written, and the rest is `0xCC` fill. Bit 15 is therefore set, which `Anim_DecodeFrame` reads as "no scale track" |
| `+0x04` | u32 | 0 or `0x89` | 0 (34) or `0x89` (12); see note |
| `+0x08` | fx32 | length in seconds | same |
| `+0x0C`, `+0x14` | u32 | node count (equal) | same (13-36) |
| `+0x10` | u32 | `0x44`, parent table offset | same |
| `+0x18` | u32 | 0 | **`0xCCCCCCCC`** (never written) |
| `+0x1C` | u32 | frame count | same |
| `+0x20` | u32 | `4 + nodes x 36` | same |
| `+0x24` | u32 | bitstream offset = `0x44 + 2 x nodes`, rounded up to 4 | same |
| `+0x28` | u16 | bits per frame = `nodes x (ia + ib + ic)` | same |
| `+0x2A`..`+0x34` | 6 x u16 | codebook widths / index widths (A, B, C) | same |
| `+0x36` | u16 | 0 (padding) | **`0xCCCC`** (never written) |
| `+0x38`, `+0x3C`, `+0x40` | u32 | offsets of codebooks A, B, C, relative to the bitstream | same |
| `+0x44` | u16[nodes] | parent table, `0xFFFF` = root | same |

Everything after the header is as in type `0x2E`: codec 2, frame *f* at
bit `f x bpf`, per node an A index (translation), a B index (rotation) and
a C index (scale, 0 = identity). The codebooks are packed signed
three-component vectors.

**Notes on the header**

- The `0xCC` bytes are **only** these 9 header bytes (`+0x01..+0x03`,
  `+0x18..+0x1B`, `+0x36..+0x37`) in all 46 clips: 414 of the 715 `0xCC`
  bytes in the type. The other 301 are ordinary data values (type `0x2E` has
  1,066 such bytes as well). All real padding is zero, as in `0x2E`: after
  an odd-length parent table, after the bitstream and after each codebook.
  The earlier description "data padded with `0xCC`" overstated this.
- **The engine would mis-decode these clips as stored.** `Anim_DecodeFrame`
  (`0x01FF8000`) takes bit 15 of the `+0x00` halfword as "no scale index in
  the stream". Every `0x17` clip still has scale indices: `ic` is 1-3 in all
  46, and bits per frame includes them. So after the first node of each frame,
  every index would be read from the wrong bit position. Masking `+0x00` to
  its low 3 bits makes all 46 decode cleanly (checks below).
- `+0x04` is never read (checked: `Anim_DecodeFrame` reads `+0x00`,
  `+0x0C` and `+0x24`-`+0x40`, `Anim_SamplePose` the frame size `+0x20`
  and frame count `+0x1C`, `AnimPlayer_Play` `+0x0C`, `AnimTrack_SetClip`
  `+0x1C`, `AnimClip_GetParentTable` `+0x10`; none of the 90 functions
  that start clips dereferences a clip). In the data it is `0x89` exactly
  when the length field is `round((frames + 1) / 60 x 4096)` instead of
  the usual `round((frames - 1) / 60 x 4096)`, else 0: all 46 `0x17` clips
  (12 x `0x89`) and all 275 `0x2E` clips (9 x `0x89`).
- For the 15 compressed `0x17` entries, the decompressed payload is 1-3
  bytes shorter than the entry header's unpacked size, which is rounded up
  to 4. The compressor was given the unpadded clip. No `0x2E` entry shows
  this, because all of them are stored raw.
- Corrections for the `0x2E` section, found while checking: `+0x20` is not
  always `0x418`. It is `4 + nodes x 36` in every clip, 36 nodes giving
  `0x514`, so 29 is not an engine maximum. In `Anim_DecodeFrame`, `+0x20` is
  also the frame stride of the uncompressed codec 0 (frame pointer =
  clip + `[+0x24]` + frame x `[+0x20]`). Codec 1 reads three plain bit-packed
  vectors per node with widths `+0x2A`, `+0x2C`, `+0x2E`. No asset uses codecs 0
  or 1. In `tools/assets.py` `animation()`, the local names `rot`/`tr` are
  swapped relative to the docs; the docs are right. Codebook A values
  are constant per skeleton and mirror left/right (e.g. `(807, -293, 0)` /
  `(-807, -293, 0)`), so they are bone offsets.

#### Checks

With `+0x00` masked to 2, all 46 clips pass the same checks as the 275
`0x2E` clips. Run with the same script, all 275 `0x2E` clips pass as well:

- node count at `+0x0C` = `+0x14`
- parent table at `0x44`
- `+0x20` = `4 + 36 x nodes`
- `+0x24` = the end of the parent table rounded to 4
- bits per frame = `nodes x (ia + ib + ic)`
- the bitstream ends exactly where codebook A starts (rounded to 4)
- codebook A ends exactly at B and B exactly at C (rounded to 4)
- codebook C ends at the entry's unpacked size
- every index of every frame lies inside its codebook
- every parent index is smaller than its node's own index

`tools/assets.py` `animation()` decodes all of them once the mode word is
masked.

#### Which character each clip belongs to

The live character-select table `Character_GetInfo` (`0x02098D04`,
`0x34` bytes per character 1-12) has `+0x00` model, `+0x02` idle clip
(played by `SelectCharacterModel_LoadModel`), `+0x04` select clip
(`SelectCharacterModel_PlaySelectAnim`) and `+0x06` a third clip (read by
`MpCharacterPage_Update`). Characters were matched three ways:

1. **Parent table**: identical to the character's live `0x2E` clips.
2. **Bone offsets**: frame-0 codebook-A translations equal the live clips'
   for nearly every node (all of them in most clips). The few differences
   are translation-animated nodes.
3. **Model fit**: the `_pose_fit` test of `tools/extract_assets.py` (mean
   cross-node edge length divided by the bounding-box diagonal). Frame 0 of
   every clip holds its character's model together as tightly as that
   character's live clips do: 0.07-0.11, against 0.18-0.26 for the other
   model with the same node count. For example, Bumper's clips score 0.11 on
   Bumper `0x04CA` and 0.18-0.20 on Timber `0x05EB`, and Timber's clips do
   the reverse.

| character (live model; live select clips) | nodes | type-`0x17` clips (frames) |
|---|---|---|
| Bumper (`0x04CA`; `0x04A4`, `0x04A3`, `0x04A6`) | 23 | `0x04A2` (27), `0x04A5` (121), `0x04A7` (61), `0x04A8` (61) |
| Diddy (`0x04CB`; `0x04AB`, `0x04AA`, `0x04AD`) | 29 | `0x04A9` (21), `0x04AC` (121), `0x04AE` (61), `0x04AF` (61) |
| Tiptup (`0x04CC`; `0x04B2`, `0x04B1`, `0x04B4`) | 13 | `0x04B0` (25), `0x04B3` (121), `0x04B5` (41), `0x04B6` (61) |
| Drumstick (`0x1429`, also `0x05CC`; `0x05CF`, `0x05CE`, `0x05D1`) | 27 | `0x05CD` (5), `0x05D0` (13), `0x05D2` (7), `0x05D3` (9) |
| Krunch (`0x05D4`; `0x05D8`, `0x05D7`, `0x05DA`) | 20 | `0x05D6` (5), `0x05D9` (15), `0x05DB` (7), `0x05DC` (9) |
| Pipsy (`0x05D5`; `0x05DF`, `0x05DE`, `0x05E1`) | 18 | `0x05DD` (5), `0x05E0` (13), `0x05E2` (5), `0x05E3` (9) |
| Timber (`0x05EB`; `0x05E6`, `0x05E5`, `0x05E8`) | 23 | `0x05E4` (5), `0x05E7` (9), `0x05E9` (7), `0x05EA` (9) |
| T.T. (`0x05EC`; `0x05EF`, `0x05EE`, `0x05F1`; hub clip `0x05F3`) | 15 | `0x04C5` (9), `0x05ED` (5), `0x05F0` (9), `0x05F2` (7) |
| Dixie (`0x12A6`, also `0x05F5`; `0x064F`, `0x05F6`, `0x0651`) | 22 | `0x0650` (9), `0x0652` (7), `0x0653` (9), `0x090C` (5) |
| Tiny (`0x05F4`; `0x05F9`, `0x05F8`, `0x06E4`) | 24 | `0x0657` (9), `0x06E2` (9), `0x06E3` (7), `0x090D` (5) |
| Taj (`0xF20` select, `0x032A` hub, `0x0E15` cutscenes; hub clips `0x04BC`-`0x04C0`, `0x083A`, `0x0BB3`; select `0x0F56`, `0x0F57`) | 26 | `0x04BE` (121), `0x0E21` (31), `0x0E27` (21) |
| T.T. (`0x05EC`), an earlier rig with one extra bone | 16 | `0x04C3` (5), `0x04C4` (5) |
| robed Wizpig (`0x0339`, `0x10C2`), 36-node rig | 36 | `0x0F5C` (5) |

Ten of the twelve racers (all except Taj and Wizpig) have exactly four
dead clips beside their three live select clips. The ID runs interleave
the two types: for example, Bumper is `0x04A2` dead, `0x04A3`/`0x04A4` live,
`0x04A5` dead, `0x04A6` live, `0x04A7`/`0x04A8` dead. So each character
once had about seven select-screen animations, of which three shipped.
For Bumper, Diddy and Tiptup (the first run, `0x04A2`-`0x04B6`) the dead
clips are long: 21-121 frames, up to 2 s, and each has a 121-frame clip.
For the later characters they are short 5-15-frame clips, matching the
short live ones (5-9 frames).

Odd cases:

- **`0x04C5` duplicates live `0x05EF`** (T.T.'s idle clip). Both are 9 frames
  with identical decoded poses for every node and frame, but the bytes
  differ, with other codebook widths and order: the same animation exported
  twice. `0x04C5` is the one in the test manifests, next to Taj's hub clip
  `0x04BE`.
- **`0x04C3`, `0x04C4`** use T.T.'s skeleton with one node inserted. Their
  parent table is T.T.'s 15-node table with an extra node 13 whose parent is
  node 9, and all other bone offsets equal T.T.'s. With node 13 removed,
  they fit T.T.'s model `0x05EC` (also `0x0333`, `0x0F80`) at 0.090/0.091,
  as well as the live `0x05EF` does (0.088). No 16-node model in the archive
  has this rig, and the six live 16-node models (boss-race cast) score
  0.20-0.23. So these are T.T. clips for an earlier rig with one extra bone
  (node 13, a third child of node 9); what that bone moved cannot be told,
  because no model with it survives. Neither clip would play correctly on
  the shipped 15-node model.
- **`0x0F5C`** (36 nodes) is robed Wizpig's 36-node rig (the one of the
  cutscene "rig mismatch") with nodes 12-16 in another order: its nodes
  12-16 are nodes 16, 12, 13, 14, 15 of `0x03DD`/`0x03DE`; every other parent
  and bone offset matches, except node 5's offset, which differs slightly.
  Reordered and reduced to the 29-node rig (nodes 0-18, 22-24, 28-34), its
  frame 0 fits robed Wizpig `0x10C2`/`0x0339` at 0.068/0.078, exactly as
  `0x03DD`/`0x03DE` do and as the live race clip `0x03D9` (29 nodes) does
  (0.070/0.077); the other 29-node models (`0x04CB`, `0x0336`, `0x0337`)
  score 0.185 or more. It sits next to Wizpig's select clips
  `0x0F58`/`0x0F59`, which use a 31-node rig. The 36-node `0x2E` clips
  `0x03DD` (21 frames) and `0x03DE` (15) are loaded by `boss_wizpig` and
  the Wizpig cutscene levels, but **no code plays them**: their IDs occur
  only as exclusions in `CutsceneDeps_Collect` (ov04 `0x020E31A0`), and
  `WizpigBoss_*` play `0x03D9`, `0x03DB`, `0x03DC`, `0x11BC`, `0x11C0` and
  `0x11C1`, all 29-node clips.
- `0x0E21`/`0x0E27` (Taj) sit far from the other Taj clips, between world
  `0x0E1E` and models `0x0E28`+. Taj's `0x04BE` sits in the middle of his
  live hub clips `0x04BC`-`0x04C0`, and the test manifests list it, so it was
  probably once a hub animation.
- Dixie's and Tiny's fourth clips, `0x090C` and `0x090D`, are also out of
  their runs (both 5 frames, between unrelated type-`0x00` assets).
In `classify()`, type `0x17` can be reported as "animation clip (dead,
unloadable)". `tools/extract_assets.py` could pair these clips with the
models in the table above, so that they appear in the rigged glTF exports as
the unused select-screen animations.

### Backgrounds

All tilemap backgrounds are listed in a **BG table** in ARM9 (USA
`0x0209BC4C`, EUR `0x0209E540`, 91 records ending with ID `0x5C`; looked
up by `BgTable_Find`, loaded by `BgScreen_Load`): 0x44-byte records

| offset | type | meaning |
|---|---|---|
| `+0x00` | u16 | screen ID |
| `+0x02` | s16 | palette asset (512 bytes: 16 sub-palettes, or 256 colours) |
| `+0x04` | 4 x 16 bytes | BG0..BG3: `u8 flags, u8 priority, s16 metatile set, s16 tile set, s16 tilemap, u32 (often 0x1000), s16, s16`; the priority (0-3) goes to the low two bits of BGxCNT |

Layer flags: bit 0 = used, `0x20` = 8bpp tiles (64-byte tiles, one
256-colour palette), `0x80` = no assets (a layer the code draws at run
time). `BgScreen_CreateLayers` picks the layer class: a plain one, or (tile set
over 825 tiles, or over 512 with `0x20`) a **scrolling** one that keeps a
33x25-tile window in VRAM and streams tiles in as the camera moves
(vtable `0x020931EC`, `ScrollBg_FillRow` and `ScrollBg_FillColumn` fill rows and
columns); that is what the full-course maps use.

The pieces: a tilemap (`u16 W, u16 H`, then `W*H` u16 metatile numbers;
8x6 = one 256x192 screen), a metatile set (4x4 tiles = 32x32 px each, in
the 32-byte or 48-byte form above) and a tile set (`u32 count`, then 32-
or 64-byte tiles). Besides menus, T.T.'s screens and the title, the table
holds the small overview map and the full scrolling map of every course,
hub and boss. `tools/extract_assets.py` renders every layer as
`backgrounds/screenNN_bgL.png`; the few tilemaps the table does not list
get a guessed set.

Screens 1 and 2 and 85 point at assets (`0x036D`-`0x0377`,
`0x03A6`-`0x03A9`, `0x0EF8`-`0x0EFB`) that are no longer in `assets.bin`
(see `unused.md`).

### Sprite cell sets

The 2D graphics drawn with hardware sprites (HUD, menus, title and
logos, the Scratch and Win card...). Parser `sprite_cells()` in
`tools/assets.py`; `tools/extract_assets.py` renders every cell.

| offset | type | meaning |
|---|---|---|
| `+0x00` | u16 | 0 |
| `+0x02` | u8 | number of animations: always 1 (`Sprite_GetVramSize` loops over it) |
| `+0x03` | u8 | colour depth: 0 = 4bpp (16 colours), 1 = 8bpp (256); `Sprite_SetAsset` sets sprite flag `0x20` for 1 |
| `+0x04` | u32 | VRAM to reserve, in 32-byte units (the largest cell) |
| `+0x08` | u32[n] | offset of each animation (`SpriteData_GetAnim` `0x02015564`: `data + [data + 8 + 4i]`); always one entry, `0x0C` |
| `+0x0C` | u8, u8 | animation: frame (cell) count (read as a byte by `Sprite_GetAnimFrameCount`, `Sprite_AdvanceFrame*`), then 0 |
| `+0x0E` | u16 | total pixel data of all frames in 32-byte units (594 of 595 sets; `0x0EFF` says 4 for 8 units); never read (checked: `Sprite_GetVramSize`, `Sprite_Update`, `Sprite_GetAnimFrameCount`, `Sprite_AdvanceFrameClamped`/`Looped`, which read the animation's byte `+0` and its frames via `SpriteAnim_GetFrame`/`SpriteAnim_GetFrameObjs` only). `SpriteData_CreateSingleObj` (`0x02015474`), which builds one-OBJ sprite data at run time, writes `w * h / 64` here and at `+0x04` |
| `+0x10` | 8 bytes x count | per frame (`SpriteAnim_GetFrame` `0x02015570`: anim `+ 4 + 8i`): `u16 data offset, u16 OBJ list offset, u16 OBJ count, u16 data size` (offsets from the animation start `+0x0C`) |

OBJ entry (8 bytes): `s16 dx, s16 dy, u8 size in 32-byte units, u8 shape << 2
| size` (the hardware OAM shape/size codes: square 8..64, wide 16x8..64x32,
tall 8x16..32x64), `u16 0`. **Positions are deltas**: each OBJ is placed
relative to the previous one, the first relative to the cell origin. The
OBJs' pixel data follows one after another in the cell's data block,
8x8 tiles in row-major order (1D mapping); colour 0 is transparent. Of
4,570 OBJs, all but one have a size matching their shape at the set's
colour depth.

The palette is a separate asset: `SpriteList_Add(list, sprite, palette,
screen)` takes its ID (with -1 the u16 at `+0x00` of the sprite data is
used, and that is always 0), and `ObjPalette_LoadMain` / `ObjPalette_LoadSub` load it
into OBJ palette memory. 4bpp sets go with 32-byte (16-colour) palettes,
8bpp sets with 512-byte ones. `tools/sprite_palettes.py` recovers the
pairs that are constants in the code (64 in USA; the palette is usually
the sprite ID plus 1 to 4, but not always the next palette asset) and
the pairs held in data: UI element descriptors (`u32 2, u16 sprite, u16
palette, x, y, ...`) and lists of sprite/palette pairs (character heads,
item icons), 43 more in USA. That covers the HUD, item and menu icons;
the rest are guessed by the extractor.

Type `0x18` (and the single `0x63`) -- **3D models** (confirmed from the
model code: `Model_GetMeshes` etc. in `config/usa/names_arm9.txt`; parser
`model()` in `tools/assets.py`). Header:

| offset | type | meaning |
|---|---|---|
| `+0x00` | u16 | 1 for skinned models, 0 for rigid ones (410 of 411 models) |
| `+0x02` | u16 | skeleton node count (0 = rigid model) |
| `+0x04` | u16 | mesh count |
| `+0x08` | u16 | texture count |
| `+0x0A` | u16 | number of attach points (6-byte entries at `+0x28`); non-zero only in the kart `0x0513` (9), plane `0x056E` (16), hovercraft `0x056F` (7) and front-end kart `0x05FB` (2) |
| `+0x0C` | u16 | animated-texture count (entries at `+0x2C`) |
| `+0x1C` | u32 | offset of the mesh records (always `0x30`) |
| `+0x20` | u32 | offset of the embedded texture bundle (same layout as type `0x0C`) |
| `+0x24` | u32 | offset of a table that starts with the model's texture name hashes |
| `+0x28` | u32 | offset of the **attach points**: `+0x0A` entries of `s16 x, y, z` in model units (`Model_GetEntry28` `0x02012C00`, `ModelInstance_GetAttachPoint`/`...World` `0x02011FA4`/`0x02011FC4`). The table sits just before `+0x24` (padded to 4); with no attach points `+0x28 == +0x24` |
| `+0x2C` | u32 | offset of the animated-texture table (see below) |

Mesh record (16 bytes, `mesh count` of them back to back at `+0x1C`):
`u16 vertex_count, u16 face_count, u32 vertices_offset, u32 faces_offset`
(both relative to the record), `u16 part` (`0xFFFF` = always drawn,
otherwise the renderer checks it before drawing), `u16 render flags`.
Render flag `0x2` marks a **decal mesh**: eyes, pupils and mouths whose
triangles reuse vertex positions of the mesh before it and so lie exactly
on top of those faces (43 models, every one coplanar with its base mesh).
The textures are A3I5/8bpp with soft alpha edges, so they are drawn
blended on top rather than depth-tested against the face (a viewer has to
nudge them forward or they vanish into the head; `tools/extract_assets.py`
does that for the glTF/OBJ output).

**Animated textures** (`+0x0C` count, table at `+0x2C`): entry *i* is
`u32 target hash, u32 offset` (from the table start) of an ordinary
texture bundle holding the frames -- 4 frames for most characters' blinking
eyes, 2 or 9 for a couple of others. Frame 0 carries the target's hash and
the model's own texture slot with that hash has flag `0x4000` (no data):
the model set-up code (around `0x02011D98`, via `Model_GetEntry2C` and
`Texture_Init`) loads frame 0 into the slot, and later frames are swapped
in at runtime. 18 models use it (Diddy, Dixie, Timber, Drumstick, Taj,
robed Wizpig...); without it their eyes render blank.

- **Face** (26 bytes; block padded to 4): `u16 texture` (index into the
  model's texture bundle, `0xFFFF` = untextured), `u16 v0, v1, v2`,
  `u16 c0, c1, c2` (BGR555 vertex colours), `s16 u0, v0, u1, v1, u2, v2`.
- **Vertex**: `s16 x, y, z`, plus `u16 node` when the model has a skeleton
  (6 bytes per vertex for rigid models, 8 for skinned ones).

Check: all 364 current-format models in USA and EUR parse completely --
54,033 triangles and 37,439 vertices; every vertex index is inside its
mesh, every texture index is valid or `0xFFFF`, every vertex node index is
below the node count, and every face/vertex block ends exactly where the
next one starts.

**Eleven type-`0x18` assets use an older layout with a 0x2C-byte header**
(`0x1044`-`0x1047`, `0x10D0`-`0x10D4`, `0x110D`, `0x110E`); every one of
them is unused.

Type `0x9A` -- **level world geometry** (one per course/hub/arena/boss;
parser `world()` in `tools/assets.py`, `tools/assets.py <ver> worlds`):

```
+0x00 u32 segment count             +0x1C u32 offset of a texture bundle
+0x04 u32 0x38 (segment table)      +0x20 u32 offset of the segment split tree
+0x08 u32 offset of texture flags   +0x24 u32 point count (0 except 0x0851)
+0x0C u32 0xCCCCCCCC (unused field) +0x28 u32 offset of the point table
+0x10 u32 offset of visibility masks +0x2C s32 lowest y, +0x30 s32 highest y
+0x14 u32 mask words per segment     +0x34 u32 offset of the end of the data
+0x18 u32 texture count
+0x38 u32 segment_offset[count]   (relative to 0x38), then the segments
```

- **Visibility** (`+0x10`, `+0x14`): `+0x14` u32 words per segment, =
  ceil(segment count / 32): 1, or 2 in the three worlds with more than 32
  segments (`0x0218` Windmill Plains 48, `0x0219` Hot Top Volcano 33,
  `0x0320` Walrus Cove 46). Segment *i*'s mask is the `+0x14` words at
  `+0x10 + 4 * i * [+0x14]` (`World_GetVisibility` `0x0200779C`); bit *n*
  (word *n*/32, bit *n*%32) set = segment *n* can be seen from here
  (`World_IsSegmentVisibleFrom` `0x020045C4`, `World_TestSegmentBit`
  `0x01FF84D0`). The test track has all bits set; six worlds set bits above
  their segment count, which both readers never test (they return 1 for an
  index >= the count first).
- **Texture flags** (`+0x08`): two arrays of one u16 per world texture
  (4 bytes per texture in all). The collision code ORs the first array's
  entry for each hit face's texture (`CollisionResult_GetTextureFlags`,
  `0x01FF9BEC`) to get surface properties; the second array equals the
  first in 30 of the 44 USA worlds.
- **Split tree** (`+0x20`): used to find the segments around a point or
  along a line (`World_FindSegmentsInTree`, `0x01FFA128`): nodes hold an
  s16 axis, an s32 split coordinate and an s16 skip to the far child; a
  negative count marks a leaf listing segment indices. Inner node (8 bytes):
  `s16 axis` (0 = x, otherwise z), the split as **high half first**
  (`s16 hi` at `+2`, `u16 lo` at `+4`), `s16 skip` (+6, in halfwords). The
  near child follows at `+8` and holds `point < split`; the far child is at
  `+8 + 2*skip` (`World_FindSegmentsAtPoint` `0x01FF9FDC`). Leaf:
  `s16 -n`, then `n` s16 segment indices. Checked on all 44 USA worlds:
  every tree is a full binary tree (leaves = inner nodes + 1, depth 0-6);
  every leaf index is a valid segment; every segment is in some leaf; each
  leaf segment's box overlaps the leaf's XZ region; the tree is the last
  block before `+0x28`.
- **Segment** header: `u32 flags` (the OR of all its face-range flags, so
  the low half holds range bits 0-15 and the high half bits 16-31),
  `u16 range_count, u16 vertex_count,
  u16 uv_count, u16 colour_count`, then five u32 block offsets (relative
  to the segment), `-1`, padding, a bounding box at `+0x3C`
  (`s32 xmin, ymin, zmin, xsize, ysize, zsize`, in units of 1/64 of a
  vertex unit: vertices are stored divided by 64; checked against the
  vertex extents of 723 of the 724 USA segments, the other being
  degenerate), then `range_count` 12-byte
  **face ranges** at `+0x6C`: `u16 first_face, u16 face_count, u32 flags,
  ...`. `Segment_Draw` (`0x0200465C`) masks the flags with `0x0030020B`:
  bit 0 normal opaque, bit 1 translucent (alpha 30), `0x200` another
  polygon mode, bits 20-21 a polygon parameter offset, and **bit 3 = range
  not drawn** (698 ranges / 6,021 faces in USA: invisible walls and other
  collision-only geometry).
- Blocks: **faces** (20 bytes each), **per-face occupancy masks** (u32
  each), **vertices** (`s16 x, y, z`), **UVs** (`s16 u, v`, scaled by the
  texture size when drawn), **colours** (BGR555).
- **Face**: `w0` low half = texture: `(s16)w0 >> 1` indexes the world's
  texture bundle, `-1` = untextured (bit 0 is a separate flag, read by
  the collision code); `w0` high half and `w1` (three s16 at `+2`, `+4`,
  `+6`) = the unit face normal in 1.12 fixed point (it matches the
  winding of the vertex triple in 99.7% of the 105,146 USA faces, the
  rest being slivers); then three words each packing three 10-bit indices: `w2` vertices (bits
  30-31: a small flag 0/1/2), `w3` UVs, `w4` colours.
- **Occupancy mask** (one u32 per face): four 8-bit masks, each a single
  run of set bits marking which cells of the segment's box the face
  overlaps -- byte 0 along y (8 cells), byte 1 along z (8), bytes 2-3 along
  x (16). Correlation of each byte's lowest set bit with the face's
  minimum coordinate on that axis is 0.97-0.99. Used for fast collision /
  culling lookups.

Check: all 44 worlds in USA (724 segments, 105,146 triangles) and EUR
parse with every vertex, UV and colour index in range and every face's
texture index valid or untextured (7,071 untextured faces in USA); the
block sizes match the counts in every segment (vertices 6 bytes, UVs 4,
colours 2, faces 20, occupancy masks 4 per face); every occupancy byte is
a single run of bits.

Type `0x2E` -- **skeletal animation clips** (one clip per asset; decoder
`animation()` in `tools/assets.py`). Every character declares its clips in
`Character_DeclareAssets` (`0x0204197C`), next to its model; the node
count of every one of a character's clips equals the skeleton node count
of its model, which is why each course loads ~170 of them.

| offset | meaning |
|---|---|
| `+0x00` | u16 mode: low 3 bits = codec (all clips use 2), bit 15 = no scale track |
| `+0x04` | u32 0 or `0x89`, never read (see the type-`0x17` notes) |
| `+0x08` | length: `(frames - 1) / 60` s in 20.12 fixed point |
| `+0x0C`, `+0x14` | skeleton node count (always equal) |
| `+0x10` | offset of the parent table (`0x44`): u16 per node, `0xFFFF` = root |
| `+0x1C` | frame count |
| `+0x20` | size of one decoded frame buffer, `4 + 36 x nodes` (`0x418` for the 29-node racers; 36-node clips exist); also the frame stride of the uncompressed codec 0 (codecs 0 and 1 exist in the code, no asset uses them) |
| `+0x24` | offset of the frame bitstream |
| `+0x28` | u16 bits per frame (= nodes x (ia + ib + ic)) |
| `+0x2A`, `+0x2C` | codebook A: component width, index width |
| `+0x2E`, `+0x30` | codebook B: component width, index width |
| `+0x32`, `+0x34` | codebook C: component width, index width |
| `+0x38`, `+0x3C`, `+0x40` | offsets of codebooks A, B, C -- **relative to the bitstream** |

Codec 2 (`Anim_DecodeFrame`, ITCM `0x01FF8000`): frame *f* starts at bit
`f * bits_per_frame` of the stream (bits are read LSB-first from 32-bit
little-endian words, `Bits_Read`). For each node: read an `ia`-bit index
into codebook A, an `ib`-bit index into B and (unless bit 15 of the mode
is set) an `ic`-bit index into C; each codebook entry is three signed
fields of the codebook's component width (`Bits_ReadVec3`). C index 0 means
identity. The decoded node record is 36 bytes: A at `+0x00`, B at `+0x0C`,
C at `+0x18`. `Anim_SamplePose` (`0x01FF821C`) decodes frames *N* and
*N+1*, interpolates, builds each node's matrix from (C, B, A) and
multiplies it by its parent's matrix. From the arguments it passes to
`Mtx_FromSRT(mtx, scale, rotation, translation, order 0)`: **A (`+0x00`) =
translation**, **B (`+0x0C`) = rotation** (three angles, interpolated with
`Math_LerpAngle`; 20-bit units, `0x100000` = 360 degrees), **C (`+0x18`) =
scale** (`0x1000` = 1.0).

Posing (as `tools/assets.py` `pose_matrices()` does it): each node's local
matrix is `S * R` with the translation in the fourth row (row vectors,
`v' = v * M`), where `R` for order 0 is

    [ cy*cz             cy*sz             -sy   ]
    [ sx*sy*cz - cx*sz  sx*sy*sz + cx*cz   sx*cy ]
    [ cx*sy*cz + sx*sz  cx*sy*sz - sx*cz   cx*cy ]

(`cx = cos(rot.x)` etc.), and the node's world matrix is `local * parent`.
Skinned model vertices are stored in their node's space (`+6` of each
vertex is the node index), so a skinned model only takes its shape once a
pose is applied. Nothing in the model names its clips, so
`tools/extract_assets.py` scores every clip with the same node count by
how well its frame 0 holds the mesh together (triangles whose corners sit
on different nodes must stay short) and prefers, among the good fits, the
clip that shares the most level manifests with the model. It writes the
best-fitting pose into the static glTF/OBJ, and a rigged
`<id>_animated.gltf` with every fitting clip as a glTF animation. In
column-vector terms a node's local matrix is `T * R^T * S`, so the glTF
rotation is the transpose of the matrix above, and inverse bind matrices
are identity because vertices are already in node space. Exported this
way, the joint matrices match the pose matrices to 1e-15. The playback
rate is an assumption (30 fps).

Check: all 275 clips in USA and EUR decode; bits per frame always equals
`nodes x (ia + ib + ic)`, the stream ends exactly where codebook A starts,
codebook C ends exactly at the end of the clip, and every index read from
every frame lies inside its codebook.

The table stops before the end of the file: 6,724 trailing bytes in USA
and 298,768 in EUR belong to no entry (see `docs/unused.md`).

### Text tables (assets `0x030A`-`0x030F`)

`Text_Get(id)` (`0x02015E64` USA) picks the table for the current
language from a six-entry list in the ARM9 binary (`0x02095D00`:
`0x030A` English, `0x030B` French, `0x030C` German, `0x030D` Italian,
`0x030E` Spanish, `0x030F` Japanese; the language index is the first
field of the save data) and binary-searches it:

| offset | type | meaning |
|---|---|---|
| `+0x00` | u32 | `n`, number of strings |
| `+0x04` | u32[n] | string IDs, sorted ascending (USA `0x580`-`0x1512`, 871 IDs; EUR up to `0x156E`, 887 IDs) |
| `+0x04+4n` | u32[n] | offset of each string from the start of the asset |
| ... | u16[] | NUL-terminated UTF-16 strings; `0x000A` is a line break |

A missing ID gives a fixed fallback string (or NULL if the caller asks).

### Object placements

The layout of a level: AI path nodes, checkpoints, cameras, start positions,
trigger zones and every placed object (balloons, bananas, trees, zippers,
bosses, hub doors ...). 65 type-`0x00` assets in USA (12,854 records, 151
record types, plus the unused list `0x0061`, see below).

**Who loads them.** `PlacementList_Init(list, asset)` (`0x0200E8A0`) is
called by every scene class that has a world, each taking the asset ID from
a different place:

| loader (USA) | asset ID from | lists |
|---|---|---|
| `RaceScene_Ctor` (ov00 `0x020E2200`) | scene def `+0x14` | the 24 `forward_*` tracks (scenes `0x15`-`0x28`, `0x3D`-`0x50`, `0xC0`-`0xC3`, `0xC8`-`0xCB`); Wish Races build their list at run time (`WishTrack_Build`) |
| `TokenTussleScene_Ctor` (ov00 `0x020EC98C`) | scene def `+0x18` | battles `0x80`-`0x83` (`battle_*`), and the same `forward_*` lists for scenes `0x51`-`0x64`, `0xC4`-`0xC7` (built by `TokenTussleScene_StaticInit` `0x020F7298` with the same vtable as the battles) |
| `BalloonChallengeScene_Ctor` (ov00 `0x020EFFC0`) | scene def `+0x10` | the 20 `btc_*` lists |
| `HubScene_Ctor` (ov01 `0x020E2200`) | scene def `+0x10` (`-1` = none) | `dino_domain`, `snowflake_mountain`, `central_hub`, `sherbet_island`, `future_fun_land`, `dragon_forest`, `Taj_tent` |
| `FrontEndScene_Ctor` (ov02 `0x020FC95C`) | fixed `0x05FD` | `Front_end_car` |
| `BossScene_Ctor` (ov03 `0x020E2204`) | scene def `+0x14` | the six `boss_*` lists |
| `CutsceneScene_LoadWorld` (ov04 `0x020E2DF8`) | the race/boss scene the cutscene plays in | reuses the lists above; spawns nothing, only reads the camera with ID 666 (below) |

Nothing loads `0x045F` (`Character_Select`), `0x0516` (`ARTUROTESTLEVEL`)
or `0x0061` (`LEVEL_DL_MINIGAMES`). The active list is also published in
the global `0x027E0BC0`, which most readers below use.

**Asset layout:**

| offset | type | meaning |
|---|---|---|
| `+0x00` | u32 | `n`, number of records |
| `+0x04` | records | `n` records of variable size; offsets inside the file are relative to here (the **records base**, `PlacementList_GetFirst`) |
| after the records | link blocks | one block per linked record, in record order (below) |

#### Record header (all types)

The record size comes from the object type: `Placement_GetRecordSize`
(`0x0205D744`) reads the 352-entry `s16` table at `0x0208DAB8` (20 to 56
bytes; EUR has the same table). Every record starts with:

| offset | type | meaning |
|---|---|---|
| `+0x00` | s16 | object type (same type space as `Object_CreateByType`) |
| `+0x02` | s16 | offset of this record's **link block** from the records base; 0 = no links |
| `+0x04` | s16 | **visibility mode**, an index into the test table `0x0209D5D8` (`VisTest_Dispatch`): 0 and 3 `VisTest_Stub` (visible unless x = 0), 1 `VisTest_Never`, 2 `VisTest_Always`. Records with mode 1 get no spawn slot: they are data that code looks up itself. Copied into the object's byte `+0x45`, which `Object_IsVisible` passes to the same table |
| `+0x06` | s16 | **spawn group**: 0 = spawned as soon as visible (`PlacementList_SpawnVisible`); otherwise spawned only when the scene asks for that group (`PlacementList_SpawnGroup`, below) |
| `+0x08` | fx32[3] | position x, y, z (`ObjectManager_SpawnFromPlacement` passes it to `Object_SetPosition` unchanged) |
| `+0x14` | ... | per-type fields (below) |

Only modes 1 and 2 occur in the data (8,045 and 4,809 records). With every
live record on `VisTest_Always`, `PlacementList_DespawnHidden` never removes
anything: the visibility-based streaming exists in code but is not used.

Angles in the per-type fields use the `Math_Sin` unit: `0x100000` (1,048,576)
is a full turn, so `0x40000` = 90 degrees. Sizes and radii are fx32 (4096 =
1.0).

#### Link blocks (the trailing section)

Everything after the last record is a pool of link blocks, read by
`Placement_GetPrevLinkCount` / `GetNextLinkCount` / `GetPrevLink` /
`GetNextLink` (`0x0201EDB4`-`0x0201EE14`):

| offset | type | meaning |
|---|---|---|
| `+0x00` | s16 | `p`, number of previous links |
| `+0x02` | s16 | `q`, number of next links |
| `+0x04` | u32[p] | previous records, as offsets from the records base |
| `+0x04+4p` | u32[q] | next records |

Links form the graphs the game walks: checkpoint -> next checkpoint and its
AI nodes (`TrackPath_Load`), spline paths (`SplinePath_*`), the Taj race
course, hub warps -> autopilot node / exit start point, and so on. Most
common pairs (USA): 0x37 -> 0x6D (2,386), 0x37 -> 0x70 (1,640), 0x01 -> 0x01
(1,538), 0x37 -> 0x37 (1,452), 0x0C -> 0x01, 0xC3 -> 0xC3, 0xBE -> 0xBE,
0x67 -> 0x67 / 0xA5, 0x65 -> 0xC1 / 0x6D / doors, 0x47 -> 0x73 / 0x9D / 0xE1 /
0xB2.

#### Runtime

`PlacementList_Init` counts the records whose mode is not 1, allocates one
20-byte spawn slot per such record (`+0x00`/`+0x04` list links, `+0x08`
object or 0, `+0x0C` record pointer, `+0x10` s16 handle `0x100` + slot
index) and puts it in the waiting list `+0x28` (group 0) or the group list
`+0x34`. The list object: `+0x00` count, `+0x04` live count, `+0x08` records
base, `+0x0C` slots, `+0x14` iteration cursor, `+0x18` total record bytes,
`+0x1C` / `+0x28` / `+0x34` spawned / waiting / group lists.
`ObjectManager_SpawnFromPlacement` (`0x0200EE70`) calls the factory with the
record type; if it returns an object it sets type, handle and priority 4,
stores the record pointer at object `+0x14` and the mode at `+0x45`
(`Object_SetPlacement`), sets position, scale 1.0, rotation 0, and calls
vtable slot 0 (`*_Init`), which reads the per-type fields through `+0x14`.

Spawn groups the scenes ask for:

| group | asked for by | condition | placed (USA) |
|---|---|---|---|
| 1 / 2 | `RaceScene_Ctor` | offline / online | none |
| 200 / 201 / 202 | `RaceScene_Ctor` | vehicle `0x027E0BD0` = car / hovercraft / plane | 202 only: 68 zippers `0x8A` in 14 tracks (plane-only zippers) |
| 103, 7 | `RaceScene_Ctor` | offline: option byte `0x027E0B90` = 0; online: race-options byte `0x020D19EC` != 0 | 103: 491 records, mostly weapon balloons (`0x93`, `0x9A`-`0x9C`, `0xB6`), also `0x47`, `0x9D`, `0x9E`, `0xD8`, `0xA7`, `0x45`, `0x57`; 7: 131 `TrackItem` records of types `0x94`-`0x99`, about one of each per track |
| 5 | `RaceScene_Ctor` | game mode `0x020D0C2C` = 0 or 2 (Adventure) and offline | 357 bananas `0x92` (12-30 per track) plus one `0xA1`-`0xA4` key in four tracks |
| 6 | `RaceScene_Ctor` | byte `0x020D0C05` = 1 (the flag that also picks the alternate scene in `TrackPicker_GetSceneId`) | exactly 8 `0x68` (`Banana` class, other model) on each of the 24 tracks: probably the silver coins |
| 101, 103 | `TokenTussleScene_Ctor` | 101: scene byte `+0x7A8`; 103: race-options byte or scenes `0x81`/`0x82` | 101: 17 weapon balloons in Fossil Canyon, Jungle Falls, Ancient Lake (10 `0x75` tokens in Whale Bay also carry 101 but have mode 1, so the group is moot) |
| 104 / 105 / 106 | `BossScene_Ctor` | boss race mode `+0x70`: 0 (first race) -> 106; 1 (rematch) -> 106 + 104; 2 (third race) -> 104 + 105. The mode comes from word `0x020D0C24`: 0 -> mode 0, or 1 when the boss's first-race beaten flag (`BossScene_GetBeatenFlagForMode(0)`) is already set; 1/2/3 -> mode 0/1/2. The boss AI reads the same mode (`BossRacer_SetRaceMode`), and mode 2 has its own beaten bit in progress flags110 (`BossScene_GetBeatenFlag110`, bosses `0x84`-`0x87`) | Tricky trees `0x8D`; Bluey `0x47`, `0xE1`, `0xC2`, `0x8F`, `0xAC`, `0xB5`, balloons |
| 555 | nobody | - | one `ActivationZone` (`0x47`) in Spaceport Alpha: never spawned |

#### Per-type fields

The most placed types (counts over the 64 live lists). Types of 20 bytes have
no fields beyond the header.

| type | size | count | what | per-type fields (from `+0x14`) |
|---|---|---|---|---|
| `0x6D` | 36 | 2,430 | ground AI path node (read by `TrackPath_Load` `0x02054B9C`, copied into a 0x20-byte node) | `+0x14` s32 lane ID (0-2; cars and hovercraft pick IDs 0-99, `Racer_GetAiNodeIdMin/78`); `+0x18` fx32 height band (2.0, twice 1.0; node `+0x14` after the copy). Only `PlaneRacer_AISteerToward` reads it, keeping a plane within node y ± size/2 (0.3 margin). It is used only when a plane follows ground nodes: the hub warp autopilot (`WarpTrigger_SetAutopilotNode` ov01 `0x020E50CC`) with the player in a plane, and the boss planes (`BossRacePlane_Init` ov03 `0x020EB314`, first `0x6D` of `boss_smokey`/`boss_wizpig2`, 2.0 each). The two 1.0 values (asset `0x0E0C` records 66/67) are never read; `+0x1C` s32 node kind (0 follow the same lane, 1 branch: `Racer_AIPickNextNode` picks a random kind-1 node of the next checkpoint, 2-5 switch to lane `lo + kind - 2`); `+0x20` u8 car speed cap, `+0x21` u8 hovercraft speed cap (255 = none; above `cap * 16 * scale` the AI brakes, `CarRacer_AISteerToward` / `HovercraftRacer_AISteerToward`); `+0x22` 0 |
| `0x01` | 20 | 1,699 | spline path control point, chained by links after a `0x0C` path header (`SplinePath_ResetWindow`) | none |
| `0x70` | 36 | 1,640 | air AI path node (planes use IDs 100-200) | `+0x14` lane ID (100-102); `+0x18` fx32 height band (`PlaneRacer_AISteerToward` keeps the plane within y +/- size/2); `+0x1C` node kind as for `0x6D`; `+0x20` s32 plane speed cap (255 = none) |
| `0x37` | 28 | 1,452 | track checkpoint (`TrackPath_Load`); next links = following checkpoint + its AI nodes | `+0x14` s32 angle of the checkpoint plane; `+0x18` s32 1 = start (path is built from here until it returns to it), 2 = end (`TrackPath_CountToEndCheckpoint`, Tricky and Bluey boss lists only), else 0 |
| `0x56` | 20 | 1,050 | `TouchBalloon` (50 per Balloon Touch Challenge) | none |
| `0x92` | 20 | 357 | `Banana` (group 5) | none |
| `0x6A` | 28 | 299 | race camera spot (`TrackCamera_FindSpotForSegment` `0x02048610`, `RaceFinish_SetupCamera`): position only. For the racer's path segment the current spot is kept while its position lies in that segment; otherwise the first spot whose position lies in it (`TrackPath_FindSegment`) and that `TrackCamera_IsSpotAllowed` accepts is used. Prev links to `0x6D`/`0x70` nodes restrict a spot to racers on those lanes; spots whose first prev link is a checkpoint `0x37` are skipped (see "Checks and unused data") | `+0x14`, `+0x18`: never read (checked: `RaceFinish_SetupCamera`, `TrackCamera_Update`, `TrackCamera_ChooseSpot`, `TrackCamera_FindSpotForSegment`, `TrackCamera_IsSpotAllowed`, and `TrackPath_Load`, which skips `0x6A` next links of checkpoints). `+0x14` is 0 in 296 and 666 in three (one spot each in the DK Island lists `0x0E0C`, `0x0E0E`, `0x0E12`, which have no `0x24` camera); `+0x18` is 0 in all 299 |
| `0x75` | 24 | 294 | `TussleToken` | `+0x14` token index (`TokenTussleScene_SpawnToken` spawns the record with the wanted index; -1 x 10) |
| `0xC1` | 28 | 265 | start position (`RaceScene_FindPlacement`, `BossScene_FindStartPlacement`, `TokenTussleScene_FindStartPlacement`, `HubScene_FindStartPoint`) | `+0x14` slot / ID (0-7 grid slots; hubs use 500 and Central Hub also 100-102, 501, 502, chosen by the scene you came from); `+0x18` yaw angle (copied into the racer's spawn record) |
| `0x58` | 20 | 241 | `TouchBanana` | none |
| `0x93`, `0xB6`, `0x9A`, `0x9C`, `0x9B` | 20 | 234, 129, 115, 42, 34 | `WeaponBalloon` (colour by type) | none |
| `0x8D`, `0xAC`, `0xB1`, `0xA9`, ... | 20 | 198, 77, 54, 53, ... | `ShakeTree` (16 types) | none |
| `0x68` | 20 | 192 | `Banana` class, group 6, 8 per track | none |
| `0x0C` | 24 | 178 | spline path header (`SplinePath_InitById` `0x0201E324`); next links = control points | `+0x14` s32 path ID (0, 1 TT, 10 Taj, 20, 50-52 Taj rival courses, 100-105, 200-201, 700); objects name their path ID in their own record (e.g. `Brontosaurus`/`Pterodactyl`/`BlueySnowball` `+0x1C`, `SwimmingWhale`/`Monorail` `+0x18`) |
| `0x88`, `0x8A`, `0x89` | 24 | 126, 68, 17 | `Zipper` (`Zipper_Init` `0x0203DE5C`) | `+0x14` yaw angle (object `+0x3C`) |
| `0xB7` | 32 | 102 | ceiling box (`Racer_FindCeilingBox` `0x0203C8E8`) | `+0x14`/`+0x18`/`+0x1C` fx32 box size x/y/z, centred on the position. The reader steps with `PlacementList_NextIfType`, so all `0xB7` records of a list must be consecutive (true in all 20 lists) |
| `0xC3` | 32 | 100 | Taj race course gate (`TajRaceChallenge_StartChallenge`, Central Hub only), chained by next links | `+0x14` course ID on the first gate of a course (50-52), else 0 (the chain stops at the next non-zero); `+0x18` and `+0x1C` fx32 radii, squared into the object's `+0xB4`/`+0xB8` (4.0/8.0 and 20.0) |
| `0x6B` | 36 | 84 | minimap calibration (`Minimap_Load` `0x02059250` reads the first two) | `+0x14`/`+0x18` pixel x/y up to 2,520 x 3,017 (the scrolling full-course map), `+0x1C`/`+0x20` pixel x/y within 256 x 192; with world x/z from the position. Two per list (four in `boss_wizpig2`, two of them unread) |
| `0xBE` | 24 | 70 | boss path node (Bubbler, Smokey, Wizpig), chained | `+0x14` 0/1 (1: e.g. Smokey throws at 12.0 instead of 16.0, `SmokeyBoss_GetProjectileSpeed`) |
| `0x24` | 36 | 67 | placed camera (`PlacedCamera_Ctor` `0x02008ED8`) | `+0x14` camera ID (cutscenes use 666, one per track/boss list; menus and hub mini-games 0-17); `+0x18`/`+0x1C`/`+0x20` rotation angles x/y/z |
| `0x53` | 24 | 43 | `BillboardProp` | `+0x14` fx32 sprite scale (1.0 or 2.0) |
| `0x65` | 28 | 41 | hub warp/door zone (`HubScene_SetupPlacements`, `HubScene_AddWarpZone`, `HubDoor_CreateZones`); next links to the autopilot node `0x6D`, the exit `0xC1` and the door object | `+0x14` track-table index (`TrackTable_GetSceneAt`); `+0x18` fx32 trigger radius |
| `0x5B` | 28 | 41 | `BlowOutTorch` | `+0x14` fx32 scale; `+0x18` yaw |
| `0x66` | 24 | 39 | hub door zone, prev link of the door object (`HubDoor_Init`) | `+0x14` fx32 zone radius (`HubDoor_CreateZones`) |
| `0x43` | 56 | 31 | water wave simulation (`WaveSimList_Init` / `WaveSim_Ctor` `0x0201F0B4`) | `+0x14`, `+0x16`, `+0x18` s16 wave coefficients (fx); `+0x1A`/`+0x1B` u8 grid width/depth in 4-cell units; `+0x24`/`+0x28` fx32 extent x/z of the water rectangle around the position (`WaveSimList_IsSegmentInRecord`); `+0x37` u8 texture frame period (1 or 5); `+0x30` fx32 vertical scale of the water surface (`WaterPatch_Draw` `0x01FFA748` scales by (64.0, `+0x30`, 64.0), `WaterPatch_SampleHeight` multiplies the sampled height by it, `WaterPatch_ScaleBaseHeight` divides the base height by it; 1.0 x23, 0.4 x6, 0.8, 15.0); `+0x1C` fx32 (0.2 x21, 1.0 x9, 0.3), `+0x2C` fx32 (15.0 x17, 1.0 x10, 10.0 x3, 20.0) and `+0x34`-`+0x36` (bytes `04 00 0C` in all 31) are never read, and `+0x20` fx32 (100.0 x22, 10.0 x5, 25.0 x2, 20.0, 40.0) is loaded and halved by `WaveSimList_IsSegmentInRecord` but the result is overwritten unused (checked: `WaveSimList_Init`, `WaveSim_Ctor`, `WaveSim_Update` and `WaveSimList_AddRandomRipples` (record at sim `+0x2C`), `WaveSimList_FindForSegment`, `WaveSimList_IsSegmentInRecord`, and through patch `+0x08` `WaterPatch_Init`, `WaterPatch_ScaleBaseHeight`, `WaterPatch_SampleHeight`, `WaterPatch_Draw`) |
| `0x47` | 24 | 30 | `ActivationZone`; next links = the objects it wakes | `+0x14` fx32 radius |
| `0xD8` | 28 | 30 | `FloatingLog` | `+0x14` yaw; `+0x18` fx32 scale |
| `0x64` | 28 | 26 | music zone (`MusicZone_CreateFromPlacements` `0x0201D178`) | `+0x14` track mask; `+0x18` fx32 radius |
| `0xB8` | 36 | 25 | `FishSchool` (`FishSchool_Init` `0x02022E94`) | `+0x14` fx32 height (object `+0x4C`): each `JumpingFish` starts at the school's y + `+0x14`/2 (`JumpingFish_PlaceAroundSpawner` `0x02023034`; 1.0 in 20 records, 0.5 in 5); `+0x18` fx32 radius (`+0x48`, squared into `+0x50`); `+0x1C` fish texture (0 = alternate); `+0x20` number of `JumpingFish` (0xBA) spawned |
| `0xCE` | 28 | 20 | Balloon Touch Challenge gate (`BalloonChallengeScene_SetupLevel`) | `+0x14` angle; `+0x18` fx32 width (end points at +/- width/2) |
| `0xE6` | 32 | 18 | `ElectricHazard` | `+0x14` yaw; `+0x18` fx32 scale; `+0x1C` flag |
| `0x59` | 40 | 15 | `AmbientSoundEmitter` (`AmbientSoundEmitter_Init` `0x02026384`, `_Update` `0x02026428`) | `+0x14` sound-effect ID (object `+0x58`, passed to `Sound_PlaySEEx`; 60-70); `+0x18` fx32 radius (squared into `+0x50`, falloff `+0x54`, `Sound_AttenuateByDistance`); `+0x1C` random wait: while idle the sound starts with chance 1/N per update (object `+0x5C`; 0 = at once; 150, 90, 200 or 0); `+0x20` pitch spread: a random pitch offset in -N..N-1 (object `+0x5A`; 600, 800, 200 or 0); `+0x24` continuous flag (object `+0x5E`): 1 = restart whenever it stops, no wait, the volume follows the distance and the sound is stopped when too faint (5 records, all with `+0x1C` = `+0x20` = 0) |
| `0x69` | 24 | 8 | Token Tussle team base (`TokenTussleScene_CollectBases`); its index is the `+0x14` of the linked `0xC1` | `+0x14` fx32 radius of the base (3.1 in Fire Mountain's list `0x0312`, `battle_fire_mountain`; 3.5 in Smokey Castle's `0x031B`): `TokenTussleScene_StatePlay` and `BattleEgg_StateFall` compare its square with the XZ distance from the base position |

Hub doors (`0x29`, `0x62`, `0x63`, `0xAE`, `0xCF`-`0xD4`, `0xD6`, `0xD7`,
all `HubDoor`, ov01; `HubDoor_Init` `0x020E3DF4`). Every type has `+0x14`
yaw (object `+0x3C`) and `+0x18` fx32 scale (object `+0x2C`/`+0x30`/`+0x34`;
1.0-1.4, 0.56 for three Central Hub doors). Records are 28 bytes for `0x29`,
`0x62`, `0x63`, `0xCF`, `0xD3`, `0xD4` (nothing more), 32 for `0xAE`, `0xD0`-`0xD2`,
36 for `0xD6`/`0xD7`. The extra fields:
- `0xD6`/`0xD7` (track doors, 20): `+0x1C` balloons needed to enter the race, `+0x20`
  balloons needed when the door leads to the balloon challenge (stored in
  `+0x25C` for `HubDoor_SetupBalloonCountDigits`, only until that event is
  won); e.g. Dino Domain 1/6, 2/7, 3/8, 5/10.
- `0xAE`/`0xD0` (Central Hub, 4 each): `+0x1C` balloons needed (1, 2, 10, 16)
  -> `+0x25C`; with 1 the message is `0x12F7` ("at least one balloon"), else
  `0x127F` ("You need XXXXX Balloons").
- `0xD1` (Future Fun Land, 2) and `0xD2` (one pair in each of four world
  hubs): each pair is the two leaves of a double door (6.5 apart, yaws 180
  degrees apart), and `+0x1C` (0/1) is the leaf. A door's opening motion,
  object `+0x240`, is 0 (rises: `HubDoor_Update` adds the opening amount to
  y), 1 (turns: yaw + amount) or 2 (yaw - amount). `HubDoor_Init` gives the
  leaf with `+0x1C` = 0 the message and the other leaf none (text -1), and
  turns the leaves opposite ways: `0xD2` leaf 0 motion 1, leaf 1 motion 2;
  `0xD1` leaf 0 motion 2, leaf 1 motion 1. For `0xD1`, `+0x1C` also shifts
  the progress counts at which the model changes (`0x4DB`/`0x4DC`/`0x4DD`).

#### Placements that spawn nothing

`Object_CreateByType` returns NULL for types without a constructor and
`ObjectManager_SpawnFromPlacement` then does nothing, so these records are
harmless, but they are not mode 1 and so each still takes a spawn slot and
a factory call. Records with mode != 1 whose type has no constructor:

| type | count | what it is |
|---|---|---|
| `0x6A` | 299 | race camera spots (all of them) |
| `0xC1` | 161 | start positions in the 20 N64 race tracks (8 each) and one in Dino Domain |
| `0xB7` | 94 | ceiling boxes |
| `0x0C` | 92 | spline path headers |
| `0x01` | 87 | control points, only in `btc_ancient_lake`, `btc_jungle_falls`, `btc_hot_top_volcano` |
| `0x24` | 60 | cameras |
| `0x43` | 25 | wave simulations |
| `0x64` | 14 | music zones (Boulder Canyon) |
| `0x69` | 8 | Token Tussle bases |
| `0x65` | 2 | hub warp zones (Central Hub) |
| `0x04`, `0x0D`, `0x25` | 1 each | **types with no constructor and no reader**: they spawn nothing (`Object_CreateByType` has no case for them), no `PlacementList_FindFirstOfType`/`NextIfType` call names them, and no record links to or from them. Bare 20-byte records: `0x04` in `central_hub` at (17.8, 17.8, 19.4), `0x0D` in `dino_domain` at (-41.5, 1.1, 15.1), `0x25` in `Front_end_car` at the origin |
| `0xC4`-`0xCD`, `0xDC`, `0xDD` | 1 each | only in `Character_Select` (`0x045F`), which nothing loads; no constructor either |

All constructors of placed types live in ARM9 or in the overlay of the
scene that loads the list (checked for every record; `HubDoor`,
`TouchBalloon`, `TouchBanana` ... are overlay addresses that would be wrong
in another overlay). Types with a constructor but always mode 1 are
created by code instead: `Taj` `0x73`, `TT` `0xE0`, `TajToken` `0xA5`,
`TajRaceCheckpoint` `0xC3`, `Lighthouse` `0x85`, `ScratchCardGame` `0x61`,
four `ActivationZone`s, and 284 of the 294 `TussleToken`s.

#### Checks and unused data

- All 64 live lists parse to their exact size: the records end where the
  first link block begins, every record with a non-zero `+0x02` points at a
  block, the 7,827 blocks are unshared, lie in record order and tile the
  trailing section exactly (93,452 bytes), every link lands on a record
  start, and every link is mirrored (A next B <=> B prev A). Exceptions:
  - **`0x0061` (`LEVEL_DL_MINIGAMES`, orphan)** is `btc_ancient_lake`
    (`0x01DB`) with one byte changed: record 1 has type `0xD2` (32 bytes)
    instead of the gate `0xCE` (28). Parsed with the game's size table,
    the next record is then read 4 bytes late as a type-`0x02` record with
    mode 827 and group -4 (the only out-of-range values anywhere), the
    `0x0C` path header it overlaps loses its 12-byte link block (left
    orphaned at the start of the tail), and two links of later control points
    (to that header) now point into the middle of the `0xD2` record. Loaded by
    `BalloonChallengeScene` it would also have no `0xCE` gate, which
    `BalloonChallengeScene_SetupLevel` dereferences without a check.
  - `Taj_tent` (`0x050F`): one extra 8-byte block `00 00 01 00 1C 00 00 00`
    (a copy of the warp zone's block) that no record uses. EUR has it twice.
  - `Front_end_car` (`0x05FD`): 8 stray bytes `00 00 FC FF 00 00 00 00`,
    the same as the last 8 bytes of its camera records; EUR has them twice.
    Both look like a leftover the export tool appended on each save.
- Unused lists: `Character_Select` (`0x045F`; 21 records: the twelve
  constructor-less types above, `0x30`/`0x31` props, a camera and a wave
  simulation; the character select scene `0x0E` is in ov07, which never
  builds a placement list) and `ARTUROTESTLEVEL` (`0x0516`, orphan: 19
  control points, 3 paths, 5 cameras and one `0xC5`).
- Unused records in used lists: the group-555 `ActivationZone` in Spaceport
  Alpha; the four camera spots `0x6A` whose first prev link is a checkpoint
  (two in Darkmoon Caverns `0x0202`, one each in Haunted Woods `0x0214` and
  Thunder Cove `0x0E0C`): `TrackCamera_FindSpotForSegment` has a pass that
  would give such a spot to its checkpoint's segment, but that pass is
  entered only when the loop before it stopped on a spot, which never
  happens (the loop runs until `PlacementList_FindNextOfType` returns 0),
  and the last pass skips them; groups 1, 2, 200 and 201 are requested but empty; the two extra
  minimap references in `boss_wizpig2`; and the 845 constructor-less
  mode-2 records listed above, which get a spawn slot but never an object.
- EUR: same size table; of 13 lists compared, 10 are identical, Dino
  Domain moves two doors and changes a few field values, and `Taj_tent` /
  `Front_end_car` grow by the 8 bytes noted above.

`tools/assets.py` parses these with `parse_placement_list()` (header, links and
unused tail bytes; the older `parse_placements()` only splits records) and
text tables with `parse_text()`. (Run over all 65 USA lists: 12,970 records; unused tail bytes only in
`0x0061`, `0x050F` and `0x05FD`, bad links only in `0x0061`.)

## `game/sound_data.sdat` -- standard

Standard NitroSDK SDAT (SSEQ/SBNK/SWAR/STRM); readable by existing tools.
The specific unused entries still need to be catalogued.

## `game/2264.bin`, `game/2265.bin` -- a 32x32 icon (documented)

The two files use the DS **banner icon format**: `2264.bin` is the
bitmap (512 bytes = a 4x4 grid of 8x8 tiles at 4 bits per pixel, tiles
in row order, low nibble = left pixel) and `2265.bin` its 16-colour
BGR555 palette (32 bytes, colour 0 transparent). Decoded, it is a Diddy
Kong head on a blue background -- a different icon from the cartridge's
own banner icon (which shows Wizpig). The files are **live**: they are the
icon of the game's Download Play program. The `MBGameRegistry` at
`0x02093630` (ARM9) names `/game/2264.bin` (`+0x0C`, icon bitmap) and
`/game/2265.bin` (`+0x10`, palette), with GGID `0x00400274` at `+0x14`;
`DlPlaySession_Update` (`0x0200B254`) fills in the title and description
(`Text_Get(0x910)`, `0x911`) and passes it to `MBP_RegistFile`, so a DS
that downloads the game sees the Diddy icon. Only the asset copies
`0x08D8`/`0x08D9`, listed by the unreachable `LEVEL_DL_MINIGAMES`
manifest alone, are unused.

## `dwc/utility.bin` -- Nintendo library data -- documented

Data for the Nintendo Wi-Fi Connection settings utility that the DWC library
in overlay 5 runs when the player opens the Wi-Fi setup from the game's
Wi-Fi menu (`WifiSetupUtilityState_Update`, ov02 `0x020FC2B0` USA, calls
`DWC_StartUtility` `0x0211BBD8`). It is not game-specific: screens,
messages, font, sounds and a DS Download Play program for the utility's
"transfer settings to another DS" feature. The file is **byte-identical in
USA and EUR** (898,240 bytes, checked with `cmp`).

It is a **miniature NitroROM file system**. `DWCi_ARClInit` (`0x0212A22C`)
opens `rom:/dwc/utility.bin`, reads the two offset/size pairs below,
registers it with `FS_LoadArchive` as archive `dwc` and changes directory to
`dwc:/`, so every later path is relative to it:

| offset | type | meaning |
|---|---|---|
| `+0x00` | u32 | FNT offset (`0x10`) |
| `+0x04` | u32 | FNT size (`0x1498`) |
| `+0x08` | u32 | FAT offset (`0x14C0`) |
| `+0x0C` | u32 | FAT size (`0xAB0`, 8 bytes per file) |

The FNT and FAT have the same layout as a DS ROM's (FAT offsets relative to
the start of `utility.bin`). 5 directories (root, `char`, `move`, `msg`,
`sound`), 342 files. File data starts at `0x1F80` (16 zero bytes after the
FAT), files are stored in ID order, 4-byte aligned, padded with `0xFF`;
the last ends one byte before the end of the file.

### Loading and compression

`DWCi_ARClReadEx(path, &size, align)` (`0x0212A0A8`) reads a whole file; if
the name ends in `.l` (`cmpBack`, `0x0212A03C`) it is decompressed with
`MI_UncompressLZ8` (BIOS LZ77 type `0x10`: u32 header `0x10 | size<<8`, then
a flag byte and 8 tokens, literal byte or 2-byte back-reference with length
`(b>>4)+3` and distance `((b&0xF)<<8|b2)+1`). 339 of the 342 files are
`.l`; only the three `move/` files are stored raw. **All 339 streams
decompress to their header size and consume exactly the stored file size**
(no trailing bytes).

### File table

| dir | files | what |
|---|---|---|
| `char/` | 329 | 230 screens `.nsc`, 54 tile sets `.ncg`, 33 palettes `.ncl`, 12 cell tables `.nce` (all `.l`) |
| `msg/` | 9 | 7 message tables `<lang>.bmg.l` (`usa`, `eng`, `fre`, `ger`, `ita`, `spa`, `jap`) and 2 fonts `lc_m.NFTR.l`, `lc_s.NFTR.l` |
| `sound/` | 1 | `sound_data.sdat.l` |
| `move/` | 3 | `child.srl`, `banner.char`, `banner.plt` (raw) |

`char/` names are `<lang><screen><name>.<ext>.l`:

- **first letter, language**: `j` Japanese, `e` English, `f` French, `g`
  German, `i` Italian, `s` Spanish; `x` = shared by all languages; `y` =
  shared by the five non-Japanese languages (each `y` file has a `j`
  counterpart for Japanese; 3 of the 11 pairs are identical, the other 8
  palettes differ in 4-39 bytes).
- **second letter, screen**: `t` top screen (loaded with the `GXS_*` sub
  engine calls), `b` bottom/touch screen (`GX_*` main engine).
- **then** a step digit for screens (`2` main menu / access-point menu, `3`
  connection list and method, `4` settings and errors, `5` options) and a
  name: `Menu`, `Ap`, `Way`, `List`, `ListBack`, `ApList`, `Error`, `Usb`,
  `Info`, `Move`, `OptMenu`, `Multi`, `None`, `Edit`, `EditAddr`,
  `ApListBack`; `Hl...` are the 20 headline bars; `Bg...`/`Obj...` are tile
  sets and palettes; `Main.nce` the cell tables.

Per language letter:

| prefix | `.nsc` | `.ncg` | `.ncl` | `.nce` | total |
|---|---|---|---|---|---|
| `e`, `f`, `g`, `i`, `s` (each) | 37 | 9 | 2 | 2 | 50 |
| `j` | 38 | 9 | 12 | 2 | 61 |
| `x` | 6 | 0 | 1 | 0 | 7 |
| `y` | 1 | 0 | 10 | 0 | 11 |

(5 x 50 + 61 + 7 + 11 = 329.) `j` has the 11 Japanese versions of the `y`
files on top of the 50 per-language ones.

### How the utility picks a language

`DWC_StartUtility(work, language, param)`; `checkParam` (`0x0211BB84`)
stores `language` (0-5) in `0x02146F8C` (`DWCi_Language`, `0x0211B7EC`) and
`param` in `0x02146F98`, and rejects language 0 without param bit 4 and any
other language with it. The game passes:

- language: game language (`0x020D0C48`) 0 English -> 1, 1 French -> 2,
  2 German -> 3, 3 Italian -> 4, 4 Spanish -> 5, 5 Japanese -> 0;
- param: from the region id `0x020D0C44` (`Game_SetRegionId`): 1 -> `0x20`,
  2 -> `0x00`, 3 -> `0x10`. USA sets region 1, EUR region 2; region 3
  (which `Game_InitLanguage` would pair with game language 5, Japanese) is
  never set by either build.

Paths in the code are written with the `j` letter (or `x`/`y`).
`DWCi_Char` (`0x02118F3C`) copies the path and replaces the letter at index
5 (after `char/`) with `"jefgis"[language]` (`0x0213E314`), except `x`
(always kept) and `y` (kept unless the language is 0, Japanese). Every
`char/` load goes through it (`DWCi_CMNlLoadResource` `0x02118F10`,
`DWCi_HLlLoad` `0x02119138`, `DWCi_STEPlChangeScr` `0x02126C30` and the
direct palette loads in the screen functions).

The message table is chosen in `DWCi_SceneInit` (`0x0211C1F8`): language 1
with `param` bit 5 (`DWCi_Flag(2)`) -> `msg/usa.bmg.l`, otherwise
`msgtables[language]` (`0x02141F74`: `jap`, `eng`, `fre`, `ger`, `ita`,
`spa`). So:

| build | languages passed | char letters loaded | message table |
|---|---|---|---|
| USA | 1 (English only) | `e`, `x`, `y` | `usa.bmg` |
| EUR | 1-5 | `e`/`f`/`g`/`i`/`s`, `x`, `y` | `eng`/`fre`/`ger`/`ita`/`spa` |
| (region 3, never) | 0 | `j`, `x` | `jap.bmg` |

`param` bit 4 (`DWCi_Flag(1)`, only for region 3) also switches the
connection-method screen (`scenesetselectw_*`) from a 3-button to a
4-button touch layout (rect tables `0x0213EB54`/`0x0213EB94`).
The low nibble of `param` (`DWCi_Entry`, `0x0211B7DC`) picks the entry
screen: 0 (this game) loads `jtTop.nsc`, 1 would start at `jtStep1.nsc`
(both are also loaded later through the step table).

### Formats inside

**The `char/` files have no NITRO-System block headers.** Despite the
`.nsc/.ncg/.ncl/.nce` extensions they are raw VRAM images that
`DWCi_CMNlLoadResource` hands whole to `GX(S)_LoadBGnChar`,
`GX(S)_LoadBGnScr`, `GX(S)_LoadBGPltt`, `GX(S)_LoadOBJ` and
`GX(S)_LoadOBJPltt`:

| ext | format | sizes (decompressed) |
|---|---|---|
| `.nsc` | BG screen, u16 per tile: bits 0-9 tile, 10 h-flip, 11 v-flip, 12-15 palette | 1536 (32x24, a full screen; 109 files), 192 (32x3 headline bar; 108), 2048 (32x32, `tNull`; 6), 2112 (32x33, `b3ListBack`; 6), 1152 (32x18, `xb4ApListBack`; 1) |
| `.ncg` | 4 bpp tiles, 32 bytes per tile | 8,416-86,272; all multiples of 32 |
| `.ncl` | 256 BGR555 colours (16 palettes of 16) | always 512; bit 15 clear in all 8,448 colours |
| `.nce` | cell table, below | 176-2,276 |

4 bpp is confirmed by the code: `initGraph` (`0x0211B8A4`) sets every
BGxCNT with bit 7 clear (16-colour) on both engines, and no cell object
sets the 256-colour bit. Screen tile indices fit their tile sets, e.g.
`eb2Ap` uses tiles up to 635 of `ebBgStep1.ncg`'s 636, `eb3Way` 631 of
`ebBgStep2`'s 632, `eb5Move` 725 of `ebBgOption`'s 726, `etStep3` 262 of
`etBgMain`'s 263. The exceptions are the headline screens `eb2HlAp` and
`eb2HlWiFi` (rows 3-23 use tiles 728-1009, but `ebBgHl.ncg` has 666) and
`etNull` (tiles 271, 272 and 313, but `etBgMain` has 263). No code writes
those tiles. The only tiles drawn at run time are the text canvases
(`DWCi_FNTlFormBgEx` `0x0212ADDC`, on BG0 of either engine), so these
cells show empty, zero-cleared VRAM (transparent). They are leftover
screen data, not run-time drawing.

`.nce` cell table (read by `DWCi_CEINlRead` `0x0212A860` /
`DWCi_CEINlSet` `0x0212A7F8`):

| offset | type | meaning |
|---|---|---|
| `+0x00 + 8i` | u16 | number of OAM objects in cell `i` |
| `+0x02 + 8i` | u16 | unknown, never read (values 4-1798, high byte non-zero only on some flipped variants) |
| `+0x04 + 8i` | u32 | offset of the cell's objects from the file start |
| ... | u16[3] | per object: OAM attr0, attr1, attr2 (copied into OAM with attr3 = 0) |

The cell count is the first offset / 8. Check: in all 12 files the object
lists follow each other with no gaps and end at the file size (`jtMain` has
2 padding bytes). Bottom tables have 96-97 cells (246-250 objects), top
tables 7 (8 for `jtMain`). OBJ tile numbers fit the `ObjMain.ncg` sizes
with the code's mapping (bottom: 1D, 128-byte units, `DISPCNT |=
0x00200010`; top: 1D, 32-byte units): e.g. `ebMain` max 653 x 128 <
83,712, `jtMain` max 442 x 32 < 14,400.

**`.bmg` message tables** (`DWCi_MSGlRead` `0x0211BC9C`, `DWCi_MSGlGet`
`0x0211BC6C`):

| offset | type | meaning |
|---|---|---|
| `+0x00` | char[8] | `MESGbmg1` |
| `+0x08` | u32 | file size |
| `+0x0C` | u32 | block count (2) |
| `+0x10` | u8 | encoding (2, UTF-16) |
| `+0x11` | 15 bytes | zero |
| `+0x20` | INF1 | `"INF1"`, u32 block size (320), u16 count (74), u16 entry size (4), u32 0, then u32 offset into DAT1 data per message |
| `+0x160` | DAT1 | `"DAT1"`, u32 block size, then the strings (UTF-16LE, NUL-terminated, `0x000A` line break, no other control codes) |

The code takes the INF1 entries at `INF1+0x10` and the string data at
`INF1 + size + 8`; message `n` is `data + entry[n]`. All 7 tables have 74
messages, sorted offsets, and decode cleanly to the block end. `usa.bmg`
differs from `eng.bmg` in 24 messages: the US version adds the support
phone number `1-800-895-1672` to the error texts, and messages 13, 36-38,
42 and 55 (the "Simple Start Wi-Fi" connection method and a "Please wait a
moment..." prompt) have text in `usa.bmg` and `jap.bmg` but are **empty
strings** in all five European tables.
`DWCi_MSGlGetEx` can overwrite one character with a digit (`'0'+n`).
Messages 0 and 1 are also the Download Play title and description of
`child.srl` (see below).

**NFTR fonts**, both always loaded by `DWCi_FNTlInit` (`0x0212AFD4`, table
`0x02142B54`) with `NNS_G2dFontInitAuto`. Header `RTFN`, BOM `FFFE`,
version 1.0, block magics stored reversed (`FNIF`, `PLGC`, `HDWC`, `PAMC`):

| font | size | cell | bytes/glyph | bpp | glyphs | encoding byte | CMAP blocks |
|---|---|---|---|---|---|---|---|
| `lc_m` | 13,388 | 11x15, baseline 13, line feed 15 | 21 | 1 | 510 | 1 (UTF-16) | `0x20-0x7E` direct, `0x3041-0x3093` and `0x30A1-0x30F6` direct (kana), `0xA2-0xFC` table, one scan list (kanji, symbols) |
| `lc_s` | 1,716 | 7x11, baseline 9, line feed 11 | 10 | 1 | 116 | 1 | `0x20-0x7E` direct, one scan list (accented Latin) |

Each font has one width block covering all its glyphs, and its code maps
reach exactly glyphs 0..n-1. `lc_m` contains every character used by all 7
message tables (51-59 distinct characters per European table, 244 in
Japanese); the blocks add up to the file size in both fonts.

**`sound_data.sdat`** (`DWCi_SNDlInit` `0x02126B94`,
`NNS_SndArcInitOnMemory`): a standard SDAT (20,960 bytes) with **no SYMB
block** (INFO, FAT, FILE only) and three files: one SSAR with **23
sequences** (the utility's sound effects; 15 distinct data offsets -- 0, 2
and 4 share one sequence and 1, 3 and 5 another, with 4 and 5 at volume
100 instead of 60), one SBNK with **16 instruments**
(14 of type 1, 2 of type 3) and one SWAR with **10 waves** (all
IMA-ADPCM, 16,000-50,400 Hz). No SSEQ, STRM, player or group entries.
`DWCi_SNDlPlay(n)` (`0x02126B5C`) is called 169 times; 168 calls pass a
constant and one picks from `{0,0,0,2}` (`0x02141CE8`), so sequences 0-3
and 6-22 are played and **4 and 5 never** (louder copies of 0 and 1).

**`move/`** is the "transfer Nintendo WFC configuration to another DS"
feature (options screen `jb5Move`, messages 26-33). `DWCi_MOVlInit`
(`0x0211BF28`) fills a Download Play registration from `0x02141EF8` and
passes it to the MB library (`DWCi_MOV_MBP_RegistFile` `0x021286A8`, then
`MB_ReadSegment`/`MB_RegisterFile`):

| offset | value |
|---|---|
| `+0x00` | `dwc:/move/child.srl` (program sent to the other DS) |
| `+0x04` | message 0 of the current table (title: "Nintendo WFC Configuration Transfer") |
| `+0x08` | message 1 (description) |
| `+0x0C` | `dwc:/move/banner.char` (icon tiles) |
| `+0x10` | `dwc:/move/banner.plt` (icon palette) |
| `+0x14` | `0x159` (GGID) |
| `+0x18` | byte set to `'1' + language` before the call; sent to the child in the parent's data-sharing frame (byte `+4`, after halfword `0xBC`, by `Parent_StepDataShare`) |

- `banner.char`: 512 bytes, 32x32 icon, 4 bpp (16 tiles); `banner.plt`:
  32 bytes, 16 BGR555 colours.
- `child.srl` (342,664 bytes) is a complete DS program with a standard ROM
  header: title `NINTENDO    `, game code `NTRJ`, maker `01`, unit 0,
  capacity byte 11, region 0, version 0; ARM9 at `0x4000`, `0x26F98`
  bytes, load `0x02000000`, entry `0x02000850`; ARM7 at `0x2B000`,
  `0x2869C` bytes, load and entry `0x02380000`; FNT of 9 bytes (root
  only), empty FAT, no overlays, no banner (offset 0); used ROM size
  `0x53A00`. The header CRC (`0x642F`) and logo CRC (`0xCF56`) are valid.
  136 bytes follow the used ROM size (start `61 63 01 00`, then
  high-entropy data; tentatively the signature block a Download Play child
  carries, not verified).
  It is the **receiving side** of the transfer: its ARM9 holds
  `DWCi_MOV_WH_*` child-side wireless strings ("Connect to Parent",
  `StartChild`, data sharing) and 7 LZ77-compressed `MESGbmg1` tables of
  6 messages (English twice, French, German, Italian, Japanese, Spanish),
  e.g. "Receiving a Nintendo WFC configuration will overwrite the existing
  configuration on this Nintendo DS. Are you sure you want to receive it?".
  The sender's own texts say the configuration is erased from the sending
  DS once transferred (message 27).

### What is loaded

All 129 path strings in overlay 5 (`0x0213E784`-`0x02142B6C`) were traced
to their loaders, and the language substitution applied for each language:
every language reaches exactly **68 `char/` files** (USA: the 50 `e`
files, 7 `x`, 11 `y`), and every one of the 329 `char/` files is named by
some language, so **no file in `utility.bin` is unreferenced by the code**.
The headline table (`0x02141C6C`, 20 entries) is indexed by its callers
with the constants 0, 1, 8, 16-19 and with setting-based values starting at
2, 5, 9 and 11, consistent with all 20 entries being shown; the top-screen step table (`0x021427AC`) names `tStep1-3`,
`tOption`, `tTop`.

Loaded per build: **USA 75 files** (68 `char/`, `usa.bmg`, both fonts, the
SDAT, the 3 `move/` files), **EUR 279** (268 `char/`, 5 European `.bmg`,
fonts, SDAT, `move/`).

### Checks

- All 342 files parse from FNT/FAT; FAT order equals data order; 339 LZ
  streams end exactly at the stored size.
- 230 screens are 1152/1536/2048/2112/192 bytes as listed, every `.ncg` a
  multiple of 32, every `.ncl` exactly 512.
- 12/12 `.nce` chains are contiguous and end at the file size.
- 7/7 `.bmg` have 2 blocks whose sizes add up to the file size, 74
  messages each.
- Both NFTR block chains end at the file size; glyph count = width entries =
  mapped codes.
- SDAT FAT entries point at `SSAR`, `SBNK`, `SWAR` magics; counts as above.
- `child.srl` header CRCs recomputed.

### USA vs EUR

`utility.bin` is byte-identical. Overlay 5 is the same code relocated
(`DWC_StartUtility` `0x0211EF58` in EUR); its 129 path strings and the
`"jefgis"` table are identical and in the same order. The only difference
in behaviour is what the game passes: USA language 1 with `param` `0x20`
(US message table), EUR language 1-5 with `param` 0.

### Unused content

See `docs/unused.md`. In both builds the 61 `j` files and `jap.bmg` are
never loaded (Japanese needs region 3), SSAR sequences 4-5 are never
played, and the Simple Start messages exist only in `usa.bmg`/`jap.bmg`.
USA in addition never loads the `f`/`g`/`i`/`s` files and the five
European tables; EUR never loads `usa.bmg`.

`tools/dwcutil.py` walks the file system, decompresses, resolves the
per-language paths and parses the BMG and cell tables
(`python3 tools/dwcutil.py build/usa/extract/files/dwc/utility.bin`).

## Demo: embedded video (VX stream) -- documented

The Download Station demo (`demo`) has no file system. Its ARM9 image
holds an Actimagine VX player (`[SDK+Actimagine:VX]`) and two `VXDS`
streams:

- stream 1 at `0x02008DE4`, 0x16698C bytes;
- stream 2 at `0x0216F770`, ending at `0x02240550`.

Sixteen zero bytes follow stream 2, up to the end of the static image at
`0x02240560`. `arm9.bin` is loaded at `0x02000000`, so the file offset is
the address minus `0x02000000`.

`VxPlayer_PlayVideo` (`0x0200120C`) opens each stream with
`Vx_CreateFromMemory(data, size, 4, 0)`: a ring of 4 decoded frames
plus one, with no looping. On every tick it reads and decodes one frame
of each stream. Stream 1 goes to the **main** engine
(`VxPlayer_GetMainBackBuffer`, VRAM A/B bitmap) and stream 2 to the
**sub** engine (`VxPlayer_GetSubBackBuffer`, sub OBJ VRAM or BG2), so
each stream is the picture for one screen. The frames were decoded by
running the real decoder in an emulator:

- stream 1 is the 3D race view (e.g. frame 150: boat race, "LAP 1/3",
  "2nd");
- stream 2 is the matching overhead track map (frames 150, 300). Its
  frame 60 is an "ACTIMAGINE video codec" logo. Audio is decoded **from
stream 1 only**, and only when `OS_GetConsoleType()` has bit
`0x40000000` or `0x80000000` set. In this build `OS_GetConsoleType`
(`0x02002F88`) is the release-library stub that stores and returns the
constant `0x82000001`, so bit `0x80000000` is always set and the audio
is always decoded and played; bit `0x40000000` is never set. The only
other users of the value are the SDK arena functions, which test bits
1-0 (memory size; 1 = 4 MB). Read with the NitroSDK console-type layout
(not provable from this binary, tentative): `0x80000000` is "NITRO"
(DS hardware) and `0x40000000` the IS-NITRO-DEBUGGER; on the other
types (the ENSATA and IS-NITRO-EMULATOR development targets) the player
would skip all audio work.

The code:

- **Container and packets** (main RAM, ARM): `VxPlayer_InitCore`
  `0x020085BC`, `VxDec_AllocBuffers` `0x020089EC`,
  `VxPlayer_SeekToKeyframe` `0x02008244`, `VxPlayer_ReadFrame`
  `0x02008330`, `VxPlayer_DecodeFrame` `0x02008090`,
  `VxPlayer_DecodeAudioBlock` `0x02007F04`, `VxPlayer_BlitFrame`
  `0x02007FF0`.
- **Decoder** (ITCM, autoload at file `0x240560` → `0x01FF8000`):
  `VxFrame_DecodeMacroblocks` `0x01FF8290`, the `VxBlock<w>x<h>_Decode`
  family `0x01FF9A3C`..`0x01FFD3DC`, `VxResidual_Decode4x4`
  `0x01FFD644`, `VxVideo_YuvToRgb555` `0x01FFDC70`, and `VxAudio_*`
  `0x01FFE1D0`..`0x01FFEACC`.
- **VLC and colour tables**: DTCM (autoload at file `0x2470A0` →
  `0x027E0000`).

Both streams have 493 frames at 256x192, 14.985 fps (32.9 s), with
stereo 32 kHz audio.

### Container header (0x30 bytes)

`VxPlayer_InitCore` reads the header into player `+4..+0x33`. It
rejects a magic other than `VXDS` and a width over 256.

| offset | type | value (stream 1 / 2) | meaning |
|---|---|---|---|
| `+0x00` | char[4] | `VXDS` | magic |
| `+0x04` | u32 | 493 | frame count |
| `+0x08` | u32 | 256 | width (multiple of 16) |
| `+0x0C` | u32 | 192 | height (multiple of 16) |
| `+0x10` | u32 | `0x000EFC2A` | frame rate, 16.16 fixed point (14.985 fps) |
| `+0x14` | u32 | 31 | **quantiser (QP)**. `VxDec_AllocBuffers` builds the 8 dequantisation words `data_02008CBC[QP % 6][i] << (QP / 6)` into decoder `+0x38..+0x57`. The table has six rows of 8 words (`{10,13,10,13,13,16,13,16}`, `{11,14,11,14,14,18,14,18}`, `{13,16,13,16,16,20,16,20}`, ...); for QP 31 this is row 1 shifted left 5. There is no per-frame or per-block QP. |
| `+0x18` | u32 | 32000 | audio sample rate |
| `+0x1C` | u32 | 2 | audio channels |
| `+0x20` | u32 | `0x1FE8` / `0x2070` | largest packet size field (`+0x30` table below), rounded up to 4: the real maxima are `0x1FE6` / `0x206E`. Two packet buffers of `this + 0x400` bytes are allocated. |
| `+0x24` | u32 | `0x16511C` / `0xCF570` | offset of the **audio codebook block**: `channels × 0xC34` bytes, copied into each channel's decoder state at `+0x8C0` (table below) |
| `+0x28` | u32 | `0x166984` / `0xD0DD8` | seek table offset |
| `+0x2C` | u32 | 1 | seek table entries |

Seek table entry: `u32 frame, u32 offset`. Both streams have one entry,
`(0, 0x30)`, and the table ends exactly at the stream end.
`VxPlayer_SeekToKeyframe` uses it to start and to rewind (`Vx_Rewind`).

Stream layout: header, the 493 packets from `0x30` packed back to back,
the codebook block, then the seek table.

### Packets (one per frame)

| offset | type | meaning |
|---|---|---|
| `+0x00` | u16 | `size`: bytes after this field |
| `+0x02` | u16 | audio blocks **per channel** in this packet (16 or 17); read by `VxPlayer_GetAudioBlockCount` |
| `+0x04` | ... | video bitstream; its length is only known by decoding it (rounded up to 2 bytes) |
| | ... | audio blocks, channel 0 and channel 1 alternating (L, R, L, R, ...) |
| | 0 or 2 bytes | zero padding, so the next packet starts 4-aligned (`size` ≡ 2 mod 4) |

The player reads 4 bytes of packet header and then `size + 2` bytes, so
each read also fetches the next packet's 4-byte header from the end of
the buffer (`VxPlayer_ReadFrame` loads `[buf + size - 2]`). Packets are
double-buffered at player `+0xD0`/`+0xD4`. The decode position at
`+0x34` starts at the video data:

1. `VxPlayer_DecodeFrame` advances it by the bytes the video decoder
   reports.
2. Each `VxPlayer_DecodeAudioBlock` call then advances it by one audio
   block (`+0x100` counts blocks, `+0x104` picks the channel).

Stream statistics:

| | video bytes | audio bytes | padding | packet headers |
|---|---|---|---|---|
| stream 1 | 1,172,848 (72-7484 per frame) | 287,192 | 496 | 1,972 |
| stream 2 | 559,516 (72-7680 per frame) | 287,192 | 536 | 1,972 |

Each frame has 320-680 audio bytes.

### Video bitstream

Bit reader (`VxBits_ReadUE` `0x01FF83FC`, `VxBits_Refill16` `0x01FF842C`,
`VxBits_ReadSE` `0x01FF8440`):

- It reads little-endian 16-bit halfwords, MSB first.
- `ue` is exp-Golomb (n zero bits, a 1, n bits). `se` maps `ue` k to
  +(k+1)/2 for odd k and −k/2 for even k.
- The bytes used are the bits read, rounded up to whole halfwords.
- The unused bits of the last halfword are 0 in every frame.

**There is no frame header and no frame type.** `VxFrame_DecodeMacroblocks`
codes all 16 × 12 macroblocks in raster order. Each frame may predict
from the last three decoded frames (decoder `+4`/`+0xC`/`+0x14` = ref0 =
previous frame, ref1 = two back, ref2 = three back; the destination is
`+0x1C`). Frame 0 is the only frame with no inter-predicted block in
either stream; apart from that, a "key frame" exists only in the seek
table.

Frame buffers:

- Y plane: 8-bit, stride 256.
- Chroma: U and V **interleaved** (U at even bytes, V at odd), 128
  pairs per row at half resolution (0x8000 bytes). Filled with `0x80`
  at allocation.

**Block tree.** Each macroblock starts as a 16x16 block. Every block
reads one `ue` mode and jumps through a handler table for its size
(`VxBlock16x16_Decode` table `0x01FF99DC`, `VxBlock16x8_Decode`
`0x01FF9E10`, ..., `VxBlock2x2_Decode` `0x01FFD39C`).

- Splits halve the width or the height, down to 2 pixels, so w, h ∈
  {16, 8, 4, 2} (16 sizes).
- Blocks with both sides ≥ 8 have 24 modes. The others have 16 modes
  (the same numbering, no residual variants; slots 8, 10, 12 and 13 are
  empty).
- Width-2 blocks have no left/right split, height-2 blocks no
  top/bottom split, and 2x2 has neither.

| mode | name | extra syntax |
|---|---|---|
| 0 | split left/right | two w/2 × h children |
| 1 | copy ref0 | – (predicted MV) |
| 2 | split top/bottom | two w × h/2 children |
| 3 | copy ref0 + DC | 5 `se`: MV x, MV y (explicit, not predicted), Y, U, V offsets; each offset is added ×2, clamped 0..255 |
| 4 / 5 / 6 | MV delta ref0 / ref1 / ref2 | 2 `se`: MV delta x, y |
| 7 | bilinear | 3 `se` (see below) |
| 8 | split left/right + residual | children, then residual over the whole block |
| 9 | copy ref1 | – |
| 10 | copy ref0 + DC + residual | as 3, then residual |
| 11 | intra | `ue` luma mode, `ue` chroma mode |
| 12 | copy ref0 + residual | residual |
| 13 | split top/bottom + residual | children, then residual |
| 14 | copy ref2 | – |
| 15 | intra 4x4 | per 4x4 luma block a mode code, then `ue` chroma mode |
| 16 / 17 / 18 | MV delta ref0 / 1 / 2 + residual | 2 `se`, residual |
| 19 | intra 4x4 + residual | |
| 20 / 21 | copy ref1 / ref2 + residual | residual |
| 22 | intra + residual | |
| 23 | bilinear + residual | |

The handler names give each mode its own function, e.g.
`VxBlock16x16_MvDeltaRef1Res` `0x01FF9840`. Where w or h is 2, the
intra (11) and intra 4x4 (15) slots are a single `ldm sp!, {pc}`
(`VxBlock16x2_IntraNone` ... `VxBlock2x2_Intra4x4None`): they read no
bits and write no pixels, so the block would keep whatever the
destination ring slot held (the frame decoded 5 frames earlier). No
block in either stream uses them.

**Motion vectors**

- Full-pel only: there is no sub-pixel interpolation and no deblocking.
- The predictor is the median of the left, top and top-right
  macroblocks' entries in the MV array (decoder `+0x34`, 4 bytes per
  MB, stride `0x48`; word = x + (y << 8)). Entries outside the frame
  (row above the top, column left of the first, top-right of the last
  column) are never written and read as 0. A word is unpacked as
  x = low byte, sign-extended, and y = (word >> 8) + 1 if x < 0, else
  (word >> 8).
- The median is taken once per macroblock: every sub-block of the
  macroblock predicts from the same (x, y) (the MV-delta copies push
  and pop it).
- Each macroblock's entry is cleared at MB start, and the copy routines
  store the MV they used (`VxMC_Copy16` `0x01FF9168`, `VxMC_Copy8`,
  `VxMC_Copy4`, `VxMC_Copy2`), so the entry ends up as the MV of the
  last copy block in the macroblock. Mode 3/10 (copy ref0 + DC,
  `VxMC_Copy16AddDC` ...) does **not** store its explicit MV.
- The source address is plain linear arithmetic (block offset + x +
  256·y), with no clamping or edge extension; no block in either stream
  reads outside its reference plane.
- Chroma uses `(mvx & ~1) + (mvy & ~1) × 128` in the interleaved plane.

**Intra** (`VxIntra_Predict` `0x01FF849C`):

- Luma modes: 0 vertical (row above repeated), 1 horizontal (left
  pixel repeated), 2 DC, 3 plane. Plane sets the bottom-right pixel to
  (P(−1, w−1) + P(h−1, −1) + 1) >> 1 (P(row, column) relative to the
  block) and then does the bilinear fill below.
- Luma DC: top = (Σ row above + w/2) >> log2 w, left = (Σ left column +
  h/2) >> log2 h; both available → (top + left + 1) >> 1. "Available"
  is by frame position only: x = 0 has no left, y = 0 no top, and the
  top-left block of the frame gives `0x80`.
- Chroma modes: 0 DC, 1 horizontal, 2 vertical, 3 plane, done the same
  way on U and V (w/2 × h/2 samples each, step 2 in the interleaved
  plane; DC rounds with + (count/2)).
- Only DC checks for missing neighbours. Vertical, horizontal, plane,
  the 4x4 modes and the bilinear corner read the row above / column to
  the left unconditionally; the streams never use them at the top or
  left frame edge.
- The two `ue` (luma mode, chroma mode) are both read before any pixel
  is written.

**Intra 4x4** (`VxIntra_Predict4x4` `0x01FF84F8`): for each 4x4 luma
block in raster order:

- 1 bit = 1 means "use the predicted mode";
- otherwise 3 bits `rem`, and the mode is `rem`, or `rem + 1` when
  `rem` ≥ the predicted mode.

The predicted mode is min(top, left); a neighbour value of 9 means "none"
and gives DC. The 9 modes (0 V, 1 H, 2 DC, 3 diag down-left, 4 diag
down-right, 5 vertical-right, 6 horizontal-down, 7 vertical-left, 8
horizontal-up) are `VxIntra4x4_*` `0x01FF8ABC`..`0x01FF90A0`. They are
the usual 4x4 directional formulas ((a + b + 1) >> 1 and
(a + 2b + c + 2) >> 2 along each direction). Diag down-left and
vertical-left always read 8 pixels above (no top-right availability
test). DC is as for luma DC: (sum of the available 4 + 2) >> 2, both
(8 + 4) >> 3, `0x80` at the frame origin.

Each 4x4 is predicted from the **predicted** pixels of the 4x4s before
it: the residual of an intra 4x4 block (mode 19) is added only after
the whole block is predicted.

Mode cache: the cache (decoder `+0x58`, 32 bytes; 25 bytes of 9 copied
from player `+0x8C` each frame) is a grid of 5-byte rows whose pointer
starts at `+0x5E` for every block: the block's 4x4 at (row r, column c)
is stored at `+0x5E + 5r + c`, its top neighbour is 5 bytes back and
its left neighbour 1 byte back. Row `+0x59..+0x5D` and the bytes left
of each row (`+0x5D`, `+0x62`, `+0x67`, `+0x6C`) are never written, so
they stay 9, and every other cell is written before it is read. In
effect the mode prediction sees only the 4x4s of the same block; any
neighbour outside the block counts as "none" (so the first 4x4 always
predicts DC, the rest of the first row predicts from the left and the
first column from the top).

**Bilinear** (`VxBilinear_*`): the bottom-right corner of luma, U and V
is coded as (P(−1, w−1) + P(h−1, −1) + 1) >> 1 + 2 × `se` (pixel above
the last column, pixel left of the last row) and stored as a byte. The
block is then filled from its top and left edges and that corner by
repeated midpoint averaging. With C the block's bottom-right value and
all averages **truncated** ((a + b) >> 1):

1. if w ≥ 2 and h ≥ 2:
   - P(h−1, w/2−1) = (P(h−1, −1) + C) >> 1 (bottom middle);
   - P(h/2−1, w−1) = (P(−1, w−1) + C) >> 1 (right middle);
   - centre P(h/2−1, w/2−1): when w = h or w/h = 4 or 1/4, it is the
     average of the bottom middle and P(−1, w/2−1) (vertical); when
     w/h = 2 or 1/2, it is the average of the right middle and
     P(h/2−1, −1) (horizontal);
   - then the four quadrants (top-left, top-right, bottom-left,
     bottom-right), each the same way with its own corner;
2. a 1-wide or 1-tall piece sets its middle to the average of the
   neighbour before it (above / left) and its end, then does each half.

Chroma does the same on the U and the V samples (step 2). Luma plane
intra (mode 3) and chroma plane intra use the same fill. In some
functions (luma 16x16, 16x8, 16x4, 8x16, 4x16, several chroma sizes and
the inline 1-wide ones) the first level uses the corner register before
it is cut to a byte, so a corner outside 0..255 would give
size-dependent results. No coded corner in either stream leaves 0..255.

**Residual** (loop `.L01FFD410` inside the `VxBlock2x2_Decode` span),
for every 8x8 in the block, in raster order:

1. `ue` → coded-block pattern via table `0x01FFD3F0`:
   `00 08 04 02 01 1F 0F 0A 05 0C 03 10 0E 0D 0B 07 09 06 1E 1B 1A 1D 17 15 18 12 11 1C 14 13 16 19`.
   Bits 0-3 are the luma 4x4s TL, TR, BL, BR; bit 4 means one U and one
   V 4x4 follow.
2. Each coded 4x4 is decoded by `VxResidual_Decode4x4` with context nC.

nC is `(left + top + 1) >> 1` from per-4x4 coefficient-count arrays:

- luma: decoder `+0x2C`, stride `0x41`;
- chroma: `+0x30`, stride `0x21`.

The borders are 0. U and V use the same predicted nC and store
`(totU + totV + 1) >> 1`. Uncoded 4x4s store 0.

Blocks with both sides ≥ 8 and no residual clear their area of both
arrays, **except** a split whose children are themselves ≥ 8 in the
split direction (16x16 split left/right or top/bottom, 16x8 split
left/right, 8x16 split top/bottom). This rule was found by running the
real ITCM decoder in an emulator; without it, parsing goes wrong.

`VxResidual_Decode4x4` is a CAVLC-style coder with its tables in DTCM:

- **coeff token**:
  - nC ≥ 8: 6-bit fixed code; total = (v >> 2) + 1, trailing ones =
    v & 3, and t1 > total means an empty block.
  - nC < 8: `0x027E00CC[nC]` picks a subtable (nC 0-1, 2-3, 4-7) and
    `0x027E00D4[nC]` its length table. The lookup is a nibble tree at
    `0x027E01A8` (16 signed bytes per node; negative = next node, −128
    invalid). The symbol is total × 4 + trailing ones.
- **total zeros**: `0x027E0060` holds peek widths for totals 1-15, then
  one pointer per total. Each table is 16 length bytes, then the value
  lookup.
- **levels**: trailing ones are 1 sign bit each. The other levels
  (suffix length `sl` from 0) are coded as follows:
  - prefix = leading zero count;
  - prefix 15: escape, 11 bits + (15 << sl);
  - otherwise `sl` bits + (prefix << sl);
  - then a sign bit;
  - magnitude = value + 1;
  - `sl` grows when the value exceeds `{2, 5, 11, 23, 47, 0x8000}[sl]`.
- **run before**: zeros left ≤ 6 use the tables at `0x027E00AC` (peek
  widths 1, 2, 2, 3, 3, 3, then pointers). Above 6, a non-zero 3-bit
  value v gives run 7 − v; otherwise the count n of leading zeros gives
  run n + 4.
- Coefficient order: the 16 scan positions are filled from 15 down to
  0: first 16 − total − total_zeros zeros, then each level (trailing
  ones first: sign bit 1 = −1, 0 = +1; then the other levels), each
  followed by its run-before zeros (no run is read after the last level
  or when no zeros are left), then the remaining zeros.
- Scan position → 4x4 grid (row-major): `0 1 5 6 / 2 4 7 12 /
  3 8 11 13 / 9 10 14 15` (zigzag). A coefficient at row r, column c is
  multiplied by dequant word `dq[c + 4·(r & 1)]` (decoder `+0x38`), as
  signed 16-bit × 16-bit (`smulbb`).
- Inverse transform: first each column, then each row, with the 1-D
  step e0 = x0 + x2, e1 = x0 − x2, e2 = (x1 >> 1) − x3,
  e3 = x1 + (x3 >> 1) → (e0 + e3, e1 + e2, e1 − e2, e0 − e3), no
  rounding in between. `(x + 32) >> 6` is added to the prediction and
  the result is clamped to 0..255 (step 1 for luma, 2 for interleaved
  chroma). The total coefficient count (not the coded flags) is what
  goes into the nC arrays.

**Colour conversion** (`VxVideo_YuvToRgb555` `0x01FFDC70`, called by
`VxPlayer_BlitFrame`): with u = U − 128 and v = V − 128,

- R = T[Y + 2v], G = T[Y − (v + (u >> 1))] (u >> 1 rounds down),
  B = T'[Y + 2u], packed R | G << 5 | B << 10;
- T is the clamp-and-shift table at DTCM `0x027E0B40`: i >> 3 for
  0..255, 0 below, 0x1F above. T' at `+0x300` holds 0x20 | (i >> 3)
  (0x20 becomes bit 15 of the word, the bitmap alpha bit), 0x3F above
  255 and 0x20 below 0. Below −256 the T' lookup runs into the top of T
  and gives 0x1F (blue 31, alpha bit clear); that needs U = 0 and
  Y ≤ 3 on a dithered pixel.
- A 2x2 ordered dither subtracts 4 from Y where x + y is odd.
- Two output rows are written per pass, with a stride of 0x200 bytes.

### Audio

Each block is 128 samples of one channel, decoded by
`VxAudio_DecodeFrame` `0x01FFE998` (which returns the block size) into
s16 PCM. The codec is a small LPC/CELP-style coder: pulse excitation,
optional pitch copy, 8-tap all-pole synthesis.

| offset | bits | meaning |
|---|---|---|
| `+0` | u16 15-9 | lag: `0x7F` = key block (`VxAudio_DecodeKeyFrame`), `0x7E` = no pitch, else pitch lag |
| | u16 8-6 | gain step index: gain = gain × step[i] >> 13 |
| | u16 5-0 | LPC codebook index 0 |
| `+2` | u16 15-14 | pulse phase (offset of the first pulse, 0-3) |
| | u16 13-12 | excitation mode (below) |
| | u16 11-6 | LPC codebook index 1 |
| | u16 5-0 | LPC codebook index 2 |
| `+4` | ... | pulse amplitudes |

| mode | block size | pulses | spacing | amplitude |
|---|---|---|---|---|
| 0 | 20 | 42: 8 halfwords × five 3-bit fields (bits 15-1); the 8 low bits gathered give 2 more 3-bit fields (bits 7-5, 4-2) | 3 samples | (2v − 7) × gain |
| 1 | 14 | 40: 5 halfwords × eight 2-bit fields | 3 samples | (2v − 3) × gain |
| 2 | 12 | 32: 4 halfwords × eight 2-bit fields | 4 samples | (2v − 3) × gain |
| 3 | 10 | 24: 3 halfwords × eight 2-bit fields | 5 samples | (2v − 3) × gain |

The sizes are at `0x01FFEA0E`. The (halfwords, spacing × 4 bytes)
pairs for modes 1-3 are at `0x01FFEA08`: (5, 12), (4, 16), (3, 20).
Mode 0 has its own code path. The excitation buffer holds 32-bit
samples.

- **Pitch**: when the lag L is not `0x7E`, `VxAudio_BuildPitchExcitation`
  `0x01FFE1F8` builds the new excitation from the previous two blocks'
  excitation (pitch part + pulses, 256 samples, older block first):
  e[n] = w[n] · h[n + 127 − L], i.e. a delay of **L + 129** samples
  (129..254; the streams use L = 0..125). The weights are (n+1)/16 for
  n = 0..6, 1/2 for n = 7..120 and (128−n)/16 for n = 121..127,
  computed as (x·k) >> 4 and x >> 1. Lag `0x7E` starts from zeros. The
  pulses are then added: gain = (step[i] · gain) >> 13 first (32-bit),
  then each pulse adds (2v − 7)·gain or (2v − 3)·gain.
- **LPC parameters** are **reflection coefficients**, Q15: k = the
  previous block's 8 k (decoder `+0x08`) + three codebook vectors
  (`VxAudio_DecodeLpcCoefs` `0x01FFE414`), in 32 bits with no clamping.
  A key block starts from the base vector (`+0xC10`) instead.
  - Step-up recursion to direct-form coefficients: for i = 1..8,
    a_j += (a_(i−j) · k_i) >> 15 for j < i (old values), a_i = k_i.
    The filter taps are −(a_j >> 1), i.e. Q14 with the sign flipped.
  - `VxAudio_LpcSynthesis` `0x01FFE5C8` is a direct-form all-pole
    filter: y[n] = (e[n]·2^14 + Σ_(j=1..8) tap_j · y[n−j]) >> 14, with
    32-bit wrap-around, and the 8-sample memory (`+0x78`) keeps the
    unclamped y.
  - Delta blocks run 4 subframes of 32 samples. The taps (not the k)
    are interpolated: mid = (new + old) >> 1, then the subframes use
    (mid + old) >> 1, mid, (mid + new) >> 1 and new (`VxAudio_SynthesizeFrame`
    `0x01FFE8F8`, `VxAudio_InterpolateLpc` `0x01FFE890`; old/new tap sets
    alternate between `+0x28` and `+0x48`). A key block uses its taps for
    all 128 samples.
  - Output is clamped to s16; the filter memory is not.
- A key block resets the gain to the initial value, clears the filter
  memory and starts its excitation from zeros (`VxAudio_ResetDecoder`,
  `VxAudio_ClearExcitation`). It does not clear the older half of the
  excitation history, which the next block's pitch copy could read; in
  both channels the block after the key block has lag `0x7E`, so that
  stale memory is never used.

Per-channel decoder state (0x14F4 bytes at player `+0xB4`, one per
channel): `+0x00` input pointer, `+0x04` output pointer, `+0x08` s32[8]
reflection coefficients, `+0x28`/`+0x48` the two s32[8] tap sets,
`+0x68` gain, `+0x6C` parity, `+0x70..+0x72` the LPC indices, `+0x73`
excitation mode, `+0x74` synthesis output pointer, `+0x78` s32[8]
filter memory, `+0xC0` and `+0x4C0` two 0x400-byte buffers of 256 s32
(older excitation, newer excitation; the parity picks the current one,
and the synthesis output goes to the first half of the other one),
`+0x8C0` the channel's 0xC34-byte codebook block. `+0x98..+0xBF` are not
used by `VxAudio_*`.

Audio codebook block (header `+0x24`), 0xC34 bytes per channel:

| offset | type | meaning |
|---|---|---|
| `+0x000` | s16[64][8] | LPC codebook 0 (index 0) |
| `+0x400` | s16[64][8] | LPC codebook 1 |
| `+0x800` | s16[64][8] | LPC codebook 2 |
| `+0xC00` | s16[8] | gain steps, Q13 (gain = gain × step >> 13): channel 0 32767, 21596, 8953, 7346, 4500, 5982, 11188, 2285; channel 1 6960, 8622, 32767, 5415, 3572, 30805, 14881, 10895 |
| `+0xC10` | s32[8] | key-block base LPC parameters (−29366, −14549, −8216, −4120, −1161, 920, 2261, 3016 for channel 0) |
| `+0xC30` | u32 | initial gain (4) |

**Sound output** (`VxPlayer_StartSound` `0x02000F48`):

- Channels 0 and 1 are locked and play looping PCM16 ring buffers, each
  of (blocks per frame + 1) × 5 = 85 blocks of 128 samples.
- Timer `0xFFB0FF / rate` (523 at 32 kHz); pan 0 (left) and `0x7F`
  (right); volume `0x7F`.
- The main loop decodes L then R blocks into the rings and flushes them
  with `DC_StoreRange`.
- `VxPlayer_SoundAlarmCallback` `0x02000F24` counts played blocks, and
  playback starts after the first 4 frames are buffered.

### Checks

Done with scripts on all 493 packets of both streams:

- The packets tile `0x30` .. codebook offset exactly.
- For **986 of 986** frames, a full syntax parse of the video plus the
  audio blocks (sizes from their mode bits) plus 0 or 2 zero bytes adds
  up to the packet size exactly.
- `+0x20` = the largest size field rounded up to 4.
- Audio: 337 frames × 17 + 156 × 16 = 8225 blocks per channel × 128 =
  1,052,800 samples = 32.90 s, against 493 / 14.985 = 32.90 s of video.
- Only blocks 0 and 1 of frame 0 (the first block of each channel) are
  key blocks. Lag counts: 2 key, 9884 no-pitch, 6564 pitch. Mode
  counts: 0 = 12101, 1 = 214, 2 = 413, 3 = 3722.
- The parser's byte counts were checked against the **real ITCM
  decoder** run in an ARM emulator (all 30 random frames tried
  matched). Decoding the frames in sequence with it (ring of 4,
  ref0/1/2 = 1/2/3 frames back, dequant from QP 31) and converting with
  the formula above gives clean pictures with correct colours, up to
  frame 300 at least. This confirms the reference order, the
  interleaved chroma and the colour formula.
- Frame 0 decodes to a black picture in both streams. 110 (stream 1)
  and 106 (stream 2) frames are pure repeats (all 192 macroblocks
  "copy ref0"), among them the frames after frame 0.

A pure-Python decoder written from these rules (audio and video) was
compared with the **real player code** (main-RAM `VxPlayer_*`, the ITCM
decoder and the DTCM tables, run under an ARM emulator and called as
`VxPlayer_PlayVideo` calls it: `Vx_CreateFromMemory(…, 4, 0)`,
`Vx_ReadFrame`, `Vx_DecodeFrame`, `Vx_DecodeAudio` L/R):

- audio: all 8225 blocks of both channels of stream 1 (1,052,800 samples
  per channel) are identical, sample for sample;
- video: all 493 frames of both streams are identical (Y and UV planes,
  byte for byte), with the 5-slot ring (frame n is decoded into slot
  (n + 1) mod 5, luma starts at 0 and chroma at `0x80`);
- colour: the RGB555 conversion is identical to the emulated
  `VxVideo_YuvToRgb555`.

The streams never read outside a reference plane, never use an edge
predictor without its neighbours, never code a bilinear corner outside
0..255 and never use the empty 2-wide intra slots, so the output does
not depend on how the heap is laid out. Not verified: real hardware
(the reference is the emulated original code).

The decoded audio is near silence for the first 1600 blocks (6.4 s)
and after block 7600 (30.4 s), with an RMS of about 4,500 in between.

### Unused / odd

- **Stream 2's audio is never played.** Its audio blocks are
  byte-identical to stream 1's in all 493 packets (287,192 bytes), and
  its codebook block equals stream 1's. The player only calls
  `Vx_DecodeAudio` for stream 1. It looks as if both screens' videos
  were encoded with the same soundtrack, which wastes about 290 KB
  (tentative reading).
- In mode-0 audio blocks, bits 1-0 of the gathered low bits are unused;
  they are 0 in all 12,101 blocks.
- The 16 zero bytes after stream 2 (`0x02240550`..`0x0224055F`) are
  padding to the end of the image.
- The seek table has only frame 0, so seeking is only "rewind".
- Block modes never used in either stream: intra (11) and intra 4x4
  (15) where w or h is 2 (empty handlers); split + residual (8, 13)
  when the children are 8 or more in the split direction (8 occurs only
  at 8x16 and 8x8, 13 only at 16x8 and 8x8) - the same splits that do
  not clear the nC arrays. Every other (mode, size) pair occurs.
- Codebook channel 0 and channel 1 tables differ, so they are per-channel
  data, not one shared table.

`tools/vx.py` parses both streams (header, packets, full video syntax,
audio blocks, codebooks): `python3 tools/vx.py build/demo/extract/arm9.bin`.
A full decoder (PCM and RGB555 frames) is in `tools/vxdecode.py` (see the
Checks): `decode_audio(stream, dtcm)`, `decode_frames(stream, dtcm, n)`.

## Prototype: embedded car/track data -- documented

The May 2004 "TEST CAR" build (`proto`) has no file system: the car and the
test track are linked into the ARM9 image (0x5D994 bytes at `0x02004000`,
file offset `0x200` in `baserom_proto.bin`, i.e. `file = addr - 0x02003E00`;
identical to `build/proto/extract/arm9.bin`). Everything from `0x02012FA8` to
the end of the image is data. `0x02012FA8-0x02031B38` is .rodata (tables,
display lists, part tables, counts); `0x02031B38-0x02061994` is .data, copied
in place by `INITi_CopyDataAndClearBss`. It holds nodes, materials, textures,
palettes and collision. Two arrays of zeroes were placed in .bss (see below).

The code that reads it:

- `NitroMain` (`0x0200E810`) sets up and draws both scenes every frame.
- `CarScene_SetupNodeMatrices` / `TrackScene_SetupNodeMatrices` (`0x02010998`
  / `0x0200FA98`) build the node matrices.
- `CarScene_DrawNodeMeshes` / `TrackScene_DrawNodeMeshes` (`0x02010C60` /
  `0x0200F518`) draw the meshes.
- `CarMaterial_Apply` / `TrackMaterial_Apply` (`0x02010D40` / `0x0200F5F8`)
  set up the material for each part.
- `Car/TrackTexture_SetImageParam` and `_SetPalette` write the texture
  registers.
- `CarTest_LoadTextures` (`0x0200F73C`) uploads textures and palettes.
- `Track_GetGroundHeight` (`0x0200EFE0`) and its helpers read the collision
  table.

The car and the track use the same record formats. Each scene has its own
tables and twin functions. There are no retail-style model headers: this is
an older exporter format.

Contents, all checked by script against the data:

| | car | track |
|---|---|---|
| nodes | 1 (`world_root`) | 1 (`world_root`) |
| mesh parts | 14 | 23 |
| display lists | 14 (670 vertices, 310 triangles) | 23 (2674 vertices, 1560 triangles) |
| materials | 14 (`DidBack` ... `carRob_Mat2`) | 23 (`ApeEye` ... `water1`) |
| textures | 13 | 21 |
| palettes | 13 | 19 |
| matrix shift (`ShiftRotLeft` n) | 0 (`0x02017118`) | 4 (`0x0201C20C`) |
| collision | - | 1464 triangles |

### Scene node (0x6C bytes)

Indexed as `table + 0x6C * i`. The code walks a first-child/next-sibling tree,
but both scenes hold only their root node. The exporter put every mesh into
`world_root`. The "14 / 23 children" in the old notes are really the root's
mesh-part counts.

| offset | type | meaning |
|---|---|---|
| `+0x00` | char[64] | name (`world_root`); never read by code |
| `+0x40` | s8 | parent index, -1 = none; never read by code |
| `+0x41` | s8 | first child, -1 = none; both walkers recurse into it first |
| `+0x42` | s8 | next sibling, -1 = none; recursed with the *parent's* matrices |
| `+0x43` | u8 | padding (0) |
| `+0x44` | u32 | node kind; meshes are drawn only when it is 1 (both roots: 1) |
| `+0x48` | s8 | mesh-part count (car 14, track 23) |
| `+0x49` | s8 | first entry in the scene's part table (0) |
| `+0x4A` | u8[2] | padding (0) |
| `+0x4C` | fx32[3] | scale X, Y, Z (applied only when not all 1.0) |
| `+0x58` | u16[3] | rotation X, Y, Z (0x10000 = full turn; `>>4` indexes the sin/cos table) |
| `+0x5E` | u16 | padding |
| `+0x60` | fx32[3] | translation X, Y, Z (applied only when not all 0) |

Mtx43_Concat(a, b, out) computes b·a in row-vector form. Applied in the code's
order (translate, rotZ, rotY, rotX, scale), a vertex is therefore scaled, then
rotated about X, then Y, then Z, then translated, then given the parent
transform. A second, rotation-only matrix is built alongside it.

After a node's first child is processed, `0x0201C204` / `0x02017120` is
searched for the node's index. That list holds `[0]`, count 1 at
`0x0201C210` / `0x02017124`. For list position k, the code loads the
rotation-only matrix (MTX_MODE 2) and `MTX_STORE`s it to slot k. It then
loads the full matrix (MTX_MODE 1), shifted left by the scene's shift, and
stores that to slot k as well. Every display list starts with `MTX_RESTORE`
of its slot, which binds DLs to nodes. With shift 4, track vertex units are
1/16 of world units. The car is drawn unshifted on top of a camera matrix
that `NitroMain` has translated to the car position and rotated by its yaw.

### Part table (2 bytes per part)

The car part table is at `0x0201712C` (14 entries) and the track part table is
at `0x0201C218` (23 entries, then 2 bytes of padding). Each entry is
`s8 material, s8 display list`. Parts are listed in material order (the
materials are sorted by name), and part i always uses material i. For each
part the draw function calls Material_Apply. If that returns 1, it DMAs the
display list to GXFIFO with `MI_SendGXCommand(3, ptr, size)`.

### Display-list table (0x24 bytes)

The car table is at `0x02032DF4` (14 entries) and the track table is at
`0x0204FB0C` (23 entries).

| offset | type | meaning |
|---|---|---|
| `+0x00` | ptr | display list (all in .rodata) |
| `+0x04` | u32 | size in bytes |
| `+0x08` | s32[3] | bounding-box max X, Y, Z (model units) -- never read |
| `+0x14` | s32[3] | bounding-box min X, Y, Z -- never read |
| `+0x20` | s32 | bounding radius from the model origin, max \|v\| (±1) -- never read |

The bounding-box fields match the VTX_16 extents exactly for all 37 lists. The
radius matches within 1, presumably because it was computed before
quantising.

**Display-list format.** The lists are standard packed GXFIFO command
streams, but every command word carries a single command plus three NOPs (for
example `0x00000040` then its parameter). This doubles the size; the retail
format packs four commands per word. All 37 lists parse to exactly their size
with the standard parameter counts. Commands used:

- `BEGIN_VTXS` (`0x40`): strips (car 53, track 449), separate triangles
  (7 / 19), quads (car 4) and quad strip (car 1).
- `MTX_RESTORE 0` (`0x14`): once per list, right after the first
  `BEGIN_VTXS`.
- `TEXCOORD` (`0x22`): s.12.4 texels; the ranges match the material's
  texture size.
- `DIF_AMB` (`0x30`): ambient 0 and bit 15 clear. Per-vertex diffuse is
  grey on the car and coloured on the track: baked vertex colour fed into
  the lighting.
- `NORMAL` (`0x21`).
- `VTX_16` (`0x23`).
- `END_VTXS` (`0x41`).

Before each `VTX_16`, `TEXCOORD`, `DIF_AMB` and `NORMAL` are emitted in that
order, and only when their value changed. Positions are s16 model units
(fx 4.12).

### Material (81 = 0x51 bytes, not aligned)

The car materials are at `0x02033BEC` (14 entries) and the track materials are
at `0x02052248` (23 entries). The fields are signed bytes.

| offset | type | meaning |
|---|---|---|
| `+0x00` | char[64] | name (`DidBack`, `carRob_Mat2`, `Cliff1`, `lambert4`, ...); never read by code |
| `+0x40` | s8 | lit: 1 -> POLYGON_ATTR light mask (car: light 0, track: lights 0+1), else none. All 1 |
| `+0x41` | s8 | faces: 0 -> both, 1 -> back, 2 -> front (POLYGON_ATTR bits 6-7). All 2 |
| `+0x42` | s8 | alpha 0-31 (31 except `Rainbow` 24, `Waterfall1` / `water1` 23) |
| `+0x43` | s8 | 1 = wireframe (alpha forced 0). The part is skipped when `+0x43` and `+0x42` are both 0. All 0 |
| `+0x44` | s8 | palette index, -1 = none (no PLTT_BASE write) |
| `+0x45` | s8 | texture index, -1 = untextured (TEXIMAGE_PARAM 0) |
| `+0x46` | s8 | S wrap: 0 clamp, nonzero repeat, 2 repeat+flip |
| `+0x47` | s8 | T wrap: as `+0x46` (all 1/1 when textured, 0/0 when not) |
| `+0x48` | s8[3] | diffuse R, G, B (5-bit) -> DIF_AMB, with bit 15 "set vertex colour" (25, 25, 25; `lambert1` 12) |
| `+0x4B` | s8[3] | ambient R, G, B -> DIF_AMB high half (all 0) |
| `+0x4E` | s8[3] | specular R, G, B -> SPE_EMI low half (16 or 0); emission is always 0 |

POLYGON_ATTR is `light | faces<<6 | 0x800 | alpha<<16`, with polygon ID 0 and
modulation mode. A per-vertex `DIF_AMB` in a display list overrides the
material's diffuse from that vertex on.

### Texture record (0x20 bytes)

The car records are at `0x02032C54` (count `0x0201711C` = 13) and the track
records are at `0x0204F86C` (count `0x0201C208` = 21).

| offset | type | meaning |
|---|---|---|
| `+0x00` | s8 | exporter format 0-5 -> GX format 2-7 (`TexFormat_ToGx`): 0 4-colour, 1 16-colour, 2 256-colour, 3 4x4-compressed, 4 A5I3, 5 direct |
| `+0x01` | u8 | padding: 0 in all 34, never read |
| `+0x02` | s16 | width (8-512 -> TEXIMAGE_PARAM size S) |
| `+0x04` | s16 | height (size T) |
| `+0x06` | u16 | padding: 0 in all 34, never read |
| `+0x08` | ptr | texel data |
| `+0x0C` | u32 | texel size in bytes (VRAM cursor step) |
| `+0x10` | ptr | 4x4 palette-index data: uploaded to slot-1 VRAM at `vram/2 + 0x20000` for format 3 only. All 0 |
| `+0x14` | u32 | its size (0) |
| `+0x18` | u32 | VRAM offset, filled in by `CarTest_LoadTextures` (0 in the image) |
| `+0x1C` | u32 | 0 -> colour 0 transparent (TEXIMAGE_PARAM bit 29), 1 -> opaque |

Formats used:

- car: 256-colour ×7, 16-colour ×3, 4-colour ×3.
- track: 256-colour ×16, 16-colour ×2, direct ×3.

Formats 3 and 4 are never used.

Sizes agree with width × height × bpp for every texture except one. Pixel
indices stay below the palette's colour count for every paletted texture
(highest index vs colours: for example `Cliff1` 242/248, `DidEyes` 156/160).

Textures are uploaded in table order from VRAM offset `0x1000`: car first,
then track. The image ends at `0x13AC0`.

### Palette record (0xC bytes)

The car records are at `0x02032448` (count `0x02017128` = 13) and the track
records are at `0x0204EC68` (count `0x0201C214` = 19).

| offset | type | meaning |
|---|---|---|
| `+0x00` | ptr | BGR555 colours |
| `+0x04` | u32 | size in bytes. Trimmed to the colours used, so not 2^n: 0x50, 0x1F0, ... Sizes 4 and 8 are padded to 16 in VRAM |
| `+0x08` | u32 | palette VRAM offset, filled in at load. `SetPalette` writes it `>>4`, or `>>3` for 4-colour textures, to PLTT_BASE |

Palettes are uploaded from offset `0x1000`, car then track, ending at
`0x2160`.

### Collision triangle (0x48 bytes)

The table is at `0x0203405C`: 0x5B8 = 1464 entries, ending at `0x0204DC1C`.

| offset | type | meaning |
|---|---|---|
| `+0x00` | s32[3] | vertex 0 (model units, same as track VTX_16; the code shifts them `<<4`) |
| `+0x0C` | s32[3] | vertex 1 |
| `+0x18` | s32[3] | vertex 2 |
| `+0x24` | fx32[3] | unit face normal; never read |
| `+0x30` | s32[3] | bounding-box centre. X and Z are read by `CollTri_IsNearXZ`; Y is never read |
| `+0x3C` | s32 | plane distance, -n·v; never read |
| `+0x40` | s32 | max(X, Z) half-extent; `CollTri_IsNearXZ` does a square test with `|dx|, |dz| < r<<4` |
| `+0x44` | s32 | 0 (padding) |

`Track_GetGroundHeight(pos)` handles the ground test:

- It casts a ray from `(x, y+0x400, z)` towards `(x, y-0x10, z)` against each
  triangle that passes the XZ test, using double-sided Möller-Trumbore in
  `Ray_IntersectTriangle`.
- It returns `y + 0x400 - t` for the *first* hit in table order and stores the
  index at `0x0206224C`.
- If nothing is hit, it prints `Intersection not found` and returns `y`.

Debug overlay in `NitroMain`:

- SELECT toggles it.
- It draws all 1464 triangles with `CollTri_DrawDebug`: red, alpha 24, both
  faces, and the hit triangle green.

Checks:

- **Mesh match:** all 1464 triangles are, as vertex sets, triangles of track
  display lists 2-21, in DL order with every triangle included. Only DL 0
  (`SkySimple`, 40 triangles), DL 1 (`lambert4`, 2) and DL 22 (`water1`, 54)
  have no collision.
- **Centre and radius:** match within ±1 for all 1464.
- **Normal:** matches the normalised (v1-v0)×(v2-v0) for 1336 triangles. The
  other 128 hold a placeholder (0, 4096, 0). Winding is not consistent: about
  half the true normals point down. The ray test does not care.
- **Plane distance:** matches -n·v within ±3 for 1318 of the 1336.

### Other tables

| address | size | meaning (reader) |
|---|---|---|
| `0x02012FA8` | 0x10 | SDK texture-palette VRAM address table (`GX_BeginLoadTexPltt`) |
| `0x02012FB8` | 0x60 | SDK texture VRAM table, 16 × 6 bytes (`GX_BeginLoadTex`) |
| `0x02013018` | 0x4000 | 4096 × (s16 sin, s16 cos), 1.0 = 4096. Exactly `round(4096·sin/cos(2πi/4096))` for all entries (`Mtx43_Rot*`, camera in `NitroMain`) |
| `0x02017018` | 0x100 | MSL ctype table (`printf_parse_format`) |
| `0x0201C1BC` | 0x14 | vehicle params passed to `Car_Init`: char[16] name `"TEST CAR"` (padded with 7 spaces, then NUL; never read), then a pointer to the tuning block (read by `Vehicle_Init` and `Vehicle_CopyTuning`) |
| `0x0201C1D0` | 0x34 | vehicle tuning, 13 s32; see "Vehicle tuning" below |
| `0x02031FF8` | 4+4 | START latch, clear-colour index (5) (`CarTest_UpdateClearColor`) |
| `0x02032000` | 12 | clear colours u16[6]: black, grey `0x294A`, white, red, green, blue `0x7C00` |
| `0x0203200C` | 12+12 | camera look-at target (0, 0, 1.0), overwritten every frame; camera up (0, 1.0, 0) |
| `0x02032024` | 0xA0 | `Intersection not found` and the four `End addr for car/track image (palette) %x` strings |
| `0x0204DC1C` | 0xA00 | physics sine table: 1280 s16, 1024 steps per turn, 1.0 = 0x4000 (max error 1). Index `angle>>16`; `0x0204DE1C` (+256 entries) is used as cosine (`Vehicle_SimulateModel0/1`) |
| `0x02061990` | 4 | static-initialiser table (just the NULL terminator) |

### Vehicle tuning (0x34 bytes at `0x0201C1D0`)

`Vehicle_UpdateModel0` calls `Vehicle_CopyTuning` every step. It copies the
block to `0x02062374` and passes the copy to `Vehicle_SimulateModel0`. If
the vehicle's scale `+0x88` is not 1.0 (16.16), the step first multiplies
`+0x00`..`+0x1C` and `+0x30` of the copy by it. Only `Vehicle_Init` writes
`+0x88`, and it writes `0x10000`, so the scaling never runs. The copy is
redone every step, so the scaling would not compound.

`NitroMain` calls `Vehicle_Update(veh, throttle, steer, flags 0, dt 1)`
once per frame:
- throttle: A = `+0x10000`, B = `-0x10000`, else 0;
- steer: Left = `+0x10000`, Right = `-0x10000`, else 0.

The step keeps two yaw angles. The facing `+0x18` is what
`Vehicle_GetYaw` returns and what is drawn. The direction of travel `+0x1C`
is the angle the velocity uses. Angles use 2^26 units per turn: the top 10
bits index the 1024-step physics sine table, and `NitroMain` takes `>>10`
as the 16-bit draw angle. Speed `+0x28` is in position units per frame:
position `+= speed·sin/cos(travel)` each frame. `NitroMain` draws the car
at position `>>4`, so 16 position units are one fx32 LSB (1.0 = 0x1000) of
the car's draw translation.

| offset | value | meaning (`Vehicle_SimulateModel0`) |
|---|---|---|
| `+0x00` | 28672 (`0x7000`) | top forward speed: forward speed is clamped to `[0, this]`. Also the steering reference: the forward turn rate is `steer · 16·min(speed, this/4) / this` (16.16), so full input reaches `0x40000`/frame (1.41°) at speed 7168. The grip rate falls from `+0x08` to `+0x0C` between speed 0 and `this/16`. The slide term below divides by `this/2` |
| `+0x04` | 8192 (`0x2000`) | top reverse speed: reverse speed is clamped to `[-this, 0]`. Reverse turn rate is `steer · 16·speed / this` with the sign inverted. It reaches the `+0x08` limit at speed -2816 |
| `+0x08` | 360448 (`0x58000`, 1.93°/frame) | maximum turn rate. It clamps the steer input and the resulting facing change per frame. It is also the grip rate at a standstill. Full forward input stops at `0x40000`, so with these values the limit bites only in reverse |
| `+0x0C` | 163840 (`0x28000`, 0.88°/frame) | grip, the rate at which the direction of travel turns towards the facing at speed 1792 and above. Slip angles up to this value are not corrected at all (dead zone). Model 0 only |
| `+0x10` | 675 | acceleration, per frame: throttle is clamped to this in the direction of motion. 0 to top speed takes 43 frames. The same value drives B from a standstill and in reverse |
| `+0x14` | 509 | braking deceleration, per frame: B while moving forward, or A while reversing. Top speed to 0 takes 57 frames |
| `+0x18` | 90 | rolling drag, per frame, applied only with no throttle and no slide: coasting from top speed takes 319 frames |
| `+0x1C` | 158 | sliding friction, per frame: while the car slides, the throttle is cancelled and speed drops by this. The step also uses ×4 for the tipped-over state and ×2 as the decay of the push `+0x184`, but nothing can trigger either in this build |
| `+0x20` | 0 | never read |
| `+0x24` | 16384 (`0x4000`) | never read |
| `+0x28` | 25600 (`0x6400`) | never read |
| `+0x2C` | 0 | flags. Bit 0 = steering not scaled by speed: the steer input, clamped to ±`+0x08`, is the turn rate even at a standstill. With bit 0 set, `Vehicle_Init` calls `Vehicle_SetModel(2)`, which also selects model 0. Other bits are never read |
| `+0x30` | 16384 (`0x4000`, 0.25 in 16.16) | slide oversteer gain. While sliding, the facing turns further by `g` and the direction of travel by `g/2` each frame, where `g ≈ slip · speed/+0x00 · this / 2^19`. At top speed `g` is about slip/27 with these values (integer truncation makes it larger than slip/32). The feedback is positive, so the slide becomes a spin. Model 0 only |

The car slides when the slip angle (facing minus travel, `+0x20`) exceeds a
hard-coded `0x3C0000` (21.1°). Flags bit 4 would force a slide and double
the steering, but `NitroMain` passes flags 0. While sliding:
- steering is halved;
- the grip rate is divided by `16·|slip|/0x280000`;
- holding B at speed adds `(|slip| - rate)/16` to the grip rate.

With these values, holding full steer at top speed turns the facing at
0x40000 and the travel at 0x28000 per frame. The slip grows by 0x18000 per
frame and passes the threshold after about 40 frames, and the car then
spins out.

Gravity is not in the block. It is a constant `0x4CCC00` per frame,
subtracted from the vertical velocity `+0x38` while airborne. Height `+0x14`
is clamped to the floor `+0x7C`, which `NitroMain` sets to 0. The track
height from `Track_GetGroundHeight` is used only for drawing.

`Vehicle_SimulateModel1` reads `+0x00`-`+0x14`, `+0x18`, `+0x1C` and `+0x2C`
in the same way. It only scales `+0x0C` and `+0x30` and never uses them:
there is no slip, and the travel direction equals the facing. Its divide
is true 16.16 (model 0's helper returns 16× too much), so its forward turn
rate is 1/16 of model 0's (at most `0x4000`/frame). Nothing selects model 1:
`Vehicle_SetModel` is called only with 0 (`NitroMain`, `Vehicle_Init`) or 2
(`Vehicle_Init`, tuning bit 0), and both pick model 0.

### Region map `0x02012FA8-0x02061994`

The map was built by a script from the tables above. It covers every byte;
the only gaps are 2+2+1 alignment zero bytes.

| range | content |
|---|---|
| `02012FA8-02013018` | SDK VRAM tables |
| `02013018-02017018` | sin/cos table |
| `02017018-02017118` | MSL ctype |
| `02017118-0201712C` | car scalars: shift, tex count, slot list [0], slot count, palette count |
| `0201712C-02017148` | car part table |
| `02017148-0201C1BC` | car display lists 0-13 (stored by size: DL 8, 11, 9, 6, 0, 1, 3, 4, 13, 2, 12, 7, 5, 10) |
| `0201C1BC-0201C204` | vehicle params + tuning |
| `0201C204-0201C218` | track scalars: slot list [0], tex count, shift, slot count, palette count |
| `0201C218-0201C248` | track part table (+2 pad) |
| `0201C248-02031B38` | track display lists 0-22 (by size, DL 2 first ... DL 14 last) |
| `02031B38-02031FF8` | SDK/MSL .data: IRQ table, exception strings, 3 FILEs, locale, printf strings, `__two_exp` digits |
| `02031FF8-020320C4` | clear colours, camera vectors, debug strings |
| `020320C4-0203225C` | car palettes 2, 6, 1, 7, 12, 9, 4, 5; car tex 1 texels; palettes 0, 8 |
| `0203225C-020322C8` | car node `world_root` |
| `020322C8-02032448` | car tex 9, 7, 12 texels |
| `02032448-020324E4` | car palette table |
| `020324E4-020328E4` | car tex 4, 5, 10, 11 texels |
| `020328E4-02032C54` | car palettes 10, 11, 3 |
| `02032C54-02032DF4` | car texture table |
| `02032DF4-02032FEC` | car DL table |
| `02032FEC-02033BEC` | car tex 0, 3, 8 texels |
| `02033BEC-0203405A` | car materials (+2 pad) |
| `0203405C-0204DC1C` | collision triangles |
| `0204DC1C-0204E61C` | physics sine table |
| `0204E61C-0204E83C` | track palettes 7, 13, 14, 12, 15, 6, 17, 1, 8 |
| `0204E83C-0204E8A8` | track node `world_root` |
| `0204E8A8-0204EC68` | track palettes 5, 11; tex 7 texels; palettes 16, 10, 18 |
| `0204EC68-0204ED4C` | track palette table |
| `0204ED4C-0204F46C` | track palettes 0, 3, 4, 9, 2 |
| `0204F46C-0204F86C` | track tex 1, 15 texels |
| `0204F86C-0204FB0C` | track texture table |
| `0204FB0C-0204FE48` | track DL table |
| `0204FE48-02052248` | track tex 8, 9, 12, 14, 16, 17, 20, 0, 5 texels |
| `02052248-02052990` | track materials (+1 pad) |
| `02052990-02061990` | track tex 2, 4, 10, 13, 18, 19, 3, 11, 6 texels (6: grass 128×128 ends the area) |
| `02061990-02061994` | static-init table |

Within each object file, the objects appear in order of increasing size:
- car .data at `020320C4-0203405A`;
- track .data at `0204E61C-02061990`;
- both display-list blocks.

This suggests separate car, collision and track source files. The ordering is
tentative as an explanation, but it is reliable for locating objects.

The labels `data_02024C6C`, `data_02030406`, `data_02041D04`,
`data_02060708` and `data_0206090C` in the asm are false pointers inside
display-list, collision and texel data. Nothing points there.

### Unused and odd

- **Unused data blocks:** none. Every display list, material, texture,
  palette and collision triangle is reached from the code.
- **Fields the code never reads:**
  - node names and parent indices;
  - material names;
  - DL bounding boxes and radii;
  - texture `+0x01`, `+0x06`, and the 4x4 second-part fields (always 0);
  - the collision normal, centre Y, plane distance and `+0x44`.
- **Dead options:**
  - material `+0x41` values 0 and 1 (all 2), `+0x43` (wireframe, all 0) and
    the S/T flip value 2;
  - texture formats 3 and 4 (so the 4x4 two-part upload never runs);
  - 4-byte palettes.
- **Tree support:** the tree walk and the matrix-slot list exist, but each
  scene has a single node and a single slot.
- **Clear colours:** colours 0-4 are unreachable. `CarTest_UpdateClearColor`
  resets the index when it is above 5 but never increments it, so the
  background is always entry 5, blue `0x7C00`.
- **Physics model 1 is unreachable:** `Vehicle_SetModel` is only called
  with 0 or 2, and both pick model 0. Tuning `+0x2C` bit 0, which is 0, only
  turns off speed-scaled steering. `Vehicle_SimulateModel1` is a simpler,
  slip-free variant.
- **Unused tuning:** `+0x20`, `+0x24` and `+0x28` (0, 0x4000, 0x6400) are
  copied but never read. The vehicle scale `+0x88` is always 1.0, so the
  scaling never runs.
- **Dead physics paths:** the tipped-over state, the push `+0x184`, the
  jump `+0x188`, the yaw kick `+0x18C`, the position kicks
  `+0x190`-`+0x198` and flags bit 4 are all present. Nothing in the
  prototype sets them: they are only zeroed or decayed.
- **Yaw wrap:** both models wrap the facing and travel angles by
  `0x3FF0000` instead of `0x4000000`. Each wrap therefore jumps 1/1024 of
  a turn.
- **All-zero textures in .bss:** car textures 2 (`Didcarblue`) and 6
  (`DidRed`) are 16×16 4-colour arrays of zeroes. The linker placed them in
  .bss at `0x020622B0` / `0x02062270`, so the image holds no texels for them.
  They render as palette colour 0 (blue `0x6C00`, red `0x001F`).
- **`lambert4` texture mismatch (tentative):** track texture 17 (`lambert4`,
  32×32) is tagged format 5 (direct, 16-bit), but holds only 0x400 bytes and
  has a 32-colour palette (15). The bytes look like A3I5: alpha and index
  rise together towards the centre, like a glow. As direct colour, the
  hardware would read 0x400 bytes of the next texture. The exporter's table
  has no A3I5 code, which probably explains the mismatch. `lambert4` is DL 1:
  one quad high above the track at y ≈ 2700-10300, with no collision.
- **`lambert1` (DL 2):** a single untextured triangle. It is the same
  triangle as collision entry 0.
- **`Mat2` (DL 8, 7 triangles):** the other untextured track material.

### Parser

`tools/proto_models.py` decodes all of the above from the prototype ARM9
image (`python3 tools/proto_models.py build/proto/extract/arm9.bin`): car 1
node, 14 parts, 310 triangles; track 1 node, 23 parts, 1560 triangles; 1464
collision triangles.
