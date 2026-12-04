# Unused content

Everything here was checked against the ROMs / the disassembly in this
repository. Leads that still need checking live in
[`research_leads.md`](research_leads.md). Addresses are USA unless noted.

## Unreferenced level files (USA and EUR)

The game opens levels by file name: the names of every level it can load
are stored as strings in the ARM9 binary (`ALWAYS_LOADED.lev`, hubs,
bosses, the scene table at `0x0208D1B4`) and in overlays 0 (races,
battles), 2 (front end: `ESRB_SCREEN`, `LEVEL_TRACK_SELECT`,
`LEVEL_FE_*`, ...), 4 (cutscenes) and 7 (`LEVEL_FE_WISHES`,
`Character_Select`). The following `.lev` files exist in `game/` but
their names appear in **no** code module of either retail version
(`tools/unref_files.py`):

| file | assets | sound IDs | notes |
|---|---|---|---|
| `ARTUROTESTLEVEL.lev` | 211 | 34 | developer test map ("Arturo") |
| `BENTESTLEVEL.lev` | 221 | 12 | developer test map ("Ben") |
| `ROBTESTLEVEL.lev` | 33 | 0 | developer test map ("Rob"); the prototype's `carRob_Mat2` material may be the same Rob |
| `TREVTESTLEVEL.lev` | 12 | 0 | developer test map ("Trev") |
| `SFXTESTLEVEL.lev` | 1 | 229 | sound-effect test: one asset and 229 sound effects |
| `LEVEL_DEBUG_MENU.lev` | 40 | 0 | assets for a debug menu (IDs 0x08-0x2C, 0x65, 0xB82, 0xF5D, 0x11C2) |
| `LEVEL_TEXT_MENU.lev` | 1 | 0 | text-only menu (asset `0x030A`) |
| `LEVEL_DWC_TEST.lev` | 262 | 0 | Nintendo Wi-Fi Connection (DWC) test |
| `LEVEL_MB_TEST.lev` | 45 | 0 | multiboot (Download Play) test |
| `LEVEL_DL_MINIGAMES.lev` | 29 | 5 | download-play minigames screen |
| `ALL_TRACKS_1.lev` / `ALL_TRACKS_2.lev` | 51 / 24 | 0 | asset bundles spanning the tracks |
| `LEVEL_INTRO_PART2.lev` | 12 | 0 | second part of the intro |
| `LEVEL_STORY_PART2.lev` / `LEVEL_STORY_PART3.lev` | 4 / 13 | 0 | further story scenes |
| `wish_race_test.lev` | 488 | 136 | Wish Race test track |

Confirmed with the scene table ([`scenes.md`](scenes.md)): none of these
files is used by any of the 198 scene definitions either, and
`ALWAYS_LOADED.lev` is the only other level the engine opens by name. So
all 16 are unreachable in the retail game, including the extra intro and
story parts.

EUR regenerated the manifests of several of these (`SFXTESTLEVEL`,
`LEVEL_DEBUG_MENU`, `LEVEL_DWC_TEST`, `LEVEL_MB_TEST`, `wish_race_test`),
so they were still part of the build pipeline at release.

## Cut mode: reverse Balloon Touch Challenges

Scenes `0x65`-`0x78` in overlay 0 define a *reverse* Balloon Touch
Challenge for each of the 20 N64 tracks (`reverse_btc_ancient_lake.lev`
... `reverse_btc_star_city.lev`), and the track table (`0x0209873C`,
column `+0x10`, see [`scenes.md`](scenes.md#track-table)) links every
track to its reverse challenge as it does to the live modes. None of the
20 `reverse_btc_*.lev` files exist in either retail ROM, so these scenes
cannot load. The level files were dropped but the definitions and code
shipped. Unused scene IDs: `0x00`, `0x02`-`0x08`, `0x0F`, `0x10`, `0x8F`.

The 0x20-byte definitions were never finished:

- Their placement lists (`+0x10`: `0x01D5`, `0x022B`, `0x022E`, ...
  `0x0261`) are not in `assets.bin`, and reverse Spacedust Alley and
  reverse Spaceport Alpha both name `0x0252`.
- The fog pointer `+0x14` and the two `u16` values at `+0x18` are
  zero. In the forward challenges the pair rises by world (25/35 in Dino
  Domain, 40/45 in Sherbet Island, Dragon Forest and Future Fun Land);
  in Snowflake Mountain Frosty Village has 28/40 where the other three
  have 35/40.
- Several music words name another track's tunes: reverse Snowball Valley
  (`0x6B`) has Everfrost Peak's three tunes and no sky dome (`-1`), reverse
  Windmill Plains (`0x73`) has `TUNE_GREENWOOD_LITE`, reverse Pirate
  Lagoon (`0x6E`) and reverse Treasure Caves (`0x70`) have no main tune
  (`-1`) and Crescent Island's finish and replay tunes (40, 41), and
  reverse Spacedust Alley (`0x75`) and Spaceport Alpha (`0x77`) have each
  other's tunes compared with every live mode of those tracks.

## Unused assets in `assets.bin`

`tools/asset_usage.py` classifies all assets by how the game can reach
them (full per-asset list: `config/<ver>/asset_usage.txt`).

How loading works: the only function that reads `assets.bin` entries is
`AssetSet_ReadAll` (`0x0200DB0C` USA), and the only way an asset set gets
its ID list is `AssetSet_AddManifest`, which loads a `.lev` file by name.
So an asset that is in no `.lev` manifest **cannot be loaded at all**.

| | USA | EUR |
|---|---|---|
| listed by a level that some scene loads | 2023 | 2083 |
| listed **only** by unused levels (orphan) | 27 | 27 |
| in **no** level manifest -- unloadable | **197** | **195** |

USA unloadable assets by kind (`tools/assets.py classify`, see
`docs/formats.md`): 56 type-`0x18` models in the current format, **11
type-`0x18` models in an older format** (0x2C-byte header instead of 0x30:
`0x1044`-`0x1047`, `0x10D0`-`0x10D4`, `0x110D`, `0x110E` -- none of the
old-format models is used anywhere), 42 type-`0x17` assets, 28 sprite-cell
sets, 14 8bpp sprite-cell sets, 20 palettes, 2 tilemaps, 1 metatile set,
1 48-byte block set, 2 graphics blocks, 4 texture bundles and 16 not yet
identified.

In content terms: the 56 unused current-format models hold 4,696
triangles and carry 155 embedded textures, and the 4 unused texture bundles (`0x0CCD` -- the early
main-menu buttons --, `0x0E6C`, `0x0E6D`, `0x0E6E`) hold 37 textures.

Highlights:

- **`ROBTESTLEVEL` has its own world geometry**, asset `0x051A` (type
  `0x9A`, 45 KB unpacked), referenced by no other level. Decoded: 4
  segments, 1,486 triangles, 970 vertices and **no textures at all** (vertex
  colours only), with every segment always visible -- a plain test layout
  rather than a finished track. Every other
  type-`0x9A` asset belongs to a real track, hub, battle arena or boss.
  Its collision is unusable: 1,188 of its 1,216 upward-facing triangles
  carry range flags `0x5` (what real tracks use for walls) instead of the
  ground flag `0x400`, which only 104 faces have (76 of them steep).
  Racers find ground only on `0x400` faces
  (`Collision_FilterRequire400Racer`) and collide with every face that
  lacks `0x20500` (`Collision_FilterCar`), so a kart meets the road as a
  wall.
- **Type `0x17` is dead**: 46 skeletal animation clips in the type-`0x2E`
  layout, with header fields left as `0xCC` by a debug-built exporter;
  none is loaded by a live level (4 are listed by `ROBTESTLEVEL` /
  `ALL_TRACKS_*`, the rest by no manifest). Four per racer (Bumper,
  Diddy, Tiptup, Drumstick, Krunch, Pipsy, Timber, T.T., Dixie, Tiny),
  sitting next to each racer's three shipped character-select clips, so
  about seven select-screen animations per character were made and three
  shipped; three for Taj; two for a T.T. rig with an extra bone (a held
  prop?) that no shipped model has; one for a robed Wizpig rig; and
  `0x04C5`, a second export of T.T.'s idle `0x05EF`. See `formats.md`.
- Assets only reachable through unused levels: 4 in `wish_race_test`
  (type `0x18`), 4 in `LEVEL_INTRO_PART2`, 4 in `LEVEL_DL_MINIGAMES`
  (including the headerless `0x08D8`/`0x08D9`, copies of the loose files
  `game/2264.bin` / `game/2265.bin`; the loose files are live, as the
  Download Play icon, see `formats.md`), 6 in `ALL_TRACKS_1`, 1 in
  `ARTUROTESTLEVEL`.
- Confirms earlier leads: `0x09B2`-`0x09B4` (a T.T. picture frame and its
  palette), `0x0817`-`0x081A` (a two-screen forest background) and
  `0x0CCD` (early main-menu buttons) are in no manifest, so they are never
  loaded.
- **Race notice portraits that can never show.** The HUD notice
  (`HudNotice_HandleMessage`, `0x02056348`) picks its portrait from the
  table at `0x0209B90C`: four sprites per character for four notice
  kinds. Kinds 1-3 show *another* racer (it passed you, you hit it, it hit
  you) and are only sent in offline races, where every other racer is a
  CPU racer; `PlayerInfo_RandomizeOpponentCharacters` and
  `PlayerInfo_SetPlayerCharacter` only ever give CPU racers characters
  1-8. So kinds 1-3 of the four other characters are loaded by the race
  manifests but never shown: Drumstick `0x0C09`-`0x0C0B`, T.T.
  `0x0BEB`-`0x0BED`, Taj `0x14D0`-`0x14D2` and Wizpig `0x14CC`-`0x14CE`.
  Their fourth portraits (`0x0C0C`, `0x0BEE`, `0x14D3`, `0x14CF`) are
  used: kind 4 shows the two racers battling for the lead, which can
  include the player's own character.

- **Model `0x033C` is loaded but never used.** It is listed only by the
  Dino Domain hub's manifest (`dino_domain.lev`), between the boss models
  (`0x0335` Tricky ... `0x0339` robed Wizpig, each loaded by a literal ID in
  overlay 3) and the hub prop `0x033D` (loaded by `ov01_func_020F4F98`).
  Nothing refers to `0x033C`: there is no literal, no `u16` table entry,
  and no 22-node animation clip in the hub's manifest to drive it. The model is a
  small, low-poly dinosaur (21 KB, 22-node skeleton like Tricky's)
  coloured yellow with green stripes, red/black zig-zag fins, big eyes and
  a nostrilled snout. None of the 22-node clips in the game (Tricky's,
  Bluey's and others) fits its rig, so its intended pose is unknown; the
  extracted preview is necessarily scrambled.

- **Backgrounds removed from the archive.** The BG table in ARM9 (see
  `formats.md`, "Backgrounds") still has records for three screens whose
  assets are not in `assets.bin` at all (the archive's ID list skips
  them): screen 1 (BG2, 4bpp: metatiles `0x036D`, tiles `0x036F`, tilemap
  `0x036E`, palette `0x0377`), screen 2 (BG1, 8bpp: `0x03A6`-`0x03A9`) and
  screen 85 (BG0: `0x0EF8`-`0x0EFB`). They were taken out of the build
  while their table entries stayed.

- Code names 341 asset IDs with `AssetDeps_Add` (list 0). These are
  exclusion lists (a manifest entry is loaded only when its scene's deps
  object does *not* list it, see `formats.md`); all but one of the IDs are
  in some live manifest. The exception, `0x143A` (a 512-byte, 256-colour
  palette next to `0x143B`, a graphic used by the track select and results
  screens), is named by `ResultsDeps_AddCommon` but no manifest includes
  it, so it is never loaded either way.

### Stale data at the end of `assets.bin`

The entry table ends before the file does. USA has 6,724 trailing bytes,
all of which also occur inside live entries (a leftover copy from an
earlier, longer build of the archive). EUR has 298,768 trailing bytes;
about a quarter of them appear nowhere else. Scanning that tail for
complete asset records finds 79 decodable records, 64 identical to live
assets and **3 LZ-compressed type-`0x0C` records (unpacked 0x8764,
0x95AC, 0x93A4 bytes, at file offsets 0x10A7638, 0x10AC888, 0x10B28C4)
that match no live asset** -- probably older versions of assets that were
later replaced.

### Ghosts and cutscenes (see `formats.md`)

- **Ten unused ghost recordings** `0x10C9`, `0x10CA`, `0x1110`-`0x1117`
  (3,608 bytes each): complete three-lap races in an older ghost format
  (count/value pairs, 8-byte header). No manifest, scene or code refers
  to them, and the retail player could not read them as they are.
- **Duplicate T.T. ghosts**: 15 of the 72 ghost assets are byte-identical
  copies filling the slots of vehicles a course does not allow, so there
  are 57 distinct T.T. ghosts. The 15 copies are never loaded: Time Trial
  (`TrackSelectScene_InfoPageUpdate`) starts from the course's default
  vehicle, which every course allows, and only steps to vehicles
  `Track_IsVehicleAllowed` accepts.
- **Unused cutscene shot** `0x0E07` (106 frames, 10.6 s): loaded only by the
  orphan manifest `LEVEL_INTRO_PART2`; no scene plays it.
- **Missing model, never-played scene**: the "Wizpig defeated" shot
  `0x0E17` (666 frames, 66.6 s) places static model `0x0E14`, which is in
  neither the USA nor the EUR archive. It does not matter: its scene
  `0x93` (`CutWizpigDefeated`, `LEVEL_WIZPIG_DEFEATED`) is never
  requested by any code path (the first Wizpig defeat plays `0x95`), so
  the shot never plays.
- **Robed Wizpig animations `0x03DD`/`0x03DE`**: clips for a 36-node
  robed Wizpig rig that are never played; their IDs appear only as
  exclusions in `CutsceneDeps_Collect`, and the Wizpig boss plays only
  29-node clips. Two cutscene shots (`0x0E17`, `0x12B1`) do animate that
  36-node rig but draw it on the 29-node model without remapping, so 97 of
  444 vertices of `0x0339` (79 of 451 of `0x10C2`) follow the wrong bones.
  Since `0x0E17` never plays, the glitch is visible only in `0x12B1`.
- **Older T.T. and Wizpig rigs**: `0x04C3`/`0x04C4` are T.T. clips for an
  earlier rig with one extra bone, and `0x0F5C` a robed-Wizpig clip with
  five nodes in a different order.
- **Four race camera spots never used**: the second pass of
  `TrackCamera_FindSpotForSegment` can never run, and its last pass skips
  spots whose first link is a checkpoint, which rules out two spots in
  `0x0202` and one each in `0x0214` and `0x0E0C`.

### Billboards, fonts and backgrounds (see `formats.md`)

- **Gold car and gold plane** billboard quads `0x0E70` / `0x0E71`: in no
  manifest and referenced by no code.
- **Rounded-panel background** `0x084A`-`0x084C` (metatiles, tilemap,
  8bpp tiles): every hub manifest, `Taj_tent` and `LEVEL_DWC_TEST` load
  it, but no code or table refers to it; its palette is unknown.
- **Two flower sprites that do not exist**: `BillboardProp_Init` has
  cases for object types `0x33`/`0x34` that load assets `0x089F` and
  `0x08A0`, which are missing from `assets.bin`; nothing creates those
  types.
- **Font 3 apostrophe**: font `0x0F02` maps `'` to cell 38, but the USA
  sheet has 37 cells; the apostrophe artwork in cell 36 is never used.
  The overread never happens: font 3 is passed only by
  `TrackPicker_ShowInfo`, `MpTrackPage_ShowTrack`, `MpVehiclePage_Start`
  and `ResultsScene_CreateRows` (track and world names, none with an
  apostrophe), and no data table holds font 3 (the HUD definitions use
  fonts 0 and 2, name entry 5 and 2). The EUR sheet (62 cells, `'` at 38)
  shows that 38 is the full-sheet position, kept after USA removed `.`
  and `:` from its sheet.

### Other dead data in asset formats (see `formats.md`)

- **Ghost "not good enough" flag**: ghost record `+0x30` makes
  `DataBrowser_Update` refuse a received ghost with text `0x1235` ("Time
  trial ghost not good enough to save!"), but no code ever writes a non-zero
  value there, so the message cannot appear this way.
- **Vehicle look `+0x0C`/`+0x10`**: zeroed and copied through ghosts, lobby
  sync and previews, but never set or read.
- **Wish Race point table stored twice**: world `0x0851`, the only world
  with a point table (`World_GetPoint`), holds its 114 points twice, byte
  for byte; the second copy is unreachable, and points 111 and 113 are not
  used by any track piece.
- **Wave simulation `0x02D0`** (tentative): its vertical scale `+0x30` is
  15.0 and `+0x2C` 1.0, which looks like the two values were swapped;
  several other wave-simulation fields have no reader.
- **Asset header bit 15**: a build-tool flag the game never reads; it
  differs between USA and EUR on 128 assets whose bytes are identical.
- **Two stray triangles in Walrus Cove** (world `0x0320`, USA and EUR):
  segments 16 and 21 each hold a single flat, textured triangle with blue
  vertex colours, 320 units across, at height 128 in empty space east of
  the course, about 1,550 and 1,735 units from the nearest other vertex.
  They share no vertex with any other face, and their range flags
  (`0x101`) give them neither ground nor wall collision.

### Object placements (see `formats.md`)

- **`0x0061` (`LEVEL_DL_MINIGAMES` placement list)**: a copy of
  `btc_ancient_lake` with one byte changed (record 1's gate type `0xCE`
  became `0xD2`), which misaligns the next record and orphans a link
  block. Nothing loads it; loaded as a balloon challenge it would crash
  `BalloonChallengeScene_SetupLevel`, which uses the missing gate without a
  check.
- **`Character_Select` (`0x045F`)**: 21 records, among them object types
  `0xC4`-`0xCD`, `0xDC` and `0xDD`, which have no constructor anywhere.
  The character select scene (ov07) never builds a placement list.
- **`ARTUROTESTLEVEL` (`0x0516`)**: an orphan test list (19 control
  points, 3 paths, 5 cameras and one `0xC5`).
- **Group 555**: one `ActivationZone` in Spaceport Alpha is in a spawn
  group nothing requests, so it never appears. Groups 1, 2, 200 and 201
  are requested but no record uses them.
- **Types `0x04`, `0x0D`, `0x25`**: one record each (`central_hub`,
  `dino_domain`, `Front_end_car`) with no constructor and no code that
  reads them.
- **AI path node size `0x6D` `+0x18`**: read only by
  `PlaneRacer_AISteerToward` (hub warp autopilot and boss planes), so the
  two 1.0 values on ground nodes (asset `0x0E0C`, records 66/67) are
  never read.
- **Stray tail bytes**: `Taj_tent` and `Front_end_car` end with 8 bytes
  no record uses (EUR has them twice), probably appended by the export
  tool on each save.

## Unused language tables

The ARM9 binary of **both** versions lists six text tables (see
[`formats.md`](formats.md#text-tables-assets-0x030a-0x030f)): English,
French, German, Italian, Spanish and **Japanese**.

- **USA** ships the French, German, Italian and Spanish tables
  (`0x030B`-`0x030E`, complete, 871 strings each) in `assets.bin`, but no
  level manifest lists them, so only English can ever be loaded. The USA
  archive has no `0x030F`.
- **EUR** loads the five European tables, and also contains `0x030F`, a
  **Japanese table that no manifest lists**. Diddy Kong Racing DS was
  never released in Japan, so this table (and the Japanese slot in the
  code's language list) is a leftover of a planned (or at
  least prepared-for) Japanese version. It has the USA string
  layout (871 IDs, `0x580`-`0x1512`), so it was made before the EUR text
  was finalised, and it is mostly placeholder:
  - 777 of the 871 strings are the filler `パパパパパ`, plus `DUMMY` (11),
    `DON'T TRANSLATE` (2) and English strings marked with a leading `J`
    (`JON`, `JOFF`, `JNO`, `JMUSIC VOLUME`, `JFX VOLUME`,
    `JRestore Factory Defaults`, ...); a few are plain English.
  - The language-name string reads `JAPANESE` (in English, where the
    English table says `ENGLISH`).
  - Real Japanese text: the language prompt `言語を選びなさい`, the 20
    adventure track names, the 4 battle arenas, the 10
    racers plus Taj and Wizpig, and the full set of Nintendo Wi-Fi
    Connection messages (connection errors, ID erased, service ended,
    disconnect prompts).
  - The track and arena names are the **official Japanese names from the
    N64 original** (e.g. Ancient Lake = `サンシャインレイク` "Sunshine
    Lake", Frosty Village = `クリスマスむら` "Christmas Village", Boulder
    Canyon = `リバーパレス` "River Palace", Smokey Castle =
    `バナナンキャッスル`). Checked against the Japanese N64 cartridge, which
    stores each level's Japanese name after its English, German and
    French names as 2-byte font codes (`0x80 XX`): all 24 names (20
    tracks, 4 arenas) have the same length as the DS strings and map
    onto them with one consistent code-to-character table (70 distinct
    characters, no conflicts). So whoever prepared the DS table copied
    the names from the Japanese N64 release rather than translating anew.
  - A handful of strings read like literal machine translations: "Game
    Settings" is `可聴周波選択` ("audio frequency selection"), "INVERT
    Y-AXIS" is `Pictochat の調査` ("investigation of Pictochat"), and
    Taj's first line and the "unlocking Adventure 2 also unlocks mirror
    mode" message are stilted word-for-word renderings.

Also checked: neither Banjo nor Conker (the N64 racers who became
Microsoft-owned characters after Rare's 2002 sale and were replaced by
Tiny Kong and Dixie Kong) is mentioned anywhere in either DS build --
not in any text table, unpacked asset or code module.

## Unused text

No code module of either version contains these text IDs, neither as a
literal nor in a data table:

- **Placeholder copyright text**: `0x11F7` reads `Placeholder copyright
  message` in the English table and, untranslated, in the other language
  tables (USA German has `DUMMY`, the EUR Japanese table its filler). The
  real copyright lines (`0x1505`-`0x150A`) are shown by the credits.
- **Three multiplayer options**: `Team Mode` (`0xDF6`), `Allow Cheats`
  (`0xDF9`) and `Mirror Tracks` (`0xDFA`) sit next to the live labels
  `Weapons` (`0xDF7`) and `AI Players` (`0xDF8`), but the option rows at
  ov02 `0x021002D0` use only `0xDF7`, `0xDF8` and `0x10CF`.
- **Two boss lines**: `0x118C` ("From the Sherbet Island racetracks! And
  then come back to see ME!") and `0x1191` ("From around the Snowflake
  Mountain racetracks! ..."); the cutscenes use the other wordings
  `0x12CE` and `0x05B0`.
- **Old shop labels**: the shop's item names are mostly the uppercase
  labels `0xB49`-`0xB57` (shop table `0x0209A270`, 22 items of 16 bytes:
  section, name/description text, price, unlock flag), but three of them
  are in no item: `MUSIC PLAYER` (`0xB56`) and the uppercase
  `MEANDERING MOUNT` (`0xB4D`) and `STRANGLED SHRINE` (`0xB50`), whose
  items use the mixed-case names `0x125F` and `0x1262` instead. The only
  `0x0B56` in the code is a switch-table offset.

## Debug / error text in code

- ARM9: the **out-of-memory screen** is live code. When an allocation
  fails both in its heap and in the fallback heap, `Heap_AllocLocked`
  (`0x0201F978`; EUR `0x0201FCA4`) turns the screen solid blue
  (`Error_SetupDisplay`, `Error_ClearScreen(0x7C00)`), prints in white
  `Alloc Failed (ID %d)` (the allocation's tag) and either `Why: Heap
  Corruption!` (the heap's block walk failed), `Why: Ran out of memory!`
  with `Req: %db [%dkb]` / `Avail: %db [%dkb]` (request and largest free
  block), or `Why: Unknown!`, and then hangs. It uses the same framebuffer
  printer (`Error_PrintAt`) as the card-removed and communication-error
  screens. A CPU exception shows nothing: no code installs a user
  handler, so `OSi_DisplayExContext` returns at once and the game just
  freezes (the `**** Exception Occurred ****` dump exists only in the
  prototype).
- ARM9: `Assertion (%s) failed in "%s", function "%s", line %d` is the C
  library's assert (`__msl_assertion_failed`, `0x020805B4`). Its 118 call
  sites are all in the GameSpy code of overlay 5; it writes through
  debugger semihosting and exits, so nothing ever reaches the screen.
- ov05 (Wi-Fi) keeps GameSpy/DWC debug output and asserts:
  `recv buffer size = %d`, `send buffer size = %d`,
  `unknown connect mode %d`, `decided channel = %d`, `CMD: %s`,
  `SENDXXXX(%s): Connection closed`, `RECVTOTL(%s): %d`, many
  `file.c` + condition assert strings (`gpi.c`, `gpiBuddy.c`, `gt2Auth.c`,
  `darray.c`, `hashtable.c`, ...).
- Prototype: SDK exception screen (`**** Exception Occurred ****` plus a
  register dump) and `End addr for car image %x`-style memory prints.

- Asset loader overflow report: when a level's asset set does not fit,
  `AssetSet_ReadAll` breaks into the debugger and measures the remaining
  assets as loose `"<id>.bin"` files (see `docs/formats.md`). Only
  `2264.bin`/`2265.bin` of those loose files shipped, because they are
  the live Download Play icon.

## Unused sound data

Details and proofs in [`sound.md`](sound.md). A tune can only play if a
scene definition preloads it (`Bgm_Play` refuses anything else), and a
sound effect only if a reachable level's `.lev` list loads it, so
"never loaded" below is proof of being unused.

- **Sequences (10)**: `TUNE_BLANK` (0), `TUNE_BIG_DOOR` (8),
  `TUNE_BOSS_TALK` (9), `TUNE_CONGA_PARTY2` (14), `TUNE_CONGA_1` (15),
  `TUNE_END_SEQUENCE` (16), `TUNE_DOOR_CLSD` (83), `TUNE_FMV03_TAJ_TALK`
  (88), plus the alias entries `TUNE_BEACH_02a` (96) and
  `TUNE_WIZPIG_START2` (112). Proof: no `SceneDef` names them, and
  `Bgm_Play` refuses sequences not preloaded from a `SceneDef`.
  - Six are ports of N64 sequences (matched by melody against the N64
    cartridge's sequence bank): `TUNE_END_SEQUENCE` = N64 sequence 58
    (note for note: 1,096 notes, tempo 100 in both), `TUNE_BIG_DOOR` = 51,
    `TUNE_BOSS_TALK` = 53, `TUNE_CONGA_1` = 59, `TUNE_FMV03_TAJ_TALK` = 6
    and `TUNE_DOOR_CLSD` = 17. `TUNE_END_SEQUENCE`, with its own bank, is
    by its name the N64 ending music; when Wizpig is beaten in Future Fun
    Land (`0xB8`)
    the DS plays a new tune instead, `TUNE_WIZPIGCRASH` (no N64
    counterpart), followed by `TUNE_FINAL_PARTY` (N64 sequence 60).
  - `TUNE_DOOR_CLSD` is a 3-second, non-looping jingle (5 tracks, 85
    notes, `BANK_LOBBY`, the same notes as N64 sequence 17).
- **Banks (11)**: never referenced -- `BANK_BGM` (1), `BANK_GENERIC` (7),
  `BANK_BOSS_DEFEAT` (13), `BANK_BOSS_WIN` (16); only by unused tunes --
  `BANK_BIG_DOOR` (9), `BANK_BOSS_TALK` (10), `BANK_CONGA_PARTY2` (17),
  `BANK_CONGA_1` (18), `BANK_END_SEQUENCE` (19), `BANK_BLANK` (38),
  `BANK_FMV03_TAJ_TALK` (51).
- **Sound effects never loaded (40)**: 2 `SE_start_record`, 3
  `SE_end_record`, 13 `SE_idle_01`, 16 `SE_chevy_eng_01`, 19
  `SE_chevy_acl_lp`, 21 `SE_ferr_idle`, 22 `SE_ferr_eng_01`, 38
  `SE_pillow_hit` (called by the unused cushion object), 59 `SE_waterfall`,
  75 `SE_Unlucky`, 86 `SE_OK`, 90 `SE_KeepGoing`, 95 `SE_HiThereImTT`, 98
  `SE_GoForIt`, 107 `SE_DiddyKongRacing`, 108 `SE_DoubleSpeed`, 114
  `SE_YouCanDoThis`, 116-118 `SE_TT_OT_01`-`03`, 125 `SE_TT_Scream`, 127
  `SE_BumperScream`, 143 `SE_DixieScream`, 151 `SE_DrumScream`, 159
  `SE_KrunchScream`, 167 `SE_PipsiScream`, 175 `SE_TimberScream`, 183
  `SE_TinyScream`, 191 `SE_TipTopScream`, 238 `SE_Rocket_Patrol`, 240-245
  the six Wizpig taunts, 273 `SE_crash_01`, 274 `SE_crash_02`, 276
  `SE_metal_lathe`, 277 `SE_crash_03`. Of these, 2, 3, 13, 16, 19, 21,
  22, 38, 59, 75, 90, 95, 116-118, 125 and the screams exist only in
  `SFXTESTLEVEL.lev`; 86, 98, 107, 108, 114, 277 also in other unreachable
  test manifests; 238, 240-245, 273, 274, 276 in no manifest at all.
- **Effects loaded but never played (17)**: 0
  `SE_accept_choice`, 1 `SE_go_back`, 5 `SE_gen_but_01`, 9 `SE_win_race`,
  15 `SE_skid_02`, 62 `SE_ptero_cry`, 66 `SE_monorail`, 67
  `SE_stone_rumble`, 135 `SE_DiddyScream`, 216 `SE_Taj_ComeWithMe`, 218
  `SE_Taj_SelectAChallenge`, 220 `SE_Taj_WelcomeIWill`, 224
  `SE_by_plane_01`, 235 `SE_Magna_Missile`, 236 `SE_Boost_Vortex`, 237
  `SE_Trickster_Mine`, 239 `SE_Stealth_Shield`. Proof: every path to
  `SeSlot_Play` was followed (279 play calls, 233 constant, 42 traced to
  tables, placements and RNG choices) and none produces these IDs.
- **`WAVE_SE` samples (59)**: 102, 263, 274 (in no effect's instruments),
  the 39 samples of never-loaded effects listed above, and the 17 samples
  owned by the loaded-but-never-played effects (0, 14, 25, 55, 101, 106,
  148, 153, 171, 181, 195, 196, 203, 211, 213, 241, 264).
  - **Two foreign voice clips**: 263 (44,100 Hz, 1.23 s) and 274
    (32,000 Hz, 0.95 s) are the only voice-like samples above 11,025 Hz,
    the rate of every voice line in the game. Both are a voiced two-part
    call with a long falling pitch. They are `BANK_SE` instruments 1 and
    0, in a block with a PSG and a noise instrument (2-4) ahead of the
    game's own instruments, which start at 5 and follow the effect list,
    so they look like a leftover default bank rather than game sound. The
    archive is sorted by source name, and 274 sorts between `WrongWay`
    and `You_Cant_Beat_Me`. No effect selects program 0 or 1, and none of
    the 291 effect sequences plays a note before its first program
    change.
  - **`SE_gen_but_02` removed**: sample 102 (44,100 Hz, instrument 11)
    sits between the samples and instruments of `SE_gen_but_01` and
    `SE_gen_but_03`; the effect list has no `SE_gen_but_02`.
- **Silent notes in the music**: 33 sequences (31 of them used) contain
  notes the sound driver drops because the bank has nothing for them
  (`SND_ReadInstData` fails for an empty program, a drum key outside the
  set's range, or a key above the last key split): 1,971 of 92,691
  distinct note events. The biggest cases: `TUNE_PLAYER_SELECT_LITE`,
  whose bank defines only programs 92, 96 and 127, so 10 of its 14 note
  tracks (718 notes) are silent; tracks on programs 109-116 in
  `TUNE_NEW_SPACE_REPLAY` and `TUNE_FOREST_CLOUDS_REPLAY`; and Darkmoon
  Caverns (`TUNE_DARK_MOON_LITE`), where two whole percussion tracks
  (programs 126 and 41, 70 note events) never sound. One of them, a
  two-note alternating pattern, is the same part as channel 10 of the
  N64 Darkmoon Caverns sequence.
- **SDAT player records**: `PLAYER_BGM` and `PLAYER_SE` are never applied
  (`NNS_SndArcPlayerSetup` only runs on the Wi-Fi utility's own archive);
  BGM plays on player 0 and effects on players 16-31 with SDK defaults.
- **`GROUP_STATIC`**: empty group.
- **Code**: `MusicChangeAction` (zone-triggered music change, vtable
  `0x02095FA8` unreferenced).

## Overlay 6

Overlay 6 contains no code: 277,536 bytes of zeros with a single `0x01` at
offset 0x20, loaded into the same region as the Wi-Fi overlay. It is a
preset memory pool rather than unused content, listed here because it
looks like an empty overlay at first glance.

## Unreferenced functions (dead-code candidates)

`tools/unref_funcs.py` lists functions that no instruction, pointer or
jump table in any module refers to; the full lists are in
`config/<ver>/unreferenced_functions.txt`. Most are library functions
(NitroSDK, MSL C runtime, DWC/GameSpy) that were linked in but never
called; game functions on the list are the interesting part and will be
annotated as they get named. Counts:

<!-- unref:start -->
| version | module | unreferenced / functions |
|---|---|---|
| usa | arm7 | 8 / 1123 |
| usa | arm9 | 16 / 5871 |
| usa | ov00 | 23 / 487 |
| usa | ov01 | 5 / 531 |
| usa | ov02 | 6 / 661 |
| usa | ov03 | 9 / 507 |
| usa | ov04 | 6 / 359 |
| usa | ov05 | 42 / 2085 |
| usa | ov07 | 1 / 94 |
| eur | arm7 | 8 / 1123 |
| eur | arm9 | 15 / 5891 |
| eur | ov00 | 23 / 489 |
| eur | ov01 | 5 / 531 |
| eur | ov02 | 6 / 661 |
| eur | ov03 | 9 / 507 |
| eur | ov04 | 6 / 359 |
| eur | ov05 | 42 / 2085 |
| eur | ov07 | 1 / 95 |
| demo | arm7 | 9 / 1033 |
| demo | arm9 | 18 / 714 |
| proto | arm7 | 0 / 17 |
| proto | arm9 | 21 / 282 |
<!-- unref:end -->

Earlier revisions of this list named two error screens ("Communications
Error", "Cannot read data") and a printf float-formatting path as dead
code. All three were artefacts of incomplete decoding: the error screens
are called from switch-statement cases that were not yet decoded, and the
"float formatting" entry was the second half of a variadic function that
had been split in two. The current lists are regenerated after each
decoder fix, so treat them as candidates until a function is checked by
hand.

### Classes nothing constructs

Found while naming the vtables (USA addresses):

- `UnusedMessageBox` (vtable `0x0209A18C`): a subclass of object type 0xEE that
  keeps its `Init` and `Update` and only has destructors of its own
  (`0x0205229C`, `0x020522B8`). No constructor stores this vtable and the
  object factory has no case for it.
- `WifiNameEntryState` (overlay 2, vtable `0x02100858`): a Wi-Fi menu
  state whose vtable no code refers to; the friend-name and user-name
  entry screens use their own state classes.

### Object types nothing places or spawns

See [`objects.md`](objects.md): the factory still builds `Cushion`
(`0x04B`-`0x04D`, blue/purple/red cushions racers push, with
`SE_pillow_hit`), `GrassPatch` (`0x0B3`, whose texture asset `0x10CC` is
not in `assets.bin`) and the empty `UnusedShakeDebris` (`0x03D`), but no
placement list in either version contains these types and no code
spawns them by a constant.

### Code paths that cannot run

- **Wizpig touch challenges**: boss mode 3 (the touch challenge, word
  `0x020D0C24`) has cases for both Wizpig races: `BossRace_GetVehicleType`
  puts the first Wizpig race (`0x88`) on a hovercraft instead of a car in
  mode 3, and `Scene_IsBoss87Or89InMode3` tests the second (`0x89`). The
  only code that writes 3 is `RaceDoorMenu_StartSelected` (ov01), which
  then starts `Hub_GetBossScene` of the current hub, i.e. one of the
  four guardians `0x84`-`0x87`, so neither Wizpig race ever runs as a
  touch challenge.
- **Boot scene `0x07`**: `Game_GetBootScene` returns `0x07` when the word
  at `0x027FFC20` (system shared area, never written by the game) is
  non-zero; no scene `0x07` is defined.
- **Hovercraft track speed scale**: `HovercraftRacer_InitStats`
  (`0x0202CD4C`) computes top speed `+0x8F0` with the per-track CPU
  speed scale (`Racer_GetTrackSpeedScale`, 1.0 for the player) and then
  overwrites it with the unscaled value, so a hovercraft's top speed
  never depends on the track scale (the scale still reaches CPU
  hovercraft through `Racer_GetAiSpeedForRank`).

### Functions only found by hand

Nothing calls or points to these, so the decoder first left them as
`.word` data between their neighbours; they are now code hints in
`config/<ver>/code_<module>.txt` (USA addresses, EUR in its names files):

- Six collision-surface filters next to the used ones
  (`0x0205DAD0`-`0x0205DB70`): two more "flags & 0x100 == 0" copies, and
  "flags & 0x400", "& 0x500 == 0", "& 0x40100 == 0" and "& 0x108 == 0"
  variants (`Collision_Filter*Unused`). The bit masks select which
  collision ranges a probe sees, so these are tests for surface
  combinations no object ended up using.
- `MenuActor_EnterStateIdle` (overlay 2, `0x020EAF48`): copies field
  +0x194 to +0x20 and switches the object to the state at vtable
  offset 0x44.
- Prototype soft-float compares (`0x020085B8`-`0x02008D73`): the May 2004
  build links the whole double-compare set of the floating-point library
  (`_dcmp4`, `_dcmpe4`, `_dneq`, `_dcmpeq`, `_dleq`, `_dcmple`, `_dgr`,
  `_dgeq`, `_dcmpge`, `_dun`, `_dord`, their NaN tails and two float
  quiet-NaN tails), although the car test only calls `_deq` and `_dls`.
  Retail builds strip the rest at link time.

## Wi-Fi setup utility data (`dwc/utility.bin`)

`utility.bin` is identical in both builds; what is unused depends on what
each build passes to `DWC_StartUtility` (see formats.md). Nothing in the
file is unreferenced by the code: every file is named by some language.

- **Japanese utility, both builds** (never loaded: language 0 needs the
  Japan region id 3, which no build sets):
  - the 61 `char/j*` files (83,326 bytes stored): `jb2Ap`, `jb2HlAp`,
    `jb2HlWiFi`, `jb2Menu`, `jb3HlList1-3`, `jb3List`, `jb3ListBack`,
    `jb3Way`, `jb4ApList`, `jb4Error`, `jb4HlDns0`, `jb4HlDns1`,
    `jb4HlGateway`, `jb4HlIp`, `jb4HlMask`, `jb4HlSet1-3`, `jb4HlSsid`,
    `jb4HlUsb`, `jb4HlWep`, `jb4Usb`, `jb5HlErase`, `jb5HlInfo`,
    `jb5HlMove`, `jb5HlOption`, `jb5Info`, `jb5Move`, `jb5Multi`,
    `jb5OptMenu` (`.nsc`); `jbBgHl`, `jbBgOption`, `jbBgStep1`,
    `jbBgStep2`, `jbBgStep21`, `jbBgStep3`, `jbObjMain`, `jtBgMain`,
    `jtObjMain` (`.ncg`); `jbBgOption`, `jbBgOption1`, `jbBgStep1`,
    `jbBgStep11`, `jbBgStep2`, `jbBgStep21`, `jbBgStep3`, `jbBgStep31`,
    `jbObjKb`, `jbObjMain`, `jbObjWay`, `jtBgMain` (`.ncl`); `jbMain`,
    `jtMain` (`.nce`); `jtNull`, `jtOption`, `jtStep1-3`, `jtTop` (`.nsc`);
  - `msg/jap.bmg.l` (74 Japanese messages, 2,181 bytes stored).
- **USA only**: the 200 French/German/Italian/Spanish `char/` files
  (`f*`, `g*`, `i*`, `s*`, 50 each, 333,800 bytes stored) and
  `msg/eng.bmg`, `fre.bmg`, `ger.bmg`, `ita.bmg`, `spa.bmg` (USA always
  passes English with the US flag, so it loads `usa.bmg`).
- **EUR only**: `msg/usa.bmg.l` (the US English table with the
  `1-800-895-1672` support number).
- **Cell tables**: the u16 at `+0x02 + 8i` of every `.nce` entry is
  never read.
- **Screen tiles past their tile sets**: `eb2HlAp`/`eb2HlWiFi` (rows
  3-23 use tiles 728-1009 of `ebBgHl`'s 666) and `etNull` (tiles 271,
  272, 313 of `etBgMain`'s 263). Nothing draws those tiles at run time
  (only the text canvases are drawn), so the cells show empty VRAM:
  leftover screen data.
- **Sound**: sequences 4 and 5 of the SSAR in `sound_data.sdat` (louder
  copies of sequences 0 and 1) are never passed to `DWCi_SNDlPlay`.
- **Simple Start Wi-Fi texts** (tentative): messages 13, 36-38, 42 and 55
  have text only in `usa.bmg` and `jap.bmg` and are empty strings in the
  five European tables; whether the US utility ever shows them was not
  traced (a fourth button on the connection-method screen is enabled only
  by the Japan flag).

## Download Station demo

See `formats.md` ("Demo: embedded video"):

- **A second copy of the soundtrack**: the sub-screen stream carries audio
  blocks byte-identical to the main stream's (287,192 bytes, plus an
  identical codebook block), but the player only decodes the main stream's
  audio, so the copy is never played.
- The seek table holds only frame 0 (seeking can only rewind); mode-0
  audio blocks have two always-zero bits; 16 zero bytes pad the image.
- **Decoder paths the streams never use**: the 2-wide intra and intra 4x4
  block modes (11, 15) have empty handlers and never occur; split +
  residual (8, 13) never occurs when the children are 8 or more in the
  split direction (the same splits that leave the nC arrays uncleared).
- **Audio is gated on the console type**: `OS_GetConsoleType` is a release
  stub returning 0x82000001, so the "skip audio" branch (bit 0x80000000
  clear, i.e. not retail hardware) can never run.

## Prototype-only content

See [`versions.md`](versions.md#may-2004-prototype-nitrodefaultbin): the
whole May 2004 build is content that never shipped (Diddy Kong kart model
test with `world_root` scene graph and `carRob_Mat2` material).

Inside the prototype itself (see `formats.md`, "Prototype: embedded
car/track data"):

- **Background colours 0-4**: `CarTest_UpdateClearColor` resets its index
  when it is above 5 but never increments it, so only entry 5 (blue) is
  ever shown.
- **Two blank car textures**: `Didcarblue` and `DidRed` are all-zero arrays
  the linker put in .bss (`0x020622B0`, `0x02062270`), so the image has no
  pixels for them.
- **`lambert1`**: one stray untextured triangle in the track, identical to
  collision triangle 0.
- **Dead renderer options**: wireframe, cull modes 0/1, the flip wrap mode
  and texture formats 3/4 (4x4-compressed and A5I3) are supported by the
  code but used by no material or texture.
