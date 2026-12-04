# Unused content

Like most games, Diddy Kong Racing DS shipped with things the player can never see: a cut game mode, test levels,
spare animations, voice clips, music, text and even a whole Japanese translation in the making. This page is a guided
tour of the highlights, grouped by kind. Every item here was checked against the game's code and data: "unused"
means the game has no way to load, show or play it, not just that it is hard to find. The complete, technical list
lives in [`unused.md`](../docs/unused.md).

| | |
|---|---|
| Type | Overview (cut and unused content) |
| Cut mode | Reverse Balloon Touch Challenges |
| Unreachable level files | 16 (test levels, debug menus, extra story parts) |
| Assets that can never load | 197 (USA), 195 (Europe) |
| Unused music | 10 of 126 pieces |
| Unused sound effects | 40 never loaded, 17 loaded but never played |
| See also | [Debug content](Debug_content.md), [Prerelease](Prerelease.md) |

## In the game

### Cut modes and races

- **Reverse Balloon Touch Challenges.** Every one of the twenty Adventure tracks has a reverse Balloon Touch
  Challenge set up in the code, but the level files were never put on the cartridge, so none of them can load. See
  [Balloon Touch Challenge](Balloon_Touch_Challenge.md) and [Prerelease](Prerelease.md).
- **Wizpig touch challenges.** The boss race code knows how to run touch-screen versions of both Wizpig races, but
  no menu can start them. See [Boss races](Boss_races.md).
- **A "Wizpig defeated" scene** that is never played. It would place a model that is not even on the cartridge.
  See [Story](Story.md).
- **Extra story parts.** Level files for a second part of the intro and two more story parts exist, and one 10.6-second
  cutscene shot is only listed by the unused intro part.

### Test and debug levels

Sixteen level files are never opened by the game, among them test maps named after developers (Arturo, Ben, Rob and
Trev), a sound-effect test, a debug menu, a text menu, Wi-Fi and Download Play tests and a Wish Race test track.
"ROBTESTLEVEL" even has its own simple track, but its road was set up as wall, so a kart could not drive on it.
See [Debug content](Debug_content.md).

### Characters

- **Spare select-screen animations.** About seven character-select animations were made for each racer, and only
  three per racer shipped. The rest sit in the archive in a format the finished game never loads. See
  [Prerelease](Prerelease.md).
- **Race portraits nobody sees.** During a race, little face pictures pop up when someone overtakes you or when you
  hit each other. Computer racers are always one of the eight starting characters, so the overtake and hit faces of
  [Drumstick](Drumstick.md), [T.T.](TT.md), [Taj](Taj.md) and [Wizpig](Wizpig.md) never appear. Their "neck and
  neck" faces do show up, when you are playing as them.
- **A mystery dinosaur.** The [Dino Domain](Dino_Domain.md) hub loads a small yellow dinosaur with green stripes and
  zig-zag fins, next to the guardian models, but nothing ever uses it.
- **Spare models on the select screen.** The character select screen also loads [Dixie](Dixie_Kong.md)'s cutscene
  model and an older [Drumstick](Drumstick.md) model, but never shows them there.
- **A robed Wizpig.** Animations for a version of Wizpig in robes are never played. One cutscene does drive his
  normal model with that robed skeleton, which bends some of his body the wrong way.
- Each of the ten main racers has a **scream** voice clip that is never played (see [Timber](Timber.md) for an
  example).

### Objects and scenery

- **Cushions** in three colours that racers could push around, probably meant for Taj's tent; they are placed
  nowhere. See [Timber's Island](Timbers_Island.md).
- **A patch of swaying grass** whose texture is missing from the cartridge.
- **Gold car and gold plane** billboard pictures that are never drawn. See [Car](Car.md) and [Plane](Plane.md).
- **Two flower sprites** the code can ask for but that are missing from the archive.
- **Two lonely blue triangles** floating off the edge of [Walrus Cove](Walrus_Cove.md).
- **Plane paths on tracks without planes.** Walrus Cove, Snowball Valley, Whale Bay, Pirate Lagoon and Crescent
  Island keep a computer-player flight path, though planes can never race there.
- **Spare T.T. ghosts.** Fifteen of T.T.'s 72 ghost recordings are copies for vehicles a track does not allow, and
  ten more ghosts in an older format can never be played back.
- **An unreachable trigger** in [Spaceport Alpha](Spaceport_Alpha.md), placed in a group the game never spawns.

### Music and sound

- **Ten pieces of music** are never played. Several are pieces from the N64 game, among them its ending music; the
  DS plays a new tune when Wizpig is beaten for good. See [Music](Music.md).
- **Silent notes.** Some tunes contain parts that the sound bank has no instrument for, so they are never heard. The
  character select tune loses most of its parts this way, and [Darkmoon Caverns](Darkmoon_Caverns.md) loses two
  whole percussion tracks, one of which matches a part of the N64 version.
- **Voice lines never heard:** six Wizpig taunts, the announcer saying "Unlucky", "Keep going", "Go for it", "You can
  do this", "Double speed" and "Diddy Kong Racing", T.T. saying hello, three of Taj's lines ("Come with me", "Select a
  challenge" and a welcome), clips named after the items "Magna Missile", "Boost Vortex", "Trickster Mine",
  "Stealth Shield" and "Rocket Patrol", and the racers' screams.
- **Two strange high-quality voice calls**, a short syllable followed by a long falling call, stored ahead of all the
  game's own instruments and never used by any sound. What they are cannot be proven from the data.
- **Missing button sound.** The menu sounds jump from button sound 1 to button sound 3; the sample of number 2 is
  still in the archive.
- **Recording sounds.** The [Sound Recorder](Sound_Recorder.md)'s start and stop beeps are never loaded.
- Not unused after all: the announcer's "DK Island" line plays when you pick the DK Island cup in multiplayer.

### Text

- **A Japanese translation in the making.** The European cartridge contains a Japanese text table, though the game
  never came out in Japan. Most of it is filler, but the track names are the official Japanese names from the N64
  game, and a few menu lines look like word-for-word machine translations ("Game Settings" became "audio frequency
  selection"). See [Versions](Versions.md).
- **The American cartridge** carries the full French, German, Italian and Spanish text but can never load it.
- **"Placeholder copyright message"**, a leftover string that is never shown; the credits use the real copyright
  lines.
- **Multiplayer options** "Team Mode", "Allow Cheats" and "Mirror Tracks" that no menu offers. See
  [Multiplayer](Multiplayer.md).
- **Spare guardian lines**: two alternative wordings of the "collect my balloons" speech. See
  [Boss races](Boss_races.md).
- A "MUSIC PLAYER" label that no shop entry uses. See [Taj's Wishes Menu](Taj_Wishes_Menu.md).
- "Time trial ghost not good enough to save!" can never appear, because nothing sets the flag it checks.

### Menus and graphics

- **Early main menu icons**, round buttons with a Wizpig head for Adventure, a chequered flag, a spiky mine, a Wi-Fi
  globe, Taj's lamp and more. See [Prerelease](Prerelease.md).
- A **two-screen forest background**, a **T.T. picture frame** and a **rounded panel** background that hubs load but
  never show.
- Three background screens whose graphics were removed while the table entries pointing to them stayed.

### Wi-Fi setup screens

The Nintendo Wi-Fi Connection setup screens are stored in one file with versions for several languages. Both games
carry a complete Japanese set that can never be picked, and the American game carries the French, German, Italian
and Spanish screens that only Europe uses.

### The video demo

The Download Station video stores its soundtrack twice, once with each screen's video, but only one copy is ever
played.

## Technical details

For ROM hackers and the curious (USA addresses; full evidence in [`unused.md`](../docs/unused.md)):

- **Level files.** `ARTUROTESTLEVEL`, `BENTESTLEVEL`, `ROBTESTLEVEL`, `TREVTESTLEVEL`, `SFXTESTLEVEL`,
  `LEVEL_DEBUG_MENU`, `LEVEL_TEXT_MENU`, `LEVEL_DWC_TEST`, `LEVEL_MB_TEST`, `LEVEL_DL_MINIGAMES`, `ALL_TRACKS_1`,
  `ALL_TRACKS_2`, `LEVEL_INTRO_PART2`, `LEVEL_STORY_PART2`, `LEVEL_STORY_PART3`, `wish_race_test`: no code module
  names them and no scene uses them (`tools/unref_files.py`, [`scenes.md`](../docs/scenes.md)).
- **Reverse BTC.** Scenes `0x65`-`0x78`; `reverse_btc_*.lev` and their placement assets are absent. Unused scene
  IDs: `0x00`, `0x02`-`0x08`, `0x0F`, `0x10`, `0x8F`.
- **Unloadable assets.** Only `AssetSet_ReadAll` (`0x0200DB0C`) reads `assets.bin`, always from a `.lev` manifest, so
  the 197 USA assets in no manifest can never load (`tools/asset_usage.py`, `config/usa/asset_usage.txt`): 56
  current and 11 old-format models, 42 type-`0x17` clips, 28 + 14 sprite-cell sets, 20 palettes, 4 texture bundles
  and more.
- **Cut scenes.** `0x93` (`CutWizpigDefeated`) is never requested and its shot `0x0E17` places the missing model
  `0x0E14`; shot `0x0E07` is listed only by `LEVEL_INTRO_PART2`.
- **Wizpig touch modes.** `BossScene_SpawnObjects` handles mode 2 for scenes `0x88`/`0x89`, but only
  `RaceDoorMenu_StartSelected` writes mode 3, and only from hubs `0x79`-`0x7C`.
- **Characters.** Notice portraits (table `0x0209B90C`, `HudNotice_HandleMessage`): kinds 1-3 of characters 9-12
  (Drumstick `0x0C09`-`0x0C0B`, T.T. `0x0BEB`-`0x0BED`, Taj `0x14D0`-`0x14D2`, Wizpig `0x14CC`-`0x14CE`) are never
  sent, because `PlayerInfo_RandomizeOpponentCharacters` only gives CPU racers characters 1-8. Dinosaur model
  `0x033C` (in `dino_domain.lev` only, no reference). Robed Wizpig clips `0x03DD`/`0x03DE`; shot `0x12B1` animates the
  36-node rig on the 29-node model. Spare select models `0x05F5`, `0x05CC` in `Character_Select.lev`.
- **Objects.** `Cushion` (`0x04B`-`0x04D`), `GrassPatch` (`0x0B3`, texture `0x10CC` missing), `UnusedShakeDebris`
  (`0x03D`), `UnusedMessageBox` (vtable `0x0209A18C`), `WifiNameEntryState` (ov02 vtable `0x02100858`),
  `MusicChangeAction` (vtable `0x02095FA8`). `BillboardProp_Init` cases `0x33`/`0x34` load the missing `0x089F`/`0x08A0`.
  Billboard quads `0x0E70`/`0x0E71`. See [`objects.md`](../docs/objects.md).
- **Placements.** Walrus Cove world `0x0320` segments 16 and 21; Spaceport Alpha spawn group 555; leftover plane lanes;
  `0x0061` (a broken copy of `btc_ancient_lake`); `Character_Select` list `0x045F` with types that have no
  constructor; four race camera spots `TrackCamera_FindSpotForSegment` can never choose.
- **Ghosts.** 15 duplicate T.T. ghosts (57 distinct); old-format ghosts `0x10C9`, `0x10CA`, `0x1110`-`0x1117`.
- **Sound** ([`sound.md`](../docs/sound.md)): unused sequences `TUNE_BLANK` (0), `TUNE_BIG_DOOR` (8),
  `TUNE_BOSS_TALK` (9), `TUNE_CONGA_PARTY2` (14), `TUNE_CONGA_1` (15), `TUNE_END_SEQUENCE` (16), `TUNE_DOOR_CLSD`
  (83), `TUNE_FMV03_TAJ_TALK` (88), aliases `TUNE_BEACH_02a` (96) and `TUNE_WIZPIG_START2` (112); 11 unused banks;
  40 effects in no reachable manifest, 17 loaded but never played. `WAVE_SE` samples 263 (44,100 Hz) and 274
  (32,000 Hz) are `BANK_SE` programs 1 and 0, which no effect selects; sample 102 (instrument 11) is the remains of a
  removed `SE_gen_but_02`. 1,971 of 92,691 note events in 33 sequences hit no instrument (`SND_ReadInstData` fails),
  718 of them in `TUNE_PLAYER_SELECT_LITE`. `SE_dk_island` (283) is used by `MpTrackPage_Update` for the DK Island
  cup.
- **Text** (asset `0x030A`): `0x11F7` "Placeholder copyright message"; `0xDF6`, `0xDF9`, `0xDFA` multiplayer
  labels; `0x118C`, `0x1191` boss lines; `0x1235` ghost message. Japanese table `0x030F` (EUR only, 871 IDs, 777 of
  them filler). Font `0x0F02` maps the apostrophe to a cell the USA sheet does not have, but font 3 never draws one.
- **Graphics.** `0x0CCD` (early menu icons), `0x0817`-`0x081A` (forest background), `0x09B2`-`0x09B4` (T.T. frame),
  `0x084A`-`0x084C` (rounded panel, loaded by every hub but referenced by no code), palette `0x143A`, BG table
  screens 1, 2 and 85.
- **Wi-Fi utility** (`dwc/utility.bin`): 61 Japanese `char/j*` files and `msg/jap.bmg.l` in both builds; 200
  French/German/Italian/Spanish `char/` files in USA.
- **Demo.** Stream 2 carries a byte-identical copy of stream 1's audio (287,192 bytes) that is never decoded.
- **Not unused:** overlay 6 (all zeros) is a memory pool; `game/2264.bin`/`2265.bin` are the live Download Play icon
  (registered at `0x02093630`), only their asset copies `0x08D8`/`0x08D9` are unused.

## See also

- [Debug content](Debug_content.md), [Prerelease](Prerelease.md), [Versions](Versions.md)
- [Banjo and Conker](Banjo_and_Conker.md) (what is *not* in the game)
- [`unused.md`](../docs/unused.md), [`research_leads.md`](../docs/research_leads.md)
