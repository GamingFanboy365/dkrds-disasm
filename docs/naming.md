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
- **Objects**: slot 0 `Init` (called by `ObjectManager_SpawnInternal`
  after position, scale and rotation are set, before the object joins the
  manager), slot 1 `Update`, slots 2/3 `Dtor`/`DeletingDtor`. The class's
  vtable is the last one its constructor stores at offset 0; a slot is
  only named when the function appears in no other vtable.
  `tools/vtnames.py <ver> --write` does this for every object vtable
  (found by the base class's empty slots 4 and 6), taking the class from
  an already named slot or from the one constructor that stores it.
- **Object draw methods**: the bounds interface at `+0x48` (registered
  with the world by `Object_Ctor`) has its own vtable; slot 0 is a
  compiler thunk (`this -= 0x48`, then jump) to the class's draw routine,
  e.g. `ModelObject_Draw`. Named `<Class>_Draw` / `thunk_<Class>_Draw`
  from the vtable each constructor stores at `+0x48`.
- **Background layers**: see `BgLayer_*` in `names_arm9.txt`.

## 7. Library functions by structure

Where no reference object was available, NitroSDK / NitroWiFi / MSL
functions were identified from what they do:

- **Hardware registers** a function touches (`GX_*`, `G2_*`, `G3X_*`,
  `OS_*Irq*`, divider/sqrt, `EXMEMCNT` bus helpers).
- **Command codes**: `G3B_*` by the geometry command byte each writes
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
