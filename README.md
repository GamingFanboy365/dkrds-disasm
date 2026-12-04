# Diddy Kong Racing DS disassembly

A matching disassembly of **Diddy Kong Racing DS** (Rare, 2007) for the
Nintendo DS, covering four builds:

| key | build |
|---|---|
| `usa`   | Diddy Kong Racing DS (USA), `AWDE` |
| `eur`   | Diddy Kong Racing DS (Europe) (En,Fr,De,Es,It), `AWDP` |
| `demo`  | Diddy Kong Racing DS - Video (USA) (DS Download Station multiboot demo) |
| `proto` | `NitroDefault.bin`, a May 2004 "TEST CAR" prototype (IS-NITRO image) |

Every code module (ARM9 static binary + ITCM/DTCM autoloads, all ARM9
overlays, ARM7) is disassembled into GNU-as source that reassembles
byte-for-byte, and the ROMs rebuild to the original SHA-1s.

## Progress

<!-- progress:start -->
**Project completion: 100.0%** `####################`

| Version | Overall | Matching rebuild | Functions named | File formats documented | Bytes decoded as code | Raw-encoded insns |
|---|---|---|---|---|---|---|
| USA (AWDE) | **100.0%** `####################` | 100% (10/10 modules) | 100.0% (11718/11718) | 100% | 69.4% (0x13372a/0x1bb534) | 0 |
| Europe (AWDP) | **100.0%** `####################` | 100% (10/10 modules) | 100.0% (11741/11741) | 100% | 69.2% (0x135a74/0x1bf4b4) | 0 |
| Download Station video demo | **100.0%** `####################` | 100% (2/2 modules) | 100.0% (1747/1747) | 100% | 8.3% (0x3412e/0x270ab8) | 0 |
| May 2004 "TEST CAR" prototype | **100.0%** `####################` | 100% (2/2 modules) | 100.0% (299/299) | 100% | 14.7% (0xdc86/0x5de14) | 0 |

Overall = 30% matching rebuild + 50% functions named + 20% file formats documented (`make progress` recomputes this table).
<!-- progress:end -->

What the columns mean:

- **Matching rebuild** -- code modules whose assembled output is identical
  to the original binary.
- **Functions named** -- functions with a real name in
  `config/<ver>/names_<module>.txt` instead of `func_XXXXXXXX`. This is the
  long tail of the project.
- **File formats documented** -- see [`docs/formats.md`](docs/formats.md).
- **Bytes decoded as code** -- share of each module's bytes disassembled as
  instructions (the rest is data: rodata, literal pools, tables, the demo's
  video stream...). Informational, not expected to reach 100%.
- **Raw-encoded insns** -- instructions kept as `.inst`/`.short` with the
  decoded text in a comment, because GNU as cannot express that exact
  encoding (e.g. ARMv4/v5-unpredictable hi-register forms, branches into
  undecoded bytes) or because they sit in code that was decoded from data.

## Unused content

Findings are collected in [`docs/unused.md`](docs/unused.md) (verified
from the ROM/disassembly) and [`docs/research_leads.md`](docs/research_leads.md)
(leads not yet confirmed). Version notes are in [`docs/versions.md`](docs/versions.md); the scene
table (every menu/race/cutscene ID and its level file) is in
[`docs/scenes.md`](docs/scenes.md); the sound archive inventory (all 126
music sequences and 291 sound effects by name) is in
[`docs/sound.md`](docs/sound.md); the object factory in
[`docs/objects.md`](docs/objects.md); engine systems (network session,
sprites) in [`docs/engine.md`](docs/engine.md). The [wiki](wiki/Home.md) covers
the same findings subject by subject, in plain language first.

## Building

Requirements: Python 3.9+ with `capstone` (only needed to regenerate the
disassembly) and GNU binutils for ARM (`arm-none-eabi-as`, `-ld`,
`-objcopy`; e.g. `apt install binutils-arm-none-eabi`).

1. Put your own dumps in `baserom/` (names and SHA-1s in
   [`baserom/README.md`](baserom/README.md)). Nothing derived from the ROMs
   besides the disassembly text is committed; data blobs are pulled from
   your baserom at build time via `.incbin`.
2. `make extract` -- split each ROM into `build/<ver>/extract/`.
3. `make` (or `make VER=usa`) -- assemble and link every module, compare it
   with the original, and rebuild `build/<ver>/dkrds_<ver>.nds`, checking
   the SHA-1.

## Layout

```
asm/<ver>/<module>.s        top-level source per module (includes the chunks)
asm/<ver>/<module>/*.s      code + data, split at function boundaries
asm/<ver>/<module>.ld       linker script (segment VMAs/LMAs)
asm/<ver>/<module>_ext.inc  addresses in other modules
config/<ver>/               symbol lists, stats, names, raw-instruction lists
include/macros.inc          shared assembler macros
tools/                      extractor, disassembler, verifier, ROM builder
docs/                       formats, versions, unused content
wiki/                       fan-wiki pages (start at wiki/Home.md)
```

Modules: `arm9` (sections `.main`, `.itcm`, `.dtcm`, `.autoload_list`),
`ov00`-`ov07` (USA/EUR), `arm7` (`.main`, `.wram`, `.mainmem`, ...).
Symbols are named after their address: `func_02001234`, `data_...`,
`ov05_func_...`, `arm7_func_...`; local branch targets are `.L...`.

## Tools

| tool | purpose |
|---|---|
| `tools/extract.py <ver>` | split a baserom; records every region and gap so the ROM can be rebuilt exactly |
| `tools/rombuild.py <ver> <out> [--override part=file]` | rebuild a ROM from parts |
| `tools/disasm.py <ver> [module...]` | regenerate `asm/<ver>` (recursive descent + prologue/pointer sweep, entropy filter for packed data) |
| `tools/verify.py <ver> [--fix]` | assemble/link/compare; `--fix` records non-round-tripping instructions as raw |
| `tools/regen.sh <ver>` | disasm + verify loop until everything matches |
| `tools/unref_funcs.py <ver>` | list functions nothing refers to (dead-code candidates) |
| `tools/unref_files.py <ver>` | list filesystem files whose names never appear in code |
| `tools/scenes.py <ver>` | recover the scene table (docs/scenes.md) |
| `tools/sigmatch.py`, `stubmatch.py`, `assertnames.py`, `propagate.py`, `vtnames.py`, `orderalign.py` | automatic function naming (docs/naming.md) |
| `tools/progress.py` | update the progress table above |
| `tools/extract_assets.py <ver> [out]` | **asset extractor**: textures (PNG), models and level geometry (glTF with the game's vertex colours, plus OBJ), rigged models with their animation clips (glTF), model previews from five angles and animated GIFs, 2D sprites (HUD, menus, logos) as PNG and as meta-sprites (each frame's OBJ layout as JSON, aligned frames, GIFs), text, object placements, palettes, tile sets, sound samples (WAV) and music sequences; `make assets` runs it for USA/EUR |
| `tools/demo_export.py build/demo/extract/arm9.bin <out>` | Download Station demo video: both screens as MP4/PNG frames and the soundtrack, decoded bit-exactly by `tools/vxdecode.py` |
| `tools/wiki2mediawiki.py [out]` | convert the Markdown wiki (`wiki/`) to MediaWiki `.wiki` articles with infoboxes and categories (needs pandoc) |
| `tools/proto_export.py build/proto/extract/arm9.bin <out>` | May 2004 prototype: the car and test track as glTF/OBJ with textures, the collision mesh and previews |
| `tools/dwc_export.py build/usa/extract/files/dwc/utility.bin <out>` | Wi-Fi setup utility data: every screen, cell table (meta-sprites), message table, font, sound and the Download Play banner |
| `tools/debugboot.py <ver> <scene> [out]` | write a debug copy of your ROM that boots straight into a scene ID (menus/cutscenes work; hubs and races need the setup the menus normally do) |
| `tools/sprite_palettes.py <ver>` | sprite -> palette asset pairs from the code (`config/<ver>/sprite_palettes.txt`), used by the extractor |

To name a function, add `<address> <name>` to
`config/<ver>/names_<module>.txt` and run `tools/regen.sh <ver>`. The
automatic naming tools (SDK signature matching, BIOS stubs, assert
strings, cross-version propagation) are described in
[`docs/naming.md`](docs/naming.md).

## Roadmap

1. Name SDK / DWC / GameSpy library functions -- in progress: ARM7 SDK,
   BIOS wrappers, ARM9 OS/MI/cache/matrix functions and the GameSpy
   functions that keep asserts are done (see docs/naming.md).
2. Name game functions; map the scene table and level loader.
3. Document `assets.bin` and the remaining formats.
4. Asset extractor -- **available**: `make assets` (see the tools table). Skinned models are posed with one of their own animation clips and exported rigged with every clip that fits; sprites, meta-sprites, backgrounds, the demo video, the prototype's models and the Wi-Fi utility data all have exporters.
5. Wiki articles on the findings -- **done**: [`wiki/`](wiki/Home.md), one page per character, world, track, item and mode (player-friendly on top, technical details at the bottom). `tools/wiki2mediawiki.py` converts it for a MediaWiki site.
6. **Future to-do (not started, on hold)**: a mod that brings the game
   closer to the N64 original using only the DS game's own assets (the
   N64 version is used for reference only).

## Legal

This repository contains no ROM data. You need your own legally obtained
copies of the games to build anything.
