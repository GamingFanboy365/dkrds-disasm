# Engine

This page explains how Diddy Kong Racing DS works under the hood, first in plain words and then in detail for ROM
hackers. In short: every screen of the game is a *scene*; each scene names a level file that lists the graphics and
sounds it needs; the code for each kind of scene is loaded in and out as needed; and everything that moves or can be
touched on a track is an *object* placed from a layout list. The game is built on Nintendo's standard DS development kit
(NitroSDK), with Nintendo's sound system and Wi-Fi libraries.

| | |
|---|---|
| Type | Technical overview |
| Platform | Nintendo DS (ARM9 main CPU, ARM7 sound and wireless CPU) |
| Code | one main program, 8 overlays, one ARM7 program; 11,718 functions (USA) |
| Scenes | 198 definitions (menus, races, hubs, bosses, cutscenes) |
| Object types | 351 numbers in the object factory |
| Data | `assets.bin` archive, 146 level files, one sound archive |
| Asset IDs | scene table `0x0208D1B4` (USA), progress record `0x020D14BC` |

## In the game

### Screens are scenes

The title screen, the main menu, character select, each hub, each race, each boss race and each cutscene is a
separate *scene* with its own number. Moving from one to another (say, from the Dino Domain hub into
[Ancient Lake](Ancient_Lake.md)) means asking for the next scene: the game fades out, throws away everything the
old scene loaded, loads what the new one needs and starts it. That is why each track, hub and cutscene has a short
loading pause.

The same track appears in several scenes, one per mode: Ancient Lake has a race scene, a
[Balloon Touch Challenge](Balloon_Touch_Challenge.md) scene, a [Silver Coin Challenge](Silver_Coin_Challenge.md)
scene and a Token Tussle scene, all sharing the same track model.

### Level files say what to load

Each scene names a level file, such as `forward_ancient_lake.lev`. Despite the name, it holds no geometry: it is just
two lists of numbers, the assets to load from the big `assets.bin` archive and the sound effects to load from the
sound archive. Because the game can only load what a level file lists, anything that no reachable level lists can
never appear. That simple rule is how most of the [unused content](Unused_content.md) was proven.

One level file covers every racer and vehicle combination. When the race starts, the game crosses off the
characters and vehicles that are not racing, so their models, animations and voices are skipped.

### Code that comes and goes

The DS has little memory, so the game keeps only the core of its code loaded and swaps the rest in when needed.
These swappable pieces are called *overlays*. There is one for races (also used for Balloon Touch and Token Tussle),
one for hubs, one for the menus, one for boss races and one for cutscenes, and they all take turns in the same piece
of memory. A second area holds either the Wi-Fi code or the character select and shop screens.

### Objects

Racers, weapon balloons, coins, zippers, trees you can shake, doors, Taj, the bosses: all of these are *objects*.
Each track has a layout list that says which object goes where, and some objects are put in groups that only appear
in certain modes. For example, coins only appear in Adventure, silver coins only in the Silver Coin Challenge, and
Tricky's rematch adds a group of extra trees. Each object is a little state machine: it runs one routine at a time
(waiting, spinning, popping) and switches routines when something happens.

### Tracks and drawing

A track model is cut into sections. Each section knows which other sections can be seen from it, so the game only
draws what could be on screen, which is important on a DS. The same model also provides the collision surfaces;
every surface carries flags that say what kind of surface it is, for example whether racers can drive on it or
bump into it as a wall.

### Sound

The music and sound effects live in one sound archive. A scene can only play the pieces of music its definition
names, and only the sound effects its level file lists. Each track has three tunes: the race music, the finish jingle
and the replay version. See [Music](Music.md).

### Two screens and the stylus

The top screen shows the 3D view, and the bottom screen shows the track map, menus or touch challenges. Text is drawn
as sprites, laid out with one of six fonts. Menus and gameplay take turns reading the buttons and the touch screen,
so a pop-up box can take over the A button from the screen behind it.

### Saving your progress

Your adventure is kept in one record: balloons, keys, amulet pieces, which races you have won, coins and so on.
[Adventure 2](Adventure_2.md) reuses the same record. When you start it, the old progress is wiped and the game
simply pretends the first adventure is complete from then on. See [Options and saving](Options_and_saving.md).

### Playing together

Single player, local wireless, Download Play and Wi-Fi all go through one common "network session" interface, with a
message system that sends small packed messages to the other consoles. See [Multiplayer](Multiplayer.md).

## Technical details

For ROM hackers and the curious (USA addresses; more in [`engine.md`](../docs/engine.md),
[`scenes.md`](../docs/scenes.md), [`objects.md`](../docs/objects.md) and [`sound.md`](../docs/sound.md)):

- **Modules.** ARM9 static binary at `0x02000000` (plus ITCM `0x01FF8000` and DTCM `0x027E0000` autoloads) and
  overlays 0-4 sharing region A (`0x020E2200`), 5-7 sharing region B (`0x02101380`). Overlay 0 races, Token Tussle,
  battles and Balloon Touch; 1 hubs; 2 front end, multiplayer menus, track select, results and the Wish Race menu;
  3 bosses; 4 cutscenes; 5 Nintendo Wi-Fi Connection (DWC and GameSpy); 6 no code, 277,536 zero bytes used as a
  memory pool when ov05 is not loaded; 7 character select and the wishes/name-entry screen. ARM7: a 0x1B0-byte loader
  with its code in WRAM and main-memory autoloads.
- **Boot.** `_start` runs `NitroStartUp` and `__call_static_initializers` (which builds every scene definition),
  then `NitroMain` tail-calls `Game_Init`. It registers VBlank, HBlank, VCount and cartridge interrupts (forwarded to
  the current scene object `0x027E0BC8`) and `Game_OnCardPulledOut`. `Game_GetBootScene` picks the first scene:
  `0xCC` (ESRB), or `0x0A` for a Download Play child.
- **Scenes.** Each scene is a global object built by `Scene_Ctor` (`0x020417D4`) around a `SceneDef` (`+0x00` ID,
  `+0x04` level name, then class-specific fields such as tunes, world asset, placement list and ghost IDs) and linked
  into a list that `Scene_Find` walks. Scenes defined in an overlay exist only while it is loaded.
  `Game_RequestScene(id)` queues a change and `Game_ChangeScene` performs it. Running-scene classes: `RootScene`,
  `MenuScene` (front end, wishes), `RaceScene`, `TokenTussleScene`, `BalloonChallengeScene` (ov00), `HubScene`
  (ov01), `BossScene` (ov03), `CutsceneScene` and 52 `Cut<Name>` subclasses (ov04), `CharacterSelectScene`,
  `WishesScene` (ov07). The scene base class owns the screen fader (brightness -16..16 per screen through
  `BLDY`).
- **Assets.** `AssetSet_AddManifest` reads a `.lev`, `AssetSet_ReadAll` (`0x0200DB0C`) reads each listed entry with
  `AssetArchive_Read` (binary search over the archive's ID list) and `AssetSet_Decompress` unpacks LZ77, Huffman or
  RLE. `ALWAYS_LOADED.lev` fills a permanent set (`0x020A2DF0`), level manifests a second set (`0x020A2DC0`).
  `Asset_Get(id)` (`0x0200E09C`) searches the level set, then the permanent one. `AssetDeps_Add` builds exclusion
  lists (`RaceDeps_Collect`, `Vehicle_DeclareAssets`, `Character_DeclareVoiceSounds`). Formats in
  [File formats](File_formats.md).
- **Objects.** `Object_CreateByType` (`0x0205A5E0`) switches over 351 types (0-`0x15E`); `Object_Spawn` and
  `ObjectManager_SpawnFromPlacement` (`0x0200EE70`) create, place and initialise them. Base layout: vtable `+0x00`,
  type `+0x0C`, handle `+0x10`, state (member-function pointer) `+0x18`, position/scale/rotation `+0x20`/`+0x2C`/
  `+0x38`, flags `+0x44`. `Object_SetState` and `Object_StateJustEntered` drive the state machines. Placement lists
  (`PlacementList_Init`, `0x0200E8A0`) hold spawn groups that scenes request (5 Adventure coins, 6 silver coins,
  103 weapon balloons, 104-106 boss modes, 200-202 per vehicle).
- **Worlds.** Type `0x9A` assets: segments, per-segment visibility bit masks (`World_GetVisibility`,
  `World_IsSegmentVisibleFrom`), a segment split tree, a texture bundle and per-texture surface flags read by the
  collision code (`CollisionResult_GetTextureFlags`); face ranges carry flags such as `0x400` (racer ground). Collision
  probes pick surfaces with filter functions (`Collision_FilterCar` and others).
- **Graphics.** VRAM banks by use index (`Vram_AssignBanks`, `0x02017B90`); textures registered by name hash
  (`TextureBundle_Register`); sprites are 0x44-byte nodes in lists (`Sprite_Ctor`, `SpriteList_Update`), text sprites
  pick the smallest of 38 sizes that fits (`TextSprite_SetText`); HUD elements are created and messaged by ID
  (`Hud_Create`, `Hud_Send`); backgrounds come from a table of 91 screens (`BgTable_Find`, `BgScreen_Load`), with a
  scrolling layer for the big course maps.
- **Input.** `Input_Update` (`0x02018200`) with priority handlers that claim keys (`Input_AddHandler`,
  `Input_Read`); `Touch_Update` (`0x020171D0`); `KeyRepeat_Update` for held directions; the microphone through
  `Mic_Open`.
- **Sound.** `Sound_LoadScene` (`0x0201C3F0`) loads up to three tunes named by the `SceneDef` and the effects listed
  by the `.lev`, building a reduced copy of `BANK_SE`; `Bgm_Play` refuses any tune that was not preloaded, and
  `Sound_PlaySEEx` any effect not loaded. Handles from `Sound_PlaySE` encode channel kind and slot.
- **Progress.** Record at `0x020D14BC`, game mode at `0x020D0C2C` (0 Adventure, 2 Adventure 2, 1 probably Tracks
  mode). Starting Adventure 2 runs `Progress_Clear` and `Progress_SetAdventure2Started`; afterwards the Adventure
  getters report a finished game (47 balloons, every flag set).
- **Network.** `Net_GetSession` (`0x027E0080`) points to a session object with a 24-method interface (local
  wireless, Download Play and Wi-Fi classes); `LinkManager_Send` queues bit-packed messages (up to 196) for a player
  mask, and each message type has a handler (`LinkManager_SetHandler`).
- **Naming.** All functions are named; how the library parts were identified (SDK signatures, assert strings,
  cross-version matching) is described in [`naming.md`](../docs/naming.md).

## See also

- [File formats](File_formats.md), [Glossary](Glossary.md), [Debug content](Debug_content.md)
- [Music](Music.md), [Multiplayer](Multiplayer.md), [Options and saving](Options_and_saving.md)
