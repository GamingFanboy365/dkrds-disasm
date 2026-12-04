# File formats

Everything you see and hear in Diddy Kong Racing DS comes out of a handful of files on the cartridge. This page is a
friendly map of them: what each file is, what kinds of data live inside, and which tool in the repository turns
them into something you can open on a computer. Every format is fully documented; the detailed byte-by-byte
descriptions are in [`formats.md`](../docs/formats.md).

| | |
|---|---|
| Type | Technical overview |
| Files on the cartridge | 151: `game/assets.bin`, 146 `game/*.lev`, `game/sound_data.sdat`, `game/2264.bin`, `game/2265.bin`, `dwc/utility.bin` |
| Biggest file | `assets.bin`: 17.1 MB (USA), 17.6 MB (Europe) |
| Assets in the archive | 2,247 (USA), 2,305 (Europe) |
| Main extractor | `tools/extract_assets.py` |
| Asset IDs | `0x0006`-`0x1511` (USA) |

## In the game

### The files on the cartridge

- **`assets.bin`, the big archive.** Almost everything graphical is in here: 3D models, track models, textures,
  animations, 2D sprites, backgrounds, fonts, text in every language, cutscene camera work, object layouts and T.T.'s
  ghost recordings. Each item has a number, its **asset ID**, and many are compressed.
- **The level files (`.lev`).** One per scene: a list of the asset IDs to load and a list of the sound effects to
  load. They are tiny; the smallest, the text menu, is six bytes. See [Engine](Engine.md).
- **`sound_data.sdat`, the sound archive.** All 126 pieces of music and 291 sound effects and voice lines, in
  Nintendo's standard DS sound format. Every item still has its original name, such as `TUNE_WALRUS_COVE_LITE` or
  `SE_HiImTimber`. See [Music](Music.md).
- **`2264.bin` and `2265.bin`.** The 32x32 icon (a Diddy Kong head on blue) that other consoles see when you host a
  [Download Play](Download_Play.md) game, and its colours.
- **`dwc/utility.bin`.** Nintendo's own Wi-Fi setup screens, with their graphics, messages, font and sounds in several
  languages.

### What is inside the archive

| Kind of data | What it is | Count (USA) |
|---|---|---|
| 3D models | characters, karts, props, menu models; skinned or rigid, with their own textures | 374 |
| Track worlds | the track, hub, arena and boss models, cut into sections with visibility and collision information | 44 |
| Animations | skeletal animation clips for characters | 275 (plus 46 dead ones) |
| Texture bundles | sets of named textures and palettes | 26 |
| Sprites | HUD, menus, logos, portraits, drawn with the DS's hardware sprites | about 590 sets |
| Backgrounds | tile maps for menus, title screens and the track maps on the bottom screen | 91 screens |
| Palettes | colour tables | 364 |
| Text tables | all the game's text, one table per language | 5 (Europe 6) |
| Object layouts | where every object, checkpoint, path and camera sits in a level | 65 |
| Cutscene shots | baked camera and character animation for each shot of a cutscene | 61 |
| Ghosts | T.T.'s Time Trial runs, stored as button presses | 72 (plus 10 old ones) |
| Billboards | flat pictures that always face the camera: trees, balloons, flowers, signs | 47 |
| Fonts | glyph sheets | 5 |

### The other builds

- The **Download Station video demo** has no files at all: two compressed videos (one per screen) and a video player
  are packed straight into its program.
- The **2004 prototype** also has no files: its kart and test track are built into the program in an older format.
  See [Prerelease](Prerelease.md).

### Getting at the data

The repository contains no game data. With your own copy of the game you can run `make extract` and then
`make assets`, which writes out the textures as PNG images, the models, tracks and animations as glTF and OBJ files
(with the game's own vertex colours), the sprites and backgrounds as images, the text, the object layouts, the
sounds as WAV files and the music sequences. Previews of every model are rendered from five angles.

## Technical details

For ROM hackers and the curious:

| Format | Where documented | Tool |
|---|---|---|
| ROM container, code modules, overlays | [`formats.md`](../docs/formats.md#rom-container-all-versions----documented) | `tools/nds.py`, `tools/extract.py`, `tools/rombuild.py` |
| `.lev` manifests (u16 count + asset IDs, u16 count + sound-effect IDs) | [`formats.md`](../docs/formats.md#gamelev----documented) | `tools/scenes.py` |
| `assets.bin` container (u32 count, sorted u16 IDs, 8-byte offset/size entries; 8-byte entry header: flags, type, unpacked size) | [`formats.md`](../docs/formats.md#gameassetsbin----container-documented) | `tools/assets.py` (`list`, `stats`, `classify`, `dump`) |
| Type `0x18` models, `0x9A` worlds, `0x2E` animations, `0x0C` texture bundles, `0x17` dead clips | [`formats.md`](../docs/formats.md#inside-the-asset-types) | `tools/assets.py` (`models`, `worlds`), `tools/modelview.py` |
| Ghost records | [`formats.md`](../docs/formats.md#ghost-records-track-recordings-type-0x00-1276-bytes) | `tools/assets.py` |
| Cutscene animations | [`formats.md`](../docs/formats.md#cutscene-animations-type-0x00-cutscene-set----documented) | `tools/extract_assets.py` |
| Billboard quads | [`formats.md`](../docs/formats.md#billboard-quads-type-0x00-graphics-block-47----documented) | `tools/extract_assets.py` |
| Fonts | [`formats.md`](../docs/formats.md#fonts-assets-0x005e-0x005f-0x0060-0x0f02-0x11f4----documented) | `tools/extract_assets.py` |
| Backgrounds (BG table, metatiles, tilemaps, tile sets) | [`formats.md`](../docs/formats.md#backgrounds) | `tools/extract_assets.py` |
| Sprite cell sets (4bpp and 8bpp) | [`formats.md`](../docs/formats.md#sprite-cell-sets) | `tools/extract_assets.py`, `tools/sprite_palettes.py` |
| Text tables (`0x030A`-`0x030F`) | [`formats.md`](../docs/formats.md#text-tables-assets-0x030a-0x030f) | `assets.parse_text` |
| Object placements (records, link blocks, spawn groups) | [`formats.md`](../docs/formats.md#object-placements) | `tools/extract_assets.py` |
| `sound_data.sdat` (standard NitroSDK SDAT: SSEQ, SSAR, SBNK, SWAR) | [`sound.md`](../docs/sound.md) | `tools/sdat.py` |
| `2264.bin`/`2265.bin` (banner-icon format) | [`formats.md`](../docs/formats.md#game2264bin-game2265bin----a-32x32-icon-documented) | `tools/extract_assets.py` |
| `dwc/utility.bin` | [`formats.md`](../docs/formats.md#dwcutilitybin----nintendo-library-data----documented) | `tools/dwc_export.py` |
| Demo VX video streams | [`formats.md`](../docs/formats.md#demo-embedded-video-vx-stream----documented) | `tools/vx.py`, `tools/vxdecode.py`, `tools/demo_export.py` |
| Prototype car and track | [`formats.md`](../docs/formats.md#prototype-embedded-cartrack-data----documented) | `tools/proto_models.py`, `tools/proto_export.py` |

- **Compression.** The entry header's low four flag bits select the DS BIOS formats: 2 LZ77, 1 Huffman, 4 RLE, 0
  none (`AssetSet_Decompress`). Bit 15 is a build-tool flag the game never reads.
- **Asset type numbers** are a build-tool tag: no code reads the type halfword. The six types are `0x00` (the many 2D
  and data formats: palettes, sprite cells, tilemaps, ghosts, text, placements, cutscenes, billboards, fonts),
  `0x0C` texture bundles, `0x17` dead animation clips, `0x18` models, `0x2E` animation clips, `0x63` one model and
  `0x9A` world geometry.
- **Two headerless entries:** `0x08D8`/`0x08D9` are raw copies of `2264.bin`/`2265.bin`.
- **Texture formats** are the DS hardware ones (A3I5, 4/16/256-colour, 4x4-compressed, A5I3, direct colour); textures
  in bundles are found by name hash (`TextureBundle_Register`).
- **Extraction.** `tools/extract_assets.py <ver> [out]` (or `make assets`) writes `raw/`, `index.csv`, `textures/`,
  `models/` (glTF with the baked vertex colours; skinned models rigged with every clip that fits), previews and
  GIFs, `sprites/`, meta-sprites as JSON, `backgrounds/`, text, placements, palettes, WAV samples and sequences.
  `tools/asset_usage.py` classifies every asset as live, orphan or unloadable.
- **Wiki export.** `tools/wiki2mediawiki.py` converts these pages to MediaWiki.

## See also

- [Engine](Engine.md), [Glossary](Glossary.md), [Versions](Versions.md)
- [Unused content](Unused_content.md) (assets the game can never load)
