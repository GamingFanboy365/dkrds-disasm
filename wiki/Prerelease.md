# Prerelease

Diddy Kong Racing DS was in the works for a long time before its 2007 release, and a few traces of its development
survive. The oldest is a whole program: a "TEST CAR" build from May 2004 in which a Diddy Kong kart drives around a
small test course. The finished game also carries leftovers of its own past: models and animations in older formats,
an early set of menu buttons, old ghost recordings, test levels named after their makers, and a complete mode, the
reverse Balloon Touch Challenges, that was cut late enough for its code to ship.

| | |
|---|---|
| Type | Development history |
| Oldest build | "TEST CAR", dated 28 May 2004 |
| Cut mode | Reverse Balloon Touch Challenges (20 tracks) |
| Test levels | ARTUROTESTLEVEL, BENTESTLEVEL, ROBTESTLEVEL, TREVTESTLEVEL, and more (see [Debug content](Debug_content.md)) |
| Asset IDs | old-format models `0x1044`-`0x1047`, `0x10D0`-`0x10D4`, `0x110D`, `0x110E`; early menu icons `0x0CCD` |

## In the game

### The May 2004 "TEST CAR" prototype

The earliest surviving build is a file dated 28 May 2004, almost three years before the game came out. It has been
attributed to Climax Group, though no developer name appears in the program itself. It is not a game yet but a
graphics and driving test, made to run on a development kit rather than a normal DS:

- **The kart.** A Diddy Kong kart model, with parts named for Diddy's back, ears, eyes, hat, pink nose and the car's
  bumper and wheels. Two of its textures came out completely blank in the build, so they show as flat colours.
- **The test course.** A small mixed-up track with grass, sand, palm trees, cliffs (some with snow), logs, lamps,
  yellow bricks, crazy paving, a waterfall, water, a see-through rainbow and a simple sky. Two of its materials are
  called "ApeEye" and "Pignose".
- **Driving.** You steer with the D-pad and drive with A and B. Turn hard at full speed and the car slides into a
  spin. The course has 1,464 collision triangles that the car's height follows.
- **A debug view.** Pressing SELECT draws every collision triangle over the scene in see-through red, with the
  triangle under the car in green.
- **A background colour switch that never worked.** The background colour comes from a list of six (black, grey, white, red,
  green, blue), but the code never moves on from the last one, so the background is always blue.
- When there is no ground under the car, the program prints "Intersection not found" for the developer's debugger.

Whether any of this prototype's code survived into the finished game has not been checked yet.

### Leftover older assets in the final game

The retail game's archive holds several things made with older versions of Rare's tools, which the game never loads:

- **Eleven models in an older format**, with a slightly smaller header than every model the game uses.
- **46 animation clips** made by a development build of the export tool. Most are extra character-select animations:
  about seven were made for each racer, and three of them shipped. There are also clips for an older T.T. with an
  extra bone (perhaps for something he held) and for a robed Wizpig.
- **Ten old ghost recordings**, complete three-lap races stored in an older ghost format that the final game could
  not even play back.
- **Early main-menu buttons**: a set of round icons with a Wizpig head for Adventure (and one with a "2" for
  Adventure 2), a chequered flag, a spiky mine, a pile of coins, a Wi-Fi globe, Taj's lamp, a speaker, a D-pad and
  buttons, "NEW" and question-mark buttons, and more. The final menu looks different.
- A **two-screen forest background** and an unused **T.T. picture frame**.
- Three background screens whose graphics were taken out of the archive, while the table that points to them stayed.
- In the European version, the bytes after the last asset include three texture bundles that match nothing in the
  game, probably older versions of assets that were later replaced.

### The cut reverse Balloon Touch Challenges

Every one of the twenty Adventure tracks has a second, **reverse** Balloon Touch Challenge set up in the game's
code, with its own scene number and its own level file name ("reverse_btc_walrus_cove" and so on). None of the level
files are on the cartridge, so the challenges cannot be loaded. The set-up data is clearly unfinished: the medal
thresholds are all zero, and several reverse challenges borrow the music of other tracks. See
[Balloon Touch Challenge](Balloon_Touch_Challenge.md).

### Test levels

The data folder holds level files named after developers (Arturo, Ben, Rob and Trev) and others for testing sound,
menus, Wi-Fi and Download Play. Three of the developer levels list the Dino Domain tracks; "ROBTESTLEVEL" also has a simple
layout of its own, built with no textures. None of them can be reached in the game. They are described on
[Debug content](Debug_content.md).

### Cut and unfinished story scenes

Level files for a second part of the intro and for further parts of the story exist but no scene uses them. One
cutscene shot of 10.6 seconds is only listed by the unused intro part. See [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious:

- **Prototype image.** `NitroDefault.bin`, an IS-NITRO debugger image; ARM9 0x5D994 bytes at `0x02004000`, ARM7 a
  0x480-byte stub at `0x037F8000`. No filesystem: the car (14 parts, 310 triangles, 13 textures) and the track (23
  parts, 1,560 triangles, 21 textures, 1,464 collision triangles at `0x0203405C`) are linked into the ARM9 in an
  older exporter format with `world_root` scene nodes and 81-byte material records. Internal vehicle name
  `"TEST CAR"` at `0x0201C1BC`. Key functions: `NitroMain` (`0x0200E810`), `Track_GetGroundHeight` (`0x0200EFE0`),
  `CarTest_UpdateClearColor`, `CollTri_DrawDebug`, `Vehicle_SimulateModel0`. Parser `tools/proto_models.py`,
  exporter `tools/proto_export.py` (glTF/OBJ, textures, collision mesh). Format in
  [`formats.md`](../docs/formats.md#prototype-embedded-cartrack-data----documented); version notes in
  [`versions.md`](../docs/versions.md).
- **Prototype unused bits.** Clear colours 0-4 unreachable; textures `Didcarblue` and `DidRed` are zero arrays the
  linker placed in .bss (`0x020622B0`, `0x02062270`); physics model 1 (`Vehicle_SimulateModel1`) is never selected;
  wireframe, cull modes 0/1 and texture formats 3/4 are supported but unused. The `carRob_Mat2` material may refer to
  the same "Rob" as `ROBTESTLEVEL`.
- **Old-format models.** Type `0x18` with a 0x2C-byte header instead of 0x30: `0x1044`-`0x1047`, `0x10D0`-`0x10D4`,
  `0x110D`, `0x110E`; in no manifest.
- **Dead animation clips.** Type `0x17` (46 assets): the type-`0x2E` clip layout with three header fields left as
  `0xCC` (debug C runtime fill). T.T. clips `0x04C3`/`0x04C4` are for a rig with one extra bone; `0x0F5C` is a robed
  Wizpig clip with five nodes in a different order. See [`formats.md`](../docs/formats.md).
- **Old ghosts.** `0x10C9`, `0x10CA`, `0x1110`-`0x1117`, 3,608 bytes each (count/value pairs, 8-byte header).
- **Early menu icons.** Texture bundle `0x0CCD` (22 textures), in no manifest.
- **Removed backgrounds.** BG table screens 1 (`0x036D`-`0x0377`), 2 (`0x03A6`-`0x03A9`) and 85
  (`0x0EF8`-`0x0EFB`) point at assets missing from `assets.bin`.
- **Stale archive tail.** EUR `assets.bin` has 298,768 bytes after its entry table; three LZ-compressed type-`0x0C`
  records there match no live asset.
- **Reverse BTC.** Scenes `0x65`-`0x78` (overlay 0, `BalloonChallengeScene`), level files
  `reverse_btc_<track>.lev` absent from both builds; their placement assets are also absent from `assets.bin`.
- **Loose development files.** When a level does not fit in memory, `AssetSet_ReadAll` breaks into the debugger and
  sums up the sizes of loose files named `<id>.bin`, so every asset once existed as a separate file. Only
  `game/2264.bin` and `game/2265.bin` remain, and those two are the live Download Play icon.

## Unused and cut content

Everything on this page is unused. The full list is in [`unused.md`](../docs/unused.md); see also
[Unused content](Unused_content.md).

## See also

- [Versions](Versions.md), [Unused content](Unused_content.md), [Debug content](Debug_content.md)
- [Balloon Touch Challenge](Balloon_Touch_Challenge.md)
