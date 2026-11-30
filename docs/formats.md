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

## `game/*.lev` -- structure known

Level/scene manifests. Two consecutive lists, each a little-endian `u16`
count followed by that many `u16` values:

1. asset IDs to load from `game/assets.bin` (USA max ID `0x1511`);
2. a second set of small IDs (0-0x11E), most likely object/behaviour
   types to instantiate. Empty for menus and cutscenes.

All 148 `.lev` files in USA and EUR parse exactly this way with no
trailing bytes. Example: `LEVEL_TEXT_MENU.lev` = `01 00 0a 03 00 00`
(one asset, 0x030A; no objects).

## `game/assets.bin` -- partially known

17 MB archive holding nearly all graphics/models. Header starts with a
`u32` entry count (USA: `0x8C7` = 2247) followed by the sorted `u16`
asset IDs; the offset/size table follows (to confirm). Needed for the
asset extractor.

## `game/sound_data.sdat` -- standard

Standard NitroSDK SDAT (SSEQ/SBNK/SWAR/STRM); readable by existing tools.
The specific unused entries still need to be catalogued.

## `game/2264.bin`, `game/2265.bin` -- likely graphics

`2265.bin` is 32 bytes = 16 BGR555 colours (a palette); `2264.bin` is 512
bytes, which fits 16 tiles of 4bpp graphics. Probably a small icon.

## `dwc/utility.bin` -- Nintendo library data

Data file used by the Nintendo Wi-Fi Connection setup utility (shipped by
many DS games). Not game-specific.

## Demo: embedded video

The Download Station demo has no filesystem; the ARM9 binary contains an
Actimagine VX video player (`[SDK+Actimagine:VX]`, `VXDS` magic) and the
compressed stream itself: everything from 0x02008DE4 to the end of the
static image (0x02240560), with `VXDS` headers at 0x02008DE4 and
0x0216F770 (both: 0x1ED = 493 frames, 256x192). The player code is the
0x02000000-0x02008B10 range plus ITCM. `config/demo/data_arm9.txt` marks
the stream as data so it is `.incbin`'d, not disassembled.
