# Research leads (to verify against the ROMs)

Facts and claims gathered while planning the project, rewritten as leads.
Each item is marked **verified** only once it has been confirmed from the
ROM data or the disassembly in this repository; everything else is an
open lead.

## General background

- Remake of the N64 *Diddy Kong Racing*, developed by Rare and published by
  Nintendo. Released in North America on 2007-02-05, Australia 2007-04-19,
  Europe 2007-04-20. Rare's first DS title.
- Banjo and Conker from the N64 game are replaced by Tiny Kong and Dixie
  Kong; Tiptup stays. Twelve racers in total, four of them unlockable
  (which four: to confirm from the unlock code/save data).
- New for DS: Nintendo Wi-Fi Connection online play (up to 6 players),
  Download Play, touch-screen minigames/tracing, a track editor, Rare
  Coins replacing bananas as Taj's shop currency, Wish Races, and a new
  world (DK Island) with four new tracks: Thunder Cove, Meandering Mount,
  Splashdown Pass and Strangled Shrine. Those four are only raced outside
  Adventure mode.
- A release for Asian markets was reportedly planned but never happened.
- Several tracks got new music (Jungle Falls, Snowball Valley, Windmill
  Plains); the old Jungle Falls theme is reused for the credits.
  **Verified**: the credits scene selects `TUNE_JUNGLE_ONE` (see
  `docs/sound.md`).

## Leads on unused / debug content

1. **Test and debug level files** in `game/`: `ARTUROTESTLEVEL.lev`,
   `BENTESTLEVEL.lev`, `ROBTESTLEVEL.lev`, `TREVTESTLEVEL.lev`,
   `SFXTESTLEVEL.lev`, `LEVEL_DEBUG_MENU.lev`, `LEVEL_DWC_TEST.lev`,
   `LEVEL_MB_TEST.lev`, `LEVEL_TEXT_MENU.lev`, `wish_race_test.lev`.
   (Presence: **verified**, see `docs/unused.md`.)
   - `ROBTESTLEVEL` reportedly is the only test map whose track model is
     still in `assets.bin`; its collision mostly treats the road as walls.
     **Verified**: its world asset `0x051A` is used by no other level.
2. **Scene/level selector variable**: a 32-bit word at `0x020D0C30` (USA) /
   `0x020D3540` (EUR) appears to hold the next scene ID. Reported values:
   `0x09` main menu, `0x0E` character select, `0x12` track select,
   `0x15`-`0x28` the 20 N64 tracks, `+0x14` for their balloon challenge,
   silver coin and token tussle variants, `0x79`-`0x7F` hubs/Taj's tent,
   `0x80`-`0x83` battle arenas, `0x84`-`0x89` boss and Wizpig races,
   `0x8A`-`0x8E` Wish Races, `0x90` title, `0x91`+ cutscenes, `0xB7`
   credits, `0xBA` possibly an unused alternate ending cutscene,
   `0xC0`-`0xC3` the four DK Island tracks (`0xC4`-`0xC7` token tussle
   variants, `0xC8`-`0xCB` again), `0x192`-`0x195` DK Island tracks,
   `0x204` ESRB screen. Many other values hang the game.
   **Verified/corrected** by the recovered scene table
   ([`scenes.md`](scenes.md)): IDs run `0x01`-`0xD0` and ESRB is `0xCC`; no
   scene definition uses the larger values above (`0x138`, `0x144`,
   `0x192`-`0x195`, `0x204`), so some other code must interpret them
   (still unresolved). `0x15`-`0x28` and `0x3D`-`0x50`
   are races, `0x29`-`0x3C` Balloon Touch Challenges, `0x51`-`0x64` a third
   race variant in ov00 -- now identified: `0x3D`-`0x50` are the Silver
   Coin challenges and `0x51`-`0x64` (plus `0xC4`-`0xC7`) Token Tussle,
   see `engine.md` --, `0x65`-`0x78` reverse BTC (files missing, hence
   the hangs), `0xBA` is `LEVEL_WIZPIG2DEFEATEDPART3.lev`.
3. **assets.bin graphics** (asset IDs inside the big archive):
   - `0x09B2` palette + `0x09B3`/`0x09B4` top/bottom of an unused T.T.
     picture frame. **Verified unused**: in no manifest, never referenced
     by code (`docs/unused.md`).
   - `0x0CCD`: early main-menu buttons. **Verified unused** (in no
     manifest, and assets can only be loaded through manifests).
   - `0x0817`-`0x081A`: a two-screen forest background tilemap, possibly
     an early character-select backdrop resembling the N64 one.
     **Verified unused** (in no manifest).
   - Reaction/emote animations for Drumstick (`0x0C09`-`0x0C0B`), Wizpig
     (`0x14CC`-`0x14CE`) and Taj (`0x14D0`-`0x14D2`): loaded but never
     shown because CPU opponents never use those characters. **Verified
     loaded**: all nine are listed by live level manifests.
4. **Audio** (`sound_data.sdat`):
   - Two Yoshi voice clips at a much higher sample rate than the rest.
   - An unused short jingle.
   - An announcer line for "DK Island", suggesting the DS-only tracks
     once had their own Adventure-mode area. **Partly verified**: it is
     `SE_dk_island` (sound effect 283); the hub-world announcer switch only
     covers the five Adventure worlds and never selects it, and no other
     code plays it (see `docs/sound.md`).
   - The N64 music for the Future Fun Land Wizpig-defeated cutscene is
     present but unused.
   - Some sequences (notably Darkmoon Caverns) contain notes for
     instruments/samples that are missing from the bank, so they are
     silent; several are percussion parts from the N64 arrangement.
5. **Level geometry**: two blue triangles placed outside the bounds of
   Walrus Cove.
6. **Crash handler**: the game has an on-screen crash/exception screen.
   Around ROM offset `0x149388` (USA) there is a block of GameSpy/DWC
   debug strings and the allocator failure messages
   ("Alloc Failed (ID %d)", "Why: Heap Corruption!", "Why: Ran out of
   memory! ...", "Why: Unknown!").
7. **Text**: a placeholder copyright message exists in the text data.

8. **What each scene shows** (observed by forcing scene IDs on a real
   game; complements the level file names in `scenes.md`): `0x09` main
   menu, `0x0A`/`0x0C`/`0x14` "join game" screens, `0x0B` searching for
   opponents, `0x0D` Nintendo Wi-Fi menu, `0x0E` character select, `0x11`
   name entry, `0x12` track select, `0x13` race results, `0x8A` the Wish
   Race menu, `0x90` title screen, `0x91` opening story and `0x96` its
   second part (Taj at the start of the game), `0x92` balloon award,
   `0x94` beach party ending, `0x95` first Wizpig defeat, `0x97`-`0x9A` the
   wish-door unlocks for Dino Domain, Dragon Forest, Snowflake Mountain and
   Sherbet Island, `0x9B` Drumstick unlocked, `0x9C` the lighthouse
   launch, `0xA9`-`0xAC` / `0xAD`-`0xB0` the T.T. and Wizpig amulet
   pieces, `0xB5` Wizpig's mouth opening, `0xB7` credits, `0xB8`-`0xBA` the
   second Wizpig defeat and ending (`0xBA` possibly unused),
   `0xBC`-`0xBF` the four trophy signposts. Many cutscenes (most boss
   before/after scenes, `0xB1`-`0xB4`, `0xB6`, `0xBB`) hang when entered
   directly, presumably because they expect state set up by the race
   before them; IDs without a definition hang too. Labels reported for
   `0x9D`-`0x9F` ("boss win/lose") disagree with their level files
   (`TRICKYBOSS_BEFORERACE` / `_WIN` / `_LOSE`); the files are
   authoritative.
9. **Online service**: Nintendo Wi-Fi Connection, and with it the
   game's online modes, shut down on 2014-05-20.
10. **Early menu button labels** in asset `0x0CCD` (see item 3): Adventure,
   Adventure 2, Single Player, Single Race, Battle, Token Tussle, Coin
   Challenge Race, Item Mode, Control Options, Sound Settings,
   Single-Card Mode, Multi-Card Mode, Share Data, New. The unused emotes
   (item 3) are Drumstick angry, Wizpig sad/angry and Taj sad/laughing
   expressions.

## Related builds handled in this repo

- `proto`: `NitroDefault.bin`, dated 2004-05-28, an IS-NITRO image titled
  "TEST CAR" -- an early car-rendering test that predates the final game's
  engine (see `docs/versions.md`).
- `demo`: the DS Download Station "Video" multiboot demo (a streamed video
  in the ARM9 binary, no filesystem).
