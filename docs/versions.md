# Versions

| key | title / code | ARM9 | overlays | ARM7 | files |
|---|---|---|---|---|---|
| `usa`   | `DKRACINGDS` / `AWDE` | 0x0A6298 bytes @ 0x02000000 | 8 (0-4 @ 0x020E2200, 5-7 @ 0x02101380) | 0x25FFC @ 0x02380000 | 151 (`game/`, `dwc/`) |
| `eur`   | `DKRACINGDS` / `AWDP` | 0x0A8FB8 bytes @ 0x02000000 | 8 (0-4 @ 0x020E4B20, 5-7 @ 0x02104700) | 0x25FFC @ 0x02380000 | 151 |
| `demo`  | `NINTENDO` / `NTRJ`   | 0x2480F8 bytes @ 0x02000000 | none | 0x289C0 @ 0x02380000 | none |
| `proto` | `TEST CAR` (IS-NITRO image) | 0x05D994 bytes @ 0x02004000 | none | 0x480 @ 0x037F8000 | none |

Every version rebuilds byte-for-byte (see README for the current state).

## USA vs. EUR

- Same file list (151 files, same names and order). Only 15 files are
  byte-identical: `assets.bin` grows from 17,143,984 to 17,574,992 bytes
  and almost every `.lev` manifest lists a few extra asset IDs (typically
  4-5, e.g. `LEVEL_TEXT_MENU.lev` goes from 1 to 5 assets) -- the extra
  language data. The manifests of the unused test levels
  (`SFXTESTLEVEL`, `LEVEL_DEBUG_MENU`, `LEVEL_DWC_TEST`, `LEVEL_MB_TEST`,
  `wish_race_test`) were regenerated for EUR as well.
- ARM9 grows by 0x2D20 bytes; overlays 0-4 and 7 grow slightly, ov05
  (Wi-Fi) and ov06 are the same size.
- The ARM7 binary is the same size; the SDK build number in the module
  params goes from `0x03027530` (USA) to `0x03027531` (EUR).
- Both link the same middleware: `DWC 1.2.30006.061019.2254_DWC_1_2_PLUS6`
  (built 2006-10-19 22:54), `WiFi 1.3.20100.0610230334` (2006-10-23),
  Ubiquitous CPS/SSL, Nintendo BACKUP.
- Banner title in every language: "DIDDY KONG RACING(TM) / NINTENDO/RARE".
- Level changes in EUR (world geometry `0x9A` and placement lists
  compared asset by asset):
  - **Walrus Cove** (world `0x0320`): 19 vertices of untextured,
    undrawn wall faces in segments 3, 6, 8 and 9 are raised from y
    446-655 to 712-735 -- higher invisible walls.
  - **Snowball Valley** (`0x021D`): segment 10 has its vertices reordered
    and two of them moved.
  - **Thunder Cove** (`0x0E0A`): segment 2 is rebuilt (378 -> 409
    faces, 250 -> 261 vertices; 231,922 -> 232,762 bytes).
  - **Hubs**: the texture bundles of the five world hubs differ (Dino
    Domain textures 8, 15, 16, 22; Snowflake Mountain 13, 16, 17, 28;
    Sherbet Island 19, 20, 24, 28, 29, 31, 33, 34; Dragon Forest 17
    textures; Future Fun Land 19). In the Dino Domain hub list (`0x00ED`)
    two hub doors (records 5 and 7, types `0xCF` and `0x63`) are moved
    and the Trophy Race entrance (record 6) gets a new `+0x14` value.
  - **Windmill Plains** (`0x020B`): two track items (records 5 and 8)
    are lowered by about 0.9 units.
  - **Boulder Canyon** (`0x020E`): the records are reordered, the wave
    simulation is moved, and eleven AI path nodes are moved or given
    hovercraft speed caps (`+0x21`: 150, 100 or 50 instead of 255 =
    none).
  - **Wizpig 2** (`0x02F8`): one weapon balloon (record 23) is moved from
    y = 100 down to y = -6.3, near the level of the other balloons.

## Download Station demo ("Video")

A multiboot (Download Play) ROM distributed on DS Download Station kiosks.
Banner: "Diddy Kong Racing DS Movie / Nintendo". It is not a playable
demo: the 2.3 MB ARM9 binary is an Actimagine VX video player
(`[SDK+Actimagine:VX]`) plus two compressed video streams embedded in the
binary (no filesystem; FNT is an empty 9-byte table): the 3D race view for
the main screen and the overhead track map for the sub screen, 493 frames
(32.9 s) each, played together with one soundtrack (see `formats.md`). It is signed with
the usual Download Play RSA block after the banner. Uses the same SDK 3.2
build number as EUR (`0x03027531`).

## May 2004 prototype ("NitroDefault.bin")

- File timestamp 2004-05-28, almost three years before release, and
  attributed to Climax Group (no developer string is present in the
  binary itself).
- Not a ROM: an IS-NITRO debugger image whose header only holds the
  ARM9/ARM7 load info. Internal title "TEST CAR".
- ARM9 (0x5D994 bytes at 0x02004000) is an early-SDK program with no
  autoloads; the ARM7 is a 0x480-byte stub (IRQ/SWI glue only) running
  from WRAM 0x037F8000. Neither uses a filesystem: models and textures are
  linked into the ARM9 binary.
- Contents are a 3D car/track rendering test: material names for a
  Diddy Kong kart model (`DidBack`, `DidBrown`, `DidCarbumper`, `DidEar`,
  `DidEyes`, `DidHat`, `DidPink`, `DidPinknose`, `DidRed`,
  `DidWheelFront`, `DidWheelSide`, `Didcarblue`, `Didcareye`), a
  `carRob_Mat2` material and a `world_root` scene node, plus debug prints
  `End addr for car image %x`, `End addr for track image %x`,
  `End addr for car image palette %x`, `End addr for track image palette %x`,
  `Intersection not found`, and the SDK exception screen
  (`**** Exception Occurred ****`, register dump).
- Its data uses an earlier exporter format, not the retail model format
  (no retail-style model headers anywhere in the binary): two scene graphs
  rooted at `world_root` nodes (`0x0203225C`, 14 children, and
  `0x0204E83C`, 23 children -- presumably the car and the track), with
  64-byte node names, a `-1` parent marker and unit scale, raw palettes
  stored right before each root and 4-bit pixel data after it, and
  81-byte material records (`DidBack` ... `carRob_Mat2`).
- Whether any of its engine code survived into the retail game has not
  been checked yet (open task: compare function bodies against USA).
