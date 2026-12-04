# Naming functions

Names live in `config/<ver>/names_<module>.txt` (`<address> <name>` per
line, `#` comments say where each block came from). `tools/regen.sh <ver>`
applies them. Several tools fill these files automatically; each only adds
names for addresses that are still unnamed and never reuses a name.

## 1. Byte signatures against reference objects (`tools/sigmatch.py`)

NitroSDK and the Nintendo Wi-Fi libraries are shared by every DS game of
the period, so a function compiled from the same SDK version is
byte-identical apart from addresses. `sigmatch.py` takes named functions
from reference object files, masks every relocated word and every
branch/call offset, and accepts a name only when the reference function
matches exactly one function here and that function matches no other
reference name. Placeholder names in the reference (`sub_...`, `FUN_...`,
`MOD13_...`, names ending in an address) are ignored.

Reference objects used so far come from the public Pokemon Diamond/Pearl
disassembly (same NitroSDK 3.2 generation): its ARM7 assembly, its BIOS
syscall listing, its current `arm9/asm` + overlay assembly, and the SDK
assembly files it had before they were decompiled (recovered from its git
history). Only the resulting *names* are stored in this repository. To
reproduce: export those `.s` files, strip `;` comments, drop `.include`
lines, prepend macros defining `arm_func_start`/`thumb_func_start`/
`non_word_aligned_thumb_func_start`, assemble each with
`arm-none-eabi-as -march=armv5te -mthumb-interwork`, then run

    tools/sigmatch.py <ver> <module> path/to/*.o --write

## 2. Stubs located by exact bytes (`tools/stubmatch.py`)

For tiny position-independent functions that the game never calls (and
the disassembler therefore never reaches), e.g. the BIOS-call wrappers that
retail ROMs scatter across the scrambled secure area
(`0x02000000-0x02000800`). Found stubs are also added as code entry points
in `config/<ver>/code_<module>.txt`.

## 3. Assert strings (`tools/assertnames.py`)

GameSpy/DWC code keeps its asserts: each check loads the expression, the
source file name and `__FUNCTION__`. The identifier loaded right after a
`*.c` string is the enclosing function's name. Accepted only when a
function yields exactly one such identifier and no other function yields
the same one. Generic words are denied (`time`).

## 4. Cross-version propagation (`tools/propagate.py`)

Copies names between versions (e.g. USA -> EUR, USA -> demo) when a
function's fingerprint (bytes up to the next function, branch offsets and
pointer-like words masked) is unique on both sides. A second pass uses
those unique matches as anchors: between two anchors with the same number
of functions in between, functions are paired by position if they are
the same kind (ARM/Thumb), similar in size (within 1/8) and at least 85%
of their masked bytes agree. This catches functions whose bodies differ
slightly between versions (e.g. a changed constant or a shifted literal
pool) and brought EUR from 998 to 1051 named ARM9 functions.

## 5. By hand

Game code (scene system, constructors, ...) is named by reading the
disassembly; see `docs/scenes.md` for the first batch. Add lines to the
names file with a short comment explaining the evidence.

## 6. Virtual-method slots

Once a class hierarchy's slot meanings are known from the code that calls
them, every override can be named from its vtable:

- **Scenes** (running-scene vtable): `Dtor`, `DeletingDtor`, `Start`,
  `Update`, `Shutdown`, `OnVBlank`, `OnVCount`, `OnHBlank`.
- **Cutscenes** additionally: `+0x20` `Run` (the per-frame script step,
  called by `CutsceneScene_Update` and once by the creator) and `+0x2C`
  `OnSkip` (called by `CutsceneScene_UpdateInput` when A/START or a touch
  skips).
- **Menu scenes** (`MenuScene` and the scenes that use `MenuScene_Start`)
  additionally: `+0x20` `SetupDisplay` (VRAM banks, graphics modes) and
  `+0x24` `Load` (called by `MenuScene_Start`; overrides call
  `MenuScene_Load` first).
  The full menu-scene vtable is `Dtor`, `DeletingDtor`, `Start`,
  `Update`, `Shutdown`, `OnVBlank`, `OnVCount`, `OnHBlank`,
  `SetupDisplay`, `Load`, `StateFadeIn`, `StateSlideIn`, `StateMain`,
  `PreUpdate`, `StateSlideOut`, `StateFadeOut`; `PagedMenuScene` adds
  `EnterPage`, `StatePageFadeIn`, `StatePageFadeOut` (page id at
  `+0x3CC`).
- **Scene descriptors**: every scene has a small static descriptor
  object; its functions are `<Scene>_DescriptorCtor`,
  `<Scene>_DescriptorDtor`, `<Scene>_Create` (allocates and constructs
  the scene) and `<Scene>_StaticInit` (the static initializer that
  registers it).
- **Multiplayer menu pages** (`FrontEndPage`, overlay 2 and the pages in
  the main binary): `Dtor`, `DeletingDtor`, `Start(page, scene)`,
  `Update`, `Shutdown`, `SetupDisplay`; `page+4` is the next page type,
  `page+8` the next scene id. `MultiplayerMenuScene_CreatePage` types:
  1 `MpMenuPage`, 2 `MpHostPage`, 3 `MpJoinPage`, 4 `MpCharacterPage`,
  5 `MpTrackPage`, 6 `MpVehiclePage`, 7 `WifiPage`.
- **Wi-Fi menu states** (`WifiState`, run by `WifiPage`): `Dtor`,
  `DeletingDtor`, `Enter(state, previous)`, `Update`, `Leave`,
  `IsStatic` (1 for the static state objects, 0 for heap ones, which the
  page deletes). `WifiPage` keeps the current state at `+0x4908`, the
  next state at `+0x490C`, next scene `+0x4910`, next page `+0x4914` and
  the transition type at `+0x4918`.
- **Objects**: slot 0 `Init` (called by `ObjectManager_SpawnInternal`
  after position, scale and rotation are set, before the object joins the
  manager), slot 1 `Update`, slots 2/3 `Dtor`/`DeletingDtor`. The class's
  vtable is the last one its constructor stores at offset 0; a slot is
  only named when the function appears in no other vtable.
  `tools/vtnames.py <ver> --write` does this for every object vtable
  (found by the base class's defaults in slots 4-7; a class that
  overrides some of them is still recognised by its destructor pair and
  the empty header that follows `GetSegments`), taking the class from
  an already named slot or from the one constructor that stores it. A
  vtable stored only by an unnamed constructor that subclass constructors
  call is a base class and is named `<first subclass>Base`; `X_DtorBase`
  is the non-virtual destructor the subclasses call, `X_Ctor2` a second
  constructor.
- **Class-specific object virtuals**: an object vtable is one block: the
  primary part (11 words), the `+0x48` part (index 11 `Draw` thunk, 12
  `GetSegments` thunk) and then the virtual methods the subclasses add,
  which are called through the primary pointer (`ldr r1, [vtable, #0x5c]`
  is index 23). `tools/vtslots.py <ver> --write` names every unnamed
  function in indices 4-7 and 15+ `<Class>_Vfunc<offset>` (the hex byte
  offset seen at the call sites). A function shared by several vtables
  belongs to the class the others derive from (constructors call their
  base's constructor, or store its vtable first when it is inlined);
  siblings without such a class give it to the nearest class in the same
  file, with a `B` suffix when a common base's own slot holds another
  function. `--check` recomputes the existing names. Overlays share RAM
  addresses, so vtables are keyed by module and address.
- **Racers**: `Racer` (vtable `0x02097D54` USA) is the base of object
  types 0xF7-0xFF; its vtable runs to offset 0xFC. **Missiles**:
  `Missile` (base, plays `SE_fire_missile`), `SeekerMissile` (adds a
  target racer). **Traps** (`Trap` and the mine/oil/bubble classes) have a
  third interface at `+0xA4` whose slot 0 is `OnRacerHit`.
- **Object draw methods**: the bounds interface at `+0x48` (registered
  with the world by `Object_Ctor`) has its own vtable; slot 0 is a
  compiler thunk (`this -= 0x48`, then jump) to the class's draw routine,
  e.g. `ModelObject_Draw`. Named `<Class>_Draw` / `thunk_<Class>_Draw`
  from the vtable each constructor stores at `+0x48`.
- **Address-taken handlers** (`tools/classnames.py <ver> --write`):
  this-adjusting thunks become `thunk_<target>`; functions stored in
  member-function-pointer tables or loaded from a literal pool become
  `<Class>_State<N>` (when the loader calls a `SetState` function) or
  `<Class>_Callback<N>`, the class being that of the functions that take
  the address. Run it on USA only and mirror the names: the numbering is
  per build.
- **Background layers**: see `BgLayer_*` in `names_arm9.txt`.

The placeholder names these tools give (`_Vfunc<off>`, `_State<N>`,
`_Callback<N>`, `_GetField<off>`) were then replaced by hand, reading each
function and the code that calls the slot. The slot roles below hold
across each family and every override uses the same method name:

| family | slot | method |
|---|---|---|
| objects | `0x10` / `0x14` | `OnColliderMoved` (collider slot 4, after `ColliderList_Solve`) / `OnCollide` (collider slot 3, the contact) |
| objects | `0x18` / `0x1C` | `Activate` (called by `ActivationZone_Update` on linked objects) / `HandleMessage` (link messages) |
| `TriggerObject` | `0x3C`-`0x48` | `SetupTouchCircle`, `UpdateTouchCircle` (projects it, 1 when on screen), `OnTouched` (from `TriggerVolume_NotifyOwner`), `SetTouchEnabled(bool)` |
| `Racer` | `0x40`-`0x54` | `SetAiSpeed`, `ClearVelocity`, -, `ReleaseEngineSoundSlot`, `AcquireEngineSoundSlot`, `ResetEffects` |
| `Racer` | `0x5C`-`0x68` | `PlayCharacterAnim`, `StartHitLaunch`, `UpdateHitLaunch`, `StartSlip` (oil) |
| `Racer` | `0x74`-`0x8C` | `GetAiNodeIdMin`/`Max` (0-99; planes 100-200), `InitStats`, `LoadModels`, `SpawnEffects`, `InitColliders`, AI path init |
| `Racer` | `0x90`-`0xBC` | collider radii (`GetBodyColliderRadius`, `GetCollider4E4Radius`, `GetCollider534Radius`), `GetWorldSphereRadius`, `GetWheelRadius`, `GetBoundsSize`, `CalcWheelAxes`, `CalcGroundAxes`, `UpdateSuspension`, `UpdateWheelSpring`, `GetCollisionFilter`, `SlideAlongWall` |
| `Racer` | `0xC0`-`0xFC` | `CalcSpeeds`, -, `UpdateAttachedEffects`, `UpdateLogic` (per frame: input/AI, items, hits, then `0xD0`/`0xE0`/`0xC8`), `UpdateVehiclePhysics`, `UpdateEngineSound`, `UpdateSkidDust`, `UpdateSurfaceDust`, `MoveAndCollide`, `CalcPitchRoll`, `UpdateCollisionMass`, `GetSteerAnimTime`, `UpdateCharacterAnim`, `UpdateControllerInput` (boss races), `UseWeapon`, `GetWheelAttachIndex` |
| `BossRacer` | `0x34`-`0x54` | `StateIdle`, `StateRun`, `PlayOvertakeVoice`, `UpdatePathTransform`, -, `SetRaceMode`, `OnGetReady`, `StartRace`, `GoIdle` (the last three are `BossRacer_SendCommand` 2, 3, 1) |
| `TouchControl` | `0x20`-`0x50` | `IsBrakePressed`, `IsAcceleratePressed`, `GetInput`, `GetVerticalAmount`, `GetTappedObject`, `GetDoubleTappedObject`, `GetFlickedObject`, `StartLockout`, `Activate`, `OnRaceStart`, `Deactivate`, `Stop`, `SetRaceMode` |

Address-taken handlers that turned out not to be states were renamed by
what they are: link-message handlers `<Class>_On<What>Msg`, animation node
callbacks, `GridPicker` callbacks. About 20 placeholders remain where the
slot is empty or never called (`Racer_Vfunc48`) or the field's meaning is
unknown.

## 7. Library functions by structure

Where no reference object was available, NitroSDK / NitroWiFi / MSL
functions were identified from what they do:

- **Hardware registers** a function touches (`GX_*`, `G2_*`, `G3X_*`,
  `OS_*Irq*`, divider/sqrt, `EXMEMCNT` bus helpers).
- **Command codes**: `G3B_*`, `G3C_*` by the geometry command byte each writes
  (`0x10` MtxMode ... `0x41` End); `WM_*` wrappers by the WM API id each
  passes to `WMi_SendCommand` (0 Initialize, 1 Reset, 2 End, 3 Enable,
  ...).
- **Destinations**: `GX(S)_Load*` by the VRAM/palette/OAM address or the
  `G2(S)_Get*Ptr` helper they call.
- **Source order**: SDK files are linked as units, so an unnamed function
  between named neighbours of the same file, with the expected size and
  calls, takes the name the SDK source has there (os_thread.c,
  os_spinLock.c, os_message.c, os_mutex.c, os_arena.c, os_alarm.c).
  The GameSpy SDK in ov05 (gp, gt2, qr2, natneg, gstats buckets,
  nonport/gsPlatformSocket) was named the same way: the assert strings
  (`__FILE__`/`__FUNCTION__`) give anchors in each file, and the functions
  between them follow the file's function order, checked against the
  protocol keys each one sends or parses (`\addbuddy\`, `\npr\`,
  `\rn\`, ...), the error strings it sets and what it calls.
- **Constants**: `rand` (12345, 0x7FFF), `MATH_CountPopulation`
  (0x33333333 / 0x0F0F0F0F), RTC date conversions (365, 86400),
  `SOC_InetNtoA` ("%d.%d.%d.%d").

Names found this way carry a comment with the evidence in the names file.

## 8. Structural alignment with another build (`tools/orderalign.py`)

When the only reference was built for another instruction set or by
another compiler version (the NitroDWC libraries are ARM where the game's
copies in ov05 are Thumb; NitroWiFi's libssl differs in code generation),
`sigmatch.py` finds nothing because the bytes differ. The structure still
agrees: Metrowerks emits one section per function in source order, and
the game links each object as a unit, usually in reverse order.

    tools/orderalign.py <ver> <module> refs/*.o src/*.c [--write] [--verbose]

References are object files or C sources. From a `.c` file only the
function names, the calls (in execution order: a call happens at its
closing parenthesis, after its arguments) and the string literals are
read, and only calls to functions known somewhere are kept, so macros
and debug prints drop out; sizes are then unknown. A small preprocessor
keeps only the `#if` branches of the game's build (`SDK_ARM9` or `SDK_ARM7`
by module, `SDK_FINALROM`, `SDK_CW`; unknown names are 0 as in C). This
named the CPS/SOC/WCM, DWC and GameSpy code, and SDK and NitroSystem
functions in ARM9 and ARM7 (PM, CTRDG, WM internals, the ARM7 WL driver,
`MLME_*`, `PARAMSET_*`, ...).

1. Anchors: a reference function and one of ours that load the same
   non-empty set of string literals, unique on both sides; and functions
   whose names already agree.
   Where nothing is named yet, two more kinds of seed: an unnamed
   function whose calls agree with exactly one reference function (every
   named callee in place, at least two of them and one rarely called;
   with inlining, every named call of ours in order inside the
   reference's), when no other function of ours agrees with it; and a
   function with five or more calls, at least one of them named, whose
   pattern of repeated callees is unique on both sides. Calls include
   function addresses loaded as literals (callbacks, scene handlers), and a call through a veneer
   counts as a call to its target.
2. Between two anchors from the same object, functions are paired by
   position when both sides have the same count in between and every size
   fits (Thumb is roughly 0.3-1.25x the ARM size). Where the counts
   differ (dead-stripped or inlined functions), the gap is aligned by
   dynamic programming and only pairs present in every optimal alignment,
   with agreeing calls, are kept.
3. Runs grow outward from every anchor while the neighbours have the same
   number of calls with agreeing named callees (or the same pattern of
   repeated callees); a pair without calls must also match closely in
   size.
4. Calls: a matched pair with the same number of calls names its unnamed
   callees by position. Weaker rules (the one internal callee left
   unexplained on each side; the first call, since inlining removes calls
   but keeps the order of the rest) only place a function inside the
   address range its object already covers, and may override a pairing
   made by position alone.

Steps 2-4 repeat until nothing changes. A static name that occurs in
several objects gets the object as prefix (`md5_char_from_long`,
`sha1_char_from_long`). Callees outside the references (SDK functions,
other libraries) are named the same way when every pair that calls them
agrees, wherever they are (`RTC_GetDate`, `GX_DisableBankForBG`,
`NNS_G2dFontFindGlyphIndex`, ...). Only unnamed functions get a name,
and only when it is not taken; `--verbose` lists functions that already
have a different name. Those were checked by hand and renamed to the
reference name where the match holds: e.g. the earlier guesses
`MD5_Update`/`SHA1_Update` are CPS's own `CPSi_md5_calc`/`CPSi_sha1_calc`,
and `SOCLi_Read`/`SOCLi_Write` are `SOCL_ReadFrom`/`SOCL_WriteTo`. Static
duplicates such as the several `initGraphics` keep their descriptive names.

The SDK's multiboot-parent sample (`mbp.c`) also exists twice: inside
libdwcutil as `dwc_mov_mbp.o` (`DWCi_MOV_MBP_*`, named in ov05) and as the
game's own copy in ARM9 game code, which calls the game heap instead. That
copy keeps the sample's `MBP_*` names and is not given the DWC ones.

Objects with no anchor at all (the libdwcutil scenes share every call
pattern and string) were matched as a whole: the object's functions in
reverse source order slid over the unnamed functions of ov05, accepted
where every pair's named calls agree (calls to the object's own functions
count as wildcards; a length difference of up to two is allowed when our
named calls appear in order in the reference) and only one window fits.
This is only safe inside a library's own region: run over ARM9 it pairs
game code with DWC objects, so it is not part of `orderalign.py`.

Extracting a library with `ar x` loses members: archive names are cut to
15 characters, so `sceneoptmovconfirm.o` and `sceneoptmovconfirm1.o`
both become `sceneoptmovconf` and one overwrites the other. Extract each
such member with `ar xN <count>` under its own name.

## 9. Veneers

The linker reaches far or other-mode code through small stubs: `ldr ip,
[pc]; bx ip; .word target` and, from Thumb, `bx pc; nop; ldr pc, [pc,
#-4]; .word target`. The function name belongs to the target; the stub is
`<name>_veneer`. Earlier passes had given a few stubs the name itself
(`SPI_Lock`, `PXI_Init`, `SND_Shutdown`, ...); those names moved to the
targets. One stub showed that the ARM7 function first called
`OS_JamMessage` is `OS_ReadMessage` (no wakeup, no index modulo; `OS_JamMessage`
is not linked).

## 10. Function boundary fixes

Thumb code uses `bl` as a long branch inside functions larger than the
`b` range (about 2 KB), so the recursive descent sees those targets as
function starts and splits one function into fragments. Signs of a false
start: the address is not 4-aligned, the preceding instruction falls
through, the first instruction is an epilogue, or every reference comes
from the function just before it.

- `config/<ver>/code_<module>.txt`: `<address> label` marks such a target as
  a label inside the enclosing function (`<address> arm|thumb` in the same
  file still adds an entry point).
- `config/<ver>/data_<module>.txt`: `<start> <end>` marks a range that is
  never decoded as code (tables and vtables whose bytes look like Thumb).

A name must sit on the real function start: `gpiProcessSearch` and
`DWCi_Netcheck_Thread` were first named on a fragment in the middle.
