# Debug content

The finished Diddy Kong Racing DS has no hidden debug menu or level select that a player can reach, but its
developers left plenty of traces behind: test levels named after the people who made them, the level file of a
debug menu whose code is gone, a sound test, and a plain blue crash screen that tells you the game ran out of memory.
This page collects what is left and explains what each piece did, as far as the game data shows.

| | |
|---|---|
| Type | Overview (debug and test leftovers) |
| Reachable by players | No (except the out-of-memory screen, if the game ever runs out of memory) |
| Test levels | ARTUROTESTLEVEL, BENTESTLEVEL, ROBTESTLEVEL, TREVTESTLEVEL, SFXTESTLEVEL, LEVEL_DEBUG_MENU, LEVEL_TEXT_MENU, LEVEL_DWC_TEST, LEVEL_MB_TEST, LEVEL_DL_MINIGAMES, wish_race_test, ALL_TRACKS_1/2 |
| Crash screens | Out-of-memory screen; no screen for CPU crashes |
| Asset IDs | `SFXTESTLEVEL.lev` lists text `0x030A` and 229 sound effects |

## In the game

### Test levels

The game opens every level by its file name, and the names of all the levels it can open are written in its code.
Sixteen level files on the cartridge are missing from that list, so the game can never load them. Most are clearly
development tools:

| Level file | What is in it | What it was probably for |
|---|---|---|
| ARTUROTESTLEVEL | the Fossil Canyon track, dozens of models, well over a hundred character animations, 34 sounds, and its own small set of paths and cameras | a test map by "Arturo", likely for characters and animation |
| BENTESTLEVEL | over 200 sprites, palettes and fonts, 12 sounds | a 2D test by "Ben": menus or HUD |
| ROBTESTLEVEL | three Dino Domain tracks and a simple track of its own with no textures | a track test by "Rob" (see below) |
| TREVTESTLEVEL | all four Dino Domain tracks and Wizpig's model | a test map by "Trev" |
| SFXTESTLEVEL | the English text and 229 sound effects | a sound test: almost every effect in the game, including many that nothing else loads |
| LEVEL_DEBUG_MENU | 40 ordinary menu sprites and palettes | a debug menu; only its asset list survives |
| LEVEL_TEXT_MENU | the English text and nothing else | a text-only menu |
| LEVEL_DWC_TEST | 262 assets | a test of Nintendo Wi-Fi Connection |
| LEVEL_MB_TEST | 45 assets | a test of multiboot (Download Play) |
| LEVEL_DL_MINIGAMES | 29 assets, 5 sounds, and a broken copy of Ancient Lake's balloon layout | a "Download Play minigames" screen |
| wish_race_test | 488 assets, 136 sounds | a test track for the [Wish Race](Wish_Race.md) |
| ALL_TRACKS_1, ALL_TRACKS_2 | the Dino Domain tracks plus models and animations | asset bundles across tracks |

The other three unreachable files are a second intro part and two further story parts (see
[Unused content](Unused_content.md)).

The European version rebuilt the asset lists of several of these test levels, so they were still part of the build
process when the game was finished.

### ROBTESTLEVEL's track

"ROBTESTLEVEL" is the only test level with a track model of its own: four sections, about 1,500 triangles, no
textures at all, only coloured corners. Even if you could load it, you could not race on it: nearly all of its road
surface is marked like a wall, so a kart would bump into the road instead of driving on it. A material in the 2004
[prototype](Prerelease.md) is also named after a "Rob".

### The debug menu that is not there

`LEVEL_DEBUG_MENU` is just a list of assets: small menu sprites and palettes that the game loads everywhere anyway.
No screen in the finished game uses it and no code for a debug menu is left. The same goes for `LEVEL_TEXT_MENU`.

### The out-of-memory screen

If the game ever fails to find memory for something, even after trying a second memory area, it stops with a solid
blue screen and white text: "Alloc Failed", a number saying what was being allocated, and a reason:

- "Why: Heap Corruption!" if the memory bookkeeping is damaged;
- "Why: Ran out of memory!" with how much was asked for and the biggest free block;
- "Why: Unknown!" otherwise.

The game then hangs on that screen. It uses the same plain text printer as the real error messages players can see,
such as "The Game Card has been removed", the Wi-Fi "Communications Error" and the corrupt save warning.

### Crashes and asserts

- A real crash (a CPU exception) shows nothing at all: the game simply freezes. The 2004 prototype still had the
  standard crash screen with a register dump, but the finished game does not.
- The game contains an "Assertion failed" message, but it belongs to the online library code only, and it writes to
  a developer's debugger, never to the screen.
- The Wi-Fi code keeps many internal debug messages from its library (connection modes, buffer sizes, channel
  numbers). None of them show on screen.

### A boot shortcut to nowhere

When the game starts, it decides which screen to show first: the multiplayer lobby when it was downloaded through
Download Play, otherwise the age-rating screen. A third, hidden option sends it to screen number 7 if a certain value
in memory is set. No screen 7 exists any more, so this looks like a leftover of a development shortcut, perhaps to a
debug menu.

### Development traces in the data

- When a level's assets do not fit in memory, the loader stops in the hardware debugger and adds up how big the
  remaining assets would be as separate files, a report for the developers. It shows that each asset once existed as
  its own file.
- 46 animation clips were written by a development build of the export tool, which left its typical "uninitialised
  memory" pattern in them.
- An empty function is called with a small number right before some objects are created: probably a memory-tagging
  hook that was emptied for the release.

### The 2004 prototype's debug view

The "TEST CAR" prototype has a working debug feature: press SELECT and every collision triangle of the test track is
drawn in see-through red, with the triangle under the car in green. See [Prerelease](Prerelease.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Unreferenced levels** (`tools/unref_files.py`; asset and sound counts per manifest): `ARTUROTESTLEVEL` 211/34,
  `BENTESTLEVEL` 221/12, `ROBTESTLEVEL` 33/0, `TREVTESTLEVEL` 12/0, `SFXTESTLEVEL` 1/229, `LEVEL_DEBUG_MENU` 40/0
  (`0x08`-`0x2C`, `0x65`, `0x0B82`, `0x0F5D`, `0x11C2`; all but `0x2C`/`0x65` are also in `ALWAYS_LOADED`),
  `LEVEL_TEXT_MENU` 1/0 (`0x030A`), `LEVEL_DWC_TEST` 262/0, `LEVEL_MB_TEST` 45/0, `LEVEL_DL_MINIGAMES` 29/5,
  `wish_race_test` 488/136, `ALL_TRACKS_1` 51/0, `ALL_TRACKS_2` 24/0. Worlds listed: `0x0225` (Arturo), `0x0216`, `0x0217`,
  `0x0219` and `0x051A` (Rob), `0x0216`, `0x0217`, `0x0219`, `0x0225` (Trev, `ALL_TRACKS_*`). No scene in
  [`scenes.md`](../docs/scenes.md) uses any of them.
- **ROBTESTLEVEL world `0x051A`** (type `0x9A`): 4 segments, 1,486 triangles, 970 vertices, no textures. 1,188 of its
  1,216 upward-facing faces carry range flags `0x5` (the wall setting) and only 104 faces have the ground flag
  `0x400`; racer ground rays only see `0x400` faces (`Collision_FilterRequire400Racer`).
- **Out-of-memory screen.** `Heap_AllocLocked` (`0x0201F978`; EUR `0x0201FCA4`): after the requested heap and the
  fallback heap (`Heap_SetFallback`, `0x020D0AF0 + 8`) fail, it calls `Error_SetupDisplay` (`0x0200E4A8`),
  `Error_ClearScreen(0x7C00)` (blue) and `Error_PrintAt` (`0x0200E434`, 8x8 font at `0x0208C4A4`) with
  `Alloc Failed (ID %d)`, then `Why: Heap Corruption!` (if `Heap_ForEachBlock` fails), `Why: Ran out of memory!` with
  `Req: %db [%dkb]` / `Avail: %db [%dkb]`, or `Why: Unknown!` (strings `0x02095FE4`-`0x02096054`), then loops
  forever. The same printer serves `Error_CardRemoved`, `Error_Communication`, `Error_CardRead` and
  `Error_SaveCorrupt`.
- **Exceptions.** `OS_InitException` leaves the user handler (`0x020D888C`) at 0, so `OSi_DisplayExContext` returns
  at once and `OSi_ExceptionHandler` ends in a loop. No "Exception Occurred" text in retail.
- **Asserts.** `__msl_assertion_failed` (`0x020805B4`, `Assertion (%s) failed in "%s", function "%s", line %d`) has
  118 call sites, all in GameSpy code (overlay 5); it prints through semihosting (`SWI 0xAB`) and exits.
- **Boot scene.** `Game_GetBootScene` (`0x0203ED40`): `0x0A` when the byte at `0x027E0B98` is set (Download Play
  child), `0x07` when the word at `0x027FFC20` is non-zero, else `0xCC` (ESRB). Scene `0x07` is not defined.
- **Loader report.** `AssetSet_ReadAll` (`0x0200DB0C`) on overflow runs `mov r8, r8; mov r8, r8; bkpt #0`, formats
  `"%d.bin"` for each remaining ID, sums `File_GetSize` and breaks again. See
  [`formats.md`](../docs/formats.md).
- **Stubs.** `Heap_TagStub` (`0x0201FD90`) is empty and called with `0x1A`/`0x22` before `operator_new`;
  `Anim_ResetStub` (`0x02004474`) and `VisTest_Stub` (`0x0205D870`) are other empty functions that are
  still called.
- **Type `0x17` clips** hold `0xCC` bytes in three header fields, the fill pattern of a debug C runtime.
- **Booting a scene yourself.** `tools/debugboot.py <ver> <scene>` writes a copy of your ROM whose
  `Game_GetBootScene` call is replaced by a constant, so it starts in any scene. Menus and cutscenes work; hubs and
  races need the set-up the menus normally do.
- **Prototype.** SELECT toggles `CollTri_DrawDebug` over all 1,464 collision triangles (red, alpha 24; hit triangle
  green); `Track_GetGroundHeight` prints `Intersection not found`; the SDK exception screen
  (`**** Exception Occurred ****`) is linked in.

## Unused and cut content

All of the above is unused in normal play. See [Unused content](Unused_content.md) and
[`unused.md`](../docs/unused.md).

## See also

- [Unused content](Unused_content.md), [Prerelease](Prerelease.md), [Engine](Engine.md)
- [`research_leads.md`](../docs/research_leads.md)
