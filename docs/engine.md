# Engine notes

Runtime systems recovered from the code (addresses are USA ARM9). Object
layout and the object factory are in [`objects.md`](objects.md).

## Network session

A global at `0x027E0080` points to the current network session object, or
is NULL in single player (`Net_SetSession` / `Net_GetSession`). Code that
cares about multiplayer asks `Net_IsConnected()` (session method `+0x10`)
and `Net_GetLocalPlayerId()` (method `+0x20`, 0 when offline); several
objects compare the latter with a stored player ID to tell whether they
belong to the local player.

Three session classes share the interface (vtables of 24 methods):

| vtable | instance | notes |
|---|---|---|
| `0x0209375C` | -- | base class (`0x0200B9A8`), state block at `0x020A0C80` |
| `0x02093484` | `0x0209E2D8` | derived from the base; installed temporarily by `0x020095F4`, which saves and later restores the previous session |
| `0x020934F8` | `0x0209E360` | Nintendo Wi-Fi Connection: calls into overlay 5 and builds the matchmaking filter `game_mtype = 'DKR'` |

Messages between consoles go through a **link manager** (a 0x4540-byte
object at `0x027E0BBC`, created while multiplayer menus and races are
active): `LinkManager_Send(link, data, size, destination mask)` queues a
bit-packed message (up to 196 queued) for the players in the mask
(`Net_GetConnectedMask()`, or `0xFFFF` for everyone), and each message
type has one registered handler (`LinkManager_SetHandler`).

## Sprites

2D sprites are 0x44-byte nodes (vtable `0x02093A9C`, `Sprite_Ctor`) kept
in linked lists (`SpriteList_Add`, `SpriteList_AddAt`). Each refers to a
type-`0x00` asset (`Sprite_SetAsset`): byte 3 of the asset data tells a
4bpp sprite-cell set (0) from an 8bpp one (1, sets sprite flag `0x20`),
matching the two subtypes in [`formats.md`](formats.md). `+0x28` selects
the screen (1 = sub screen); character VRAM comes from pool 4 or 5
(`VramPool_Alloc`). Flag changes (`Sprite_SetFlags` / `Sprite_ClearFlags`,
flags at `+0x3C`) set bit `0x4000` so the sprite is re-uploaded.

Sprite methods (vtable `0x02093A9C`): destructor, deleting destructor, an
empty hook, `Sprite_SetPosition` (fx32 x/y at `+0x30`/`+0x34`; new
sprites start at the off-screen value `0xBDE31000`) and `Sprite_Remove`.
Removal is deferred: `Sprite_Remove` only sets flag `0x2000`, and
`SpriteList_Update` later unlinks and deletes flagged sprites while
updating the rest. Scale and rotation are s16 values at `+0x14`, `+0x16`
and `+0x0E` (`Sprite_SetAffine`).

Text is drawn as **text sprites** (0xBC bytes, vtable `0x02093AB8`, a
Sprite subclass; `SpriteList_AddText`). `TextSprite_SetText` copies the
UTF-16 string (usually from `Text_Get`), lays it out with one of six
fonts (`Font_Get`, table at `0x02093DC0`), and then chooses the smallest
entry of a 38-entry size table (`0x02093B94`: each entry gives a pixel
width/height and the VRAM bytes it needs) that fits the laid-out text,
so each string only takes the sprite memory it needs.

## Screen fades

A fader object keeps a brightness per screen (0 = top/main, 1 =
bottom/sub) from -16 (black) to 16 (white) and moves it towards a target
each frame, writing the hardware blend registers (`BLDCNT`/`BLDY`).
`Fader_FadeInMain/Sub(fader, white)` start at +-16 and fade to 0;
`Fader_FadeOutMain/Sub` do the reverse. Front-end pages pick a
transition style by number (`FrontEndPage_SetTransition`, overlay 2).

## VRAM banks

`Vram_AssignBanks` (`0x02017B90`) maps a use index to the NitroSDK bank
setters: 0 texture, 1 texture palette, 2 BG, 3 sub BG, 4 OBJ, 5 sub OBJ,
6 LCDC, 7 OBJ extended palette, 8 sub OBJ extended palette. The
VRAM allocator pools use the same indices: textures free their image
data to pool 0 and their palette to pool 1 (`Texture_FreeVram`), and
sprites allocate from 4/5 (main/sub OBJ).

## HUD elements

A manager object (global `0x020D2EC8`) owns the race/menu overlay
elements. Overlays create them by ID with a screen position
(`Hud_Create(id, x, y, ...)`; e.g. `0x80, 0x60` is the centre of the
256x192 screen) and talk to them by ID afterwards:
`Hud_Send(id, msg, value)` -- message 3 shows an element and restarts
its timer, 4 hides it, anything else goes to the element's own handler.
The manager embeds a factory object per element class (twelve vtables at
`0x0209B848`-`0x0209B8CC`, each with a single create method); all
element classes derive from `HudElement_Ctor` (`0x02055468`).

## Input

`Input_Update` (`0x02018200`) reads the buttons from `KEYINPUT` plus X/Y
(passed up by the ARM7 at `0x027FFFA8`), keeping "held" at `+0x0A` and
"newly pressed" at `+0x08` of the global input object (`0x027E0C48`).
Menus and gameplay register **handlers** with a priority
(`Input_AddHandler`); each handler has a mask of the keys it claims
(`+0x0E`). `Input_Read(input, handler)` returns the keys minus those
claimed by higher-priority handlers, so a pop-up can take the A button
away from the screen beneath it. `KeyRepeat_Update` is the auto-repeat
timer (initial delay, then repeat interval) used for held directions.

Touch screen: `Touch_Update` (`0x020171D0`) samples the NitroSDK touch
panel each frame and keeps the current and previous stylus position,
a "down" flag and a "just touched" flag (`Touch_IsDown`,
`Touch_JustTouched`, `Touch_GetPos`).

## Sound handles

`Sound_PlaySE` returns a handle: the low two bits select the channel
kind, bits 4-7 the slot, and bits 2-3 = 1 mark an indirect handle that
goes through a 20-entry reference table (`0x020D072C`). `Sound_Stop` and
`Sound_IsPlaying` take such handles; an object typically keeps its handle
and clears it once `Sound_IsPlaying` returns 0.

## Progress record and game modes

The adventure progress lives in one record at `0x020D14BC`. A game-mode
global at `0x020D0C2C` selects how it is read: **0 = Adventure, 2 =
Adventure 2**, and 1 is most likely Tracks mode (it skips all the
adventure-specific handling).

- Unlock flags at `+0x04` (`Progress_HasFlags`), bit sets at `+0x08` and
  `+0x0C` (`Progress_SetBit08/0C`), golden balloons at `+0x23`
  (`Progress_GetBalloons` / `Progress_AddBalloon`), a per-hub bit set at
  `+0x6A` (`Progress_SetHubFlag`), a flags word at `+0x508`
  (`Progress_*MiscFlags`), and one byte per adventure at `+0x114`
  (Adventure) / `+0x115` (Adventure 2) (`Progress_SetAdventureFlags`).
- **Adventure 2 reuses the same record.** When the player first starts
  Adventure 2, character select (overlay 7) clears the record
  (`Progress_Clear`, 0x28 bytes) and sets the byte at `+0x64`
  (`Progress_SetAdventure2Started`). From then on, whenever the mode is
  Adventure, the getters report a finished game: every flag test passes,
  the balloon count reads 47 and `Progress_GetIntroStage` reads 4, because
  the Adventure 1 data itself has been overwritten.

## Startup and interrupts

crt0 (`_start`) installs `OS_IrqHandler` at DTCM + 0x3FFC, runs
`_fp_init`, `NitroStartUp` and `__call_static_initializers` (which builds
the scene definitions, see `scenes.md`), then jumps to `NitroMain`, which
tail-calls `Game_Init`. `Game_Init` registers four interrupt handlers
with `OS_SetIrqFunction` -- VBlank, HBlank, VCount and the GBA-slot
interrupt -- and sets `Game_OnCardPulledOut` as the card-removal callback
(it shows the "Game Card has been removed" screen). The VBlank, HBlank
and VCount handlers forward to methods `+0x14`, `+0x1C` and `+0x18` of the
current scene object (`0x027E0BC8`), so each scene can run its own
per-frame interrupt work.

A running scene object (`SceneBase_Ctor`, vtable `0x02098BC0`) has this
vtable layout: `+0x00` destructor, `+0x04` deleting destructor, `+0x08`
start (called by `Game_ChangeScene` right after creating it), `+0x0C`
per-frame update, `+0x10` shutdown, and `+0x14`, `+0x18`, `+0x1C` the
VBlank, VCount and HBlank hooks above (empty in the base class). The
screen fader is part of this base object, which is why every scene can
fade. Menu screens (front end, character select, wishes) derive from
`MenuScene` (`MenuScene_Ctor`, vtable `0x0209910C`): it owns a sprite
list, an object manager and an input handler, and runs a state machine
like game objects do (`MenuScene_SetState`, state at `+0x354`), keeping
the previous state. Cutscenes (overlay 4) share
a base class (`CutsceneScene_*`, vtable `0x020E8468`) whose destructor
(`CutsceneScene_BaseDtor`, called by every cutscene) removes the input
handler, deletes the scene's objects and stops its worker thread; A,
START or a tap advances/skips (`CutsceneScene_UpdateInput`).

Running-scene classes (USA), matched to scenes through the scene table:
each scene object's vtable slot 0 is a creator (`<Class>_Create`) that
allocates the running scene and calls its constructor.

| vtable | module | class | scenes |
|---|---|---|---|
| `0x02098BC0` | ARM9 | `SceneBase` | -- |
| `0x020999AC` | ARM9 | `RootScene` | `0x01` (boot/root, no level) |
| `0x0209910C` | ARM9 | `MenuScene` | base of all menu scenes |
| `0x02099154` | ARM9 | `MenuScene` subclass | base of `FrontEndScene` and `WishesScene` |
| `0x020F7D00` | ov00 | `RaceScene` | races `0x15`-`0x28`, Silver Coin challenges `0x3D`-`0x50`, Wish Races `0x8B`-`0x8E`, DK Island `0xC0`-`0xC3`, `0xC8`-`0xCB` |
| `0x020F84FC` | ov00 | `TokenTussleScene` | Token Tussle `0x51`-`0x64` and `0xC4`-`0xC7`, battle arenas `0x80`-`0x83` |
| `0x020F88A8` | ov00 | `BalloonChallengeScene` | `0x29`-`0x3C` and the cut reverse challenges `0x65`-`0x78` |
| `0x020F5F94` | ov01 | `HubScene` | hubs `0x79`-`0x7F` |
| `0x020EF85C` | ov03 | `BossScene` | boss races `0x84`-`0x89` |
| `0x020FF368` | ov02 | `EsrbScene` | `0xCC` |
| `0x021003B8` | ov02 | `MultiplayerMenuScene` | `0x0A`-`0x0D`, `0x14` |
| `0x021006D4` | ov02 | `TrackEditorScene` | `0x8A` (Wish Race menu, `LEVEL_FE_TRACK_EDITOR`) |
| `0x02100CD0` | ov02 | `FrontEndScene` | `0x09` (main menu) |
| `0x020FF4D0`, `0x020FFC6C` | ov02 | menu scenes | probably track select `0x12` / results `0x13` |
| `0x020E8468` + 52 subclasses | ov04 | `CutsceneScene`, `Cut<Name>` | every cutscene `0x90`-`0xBF`, `0xCD`-`0xD0` |
| `0x02108E24` | ov07 | `CharacterSelectScene` | `0x0E` |
| `0x02108D58` | ov07 | `WishesScene` | `0x11` (`LEVEL_FE_WISHES`; shows the name-entry screen) |

The race, hub and boss scenes are defined in ARM9 but their classes live
in overlays 0, 1 and 3 (the ARM9 creators call the overlay constructor),
so the scene table also tells which overlay each gameplay scene needs.
`TokenTussleScene` runs Token Tussle on the 20 Adventure tracks and the
four DK Island tracks, plus the four battle arenas; Silver Coin
challenges (`0x3D`-`0x50`) run in the ordinary `RaceScene`.

Scene changes go through `Game_RequestScene(id)`; `Game_ChangeScene`
applies the request (memory/asset reset, then the new scene's first
method).
