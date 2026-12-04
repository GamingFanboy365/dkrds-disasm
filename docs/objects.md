# Game objects

Objects (karts, items, scenery, effects ...) share a base layout:
position at `+0x20` (`Object_SetPosition`), scale at `+0x2C`
(`Object_SetScale`), rotation at `+0x38` (`Object_SetRotation`), flags at
`+0x44`.

- `Object_CreateByType` (`0x0205A5E0` USA) is the factory: a switch over
  351 object types (0-`0x15E`). 208 types construct a class directly --
  `operator_new(size)` then the constructor -- with 157 distinct
  constructors (some in overlays); a few more go through shared helper
  functions, and the rest fall through to the default handler. USA and EUR
  have the same table shape; 53 types are spawned by a constant somewhere
  in the code.
- `Object_Spawn(manager, type, ...)` (`0x0200EEEC`) creates an object
  through the factory, sets position, scale 1.0 and rotation 0, calls its
  first virtual method and adds it to the manager
  (`ObjectManager_Add`). Handles come from `Object_NewHandle` (a running
  counter with a kind in the top 4 bits).

`tools/objects.py <ver>` writes the table (type, size, constructor, and
whether code spawns that type by a constant) to
`config/<ver>/objects.txt`.

The second list in each `.lev` manifest is **not** this type space: it
holds sound-effect IDs (see [`formats.md`](formats.md)), so it cannot be
used to declare object classes unused.

## Base object layout (partial)

From `Object_Ctor` (`0x0200E6BC` USA), `Object_Dtor` (`0x0200E770`) and their helpers:

| offset | meaning |
|---|---|
| `+0x00` | primary vtable |
| `+0x0C` | factory type (`ObjectManager_FindByType` compares it) |
| `+0x10` | handle (`Object_NewHandle`: counter \| (kind + 1) << 28); handles 0-7 are the racers, which the manager also keeps in direct slots (`ObjectManager_FindByHandle`) |
| `+0x18` | current state: an 8-byte C++ member-function pointer (function, adjustment) |
| `+0x20` / `+0x2C` / `+0x38` | position / scale / rotation (read by `Object_GetMatrix`) |
| `+0x44` | flags: bit 0 = deletion requested (`Object_Destroy`), bit 1 = state just changed |
| `+0x46` | update priority: `ObjectManager_Add` keeps the list sorted by it |
| `+0x48` | secondary base: bounding box (vtable, then min corner at `+0x54` and size at `+0x60`), registered with the world |

Objects are state machines. `Object_SetState(obj, &Class::State)` stores
the handler and sets bit 1; each handler starts with
`Object_StateJustEntered(obj)`, which tests and clears that bit, so the
handler can run its one-time setup on the first frame.

## Class names

Object classes without a known role are named after their factory type:
`ObjNNN_Ctor` is the constructor `Object_CreateByType` calls for type
`0xNNN` (the lowest type when one constructor serves several), and
`ObjNNN_Update` / `_Dtor` / `_DeletingDtor` are slots 1, 2 and 3 of the
class's own vtable. Base vtable (`0x02093878` USA): slot 1 `Object_Update`
(per-frame update, empty in the base class, called by
`ObjectManager_Update`), slot 2 `Object_VDtor`, slot 3
`Object_DeletingDtor` (called by `ObjectManager_DeleteAll`); the remaining
slots are empty hooks plus a bounds query. Methods are only named when
the vtable belongs to that constructor alone and lives in ARM9 (some
constructors install a final vtable from an overlay; those classes keep
only the `_Ctor` name for now). Classes whose role is known keep a
descriptive name (`Mine_Ctor`, `OilSlick_Ctor`, `HomingMissile_Ctor`,
`GoldenBalloon_Ctor`, ...).

## Identified classes

Roles found while naming; classes with a known role are renamed from
`ObjNNN` to a descriptive name (the table gives both; "probably" marks an inference from sounds and texts only).

| type | module | class | role |
|---|---|---|---|
| `0x029` | ov01 | `HubDoor` | hub rock door; opens with all of a world's balloons (text `0x5A4`) |
| `0x042` | ov01 | `LampCloud` | cloud particles sent toward the camera by the magic lamp |
| `0x056` | ov00 | `TouchBalloon` | Balloon Touch Challenge balloon (50, popped by touch) |
| `0x058` / `0x105` | ov00 | `TouchBanana` / `BananaSack` | item dragged with the stylus onto a target (`SE_banana`; probably a banana) / its drop target |
| `0x05B` | ov01 | `BlowOutTorch` | target with a flame that you blow out with the microphone (`SE_flame_out`) |
| `0x05D` | ov01 | `TajFinishLine` | finish-line plane of a Taj challenge race |
| `0x05E` | ov01 | `TajRival` | rival racer of Taj's challenges (follows paths 0x32-0x34) |
| `0x05F` / `0x108` | ov01 | `ShapePuzzle` / `ShapePuzzleCanvas` | draw-a-shape puzzle (64-cell touch mask, 3 shapes; rewards include a key) / its paint canvas |
| `0x061` | ov01 | `ScratchCardGame` | probably scratch cards: three paint canvases, dust blown away with the microphone |
| `0x073` | ov01 | `Taj` | Taj (vehicle and challenge menus) |
| `0x074` | ov00 | `BattleEgg` | battle-mode egg (`SE_egg_fall`, hatches after 900 frames in a nest) |
| `0x075` | ov00 | `TussleToken` | Token Tussle token (10 to win) |
| `0x0AD` / `0x107` | ov01 | `PalmCatapult` / `Coconut` | probably a slingshot / its shot |
| `0x0AF` | ov01 | `CarveRock` | rock you carve a shape into on an 8x8 touch grid |
| `0x0B2` | ov03 | `BlueySnowball` | rolling object on a spline path that grows (`SE_aval_01`; probably a snowball) |
| `0x0B4` | ov01 | `MagicLamp` | Taj's magic lamp (rub it six times; text `0x586`) |
| `0x0C2` | ov03 | `IceBlock` | ice block (`SE_ice_smash`) |
| `0x0DE` | ov03 | `WizpigBoss` | Wizpig (on foot) |
| `0x0DF` / `0x15B` | ov03 | `WizpigRocketBoss` / `RocketExhaust` | Wizpig's rocket race / its exhaust jet |
| `0x0E0` | ov01 | `TT` | T.T. (ghost times; text `0xBDA`) |
| `0x0E1` | ov03 | `BreakableWall` | breakable wall (`SE_wall_debris`) |
| `0x0E2` | ov03 | `BlueyBoss` | Bluey (`boss_wally`, `SE_Wally_Hit`) |
| `0x0E3` | ov03 | `TrickyBoss` | Tricky (`SE_Tricky_Hit`) |
| `0x0E4` / `0x156`+`0x157` / `0x15A` | ov03 | `BubblerBoss` / `BubblerMine` / `BubblerBubbleTrap` | Bubbler (`SE_Blubber_Hit`) / its mines (0x157: a kind the player taps to set off) / trap balloon |
| `0x0E5` / `0x158` | ov03 | `SmokeyBoss` / `SmokeyFireball` | Smokey (`SE_Smokey_Hit`) / its projectile |
| `0x0E6` | ARM9 | `ElectricHazard` | electric hazard (`SE_elec_arc`) |
| `0x0E7` / `0x10B` | ov01 | `TrophyRaceEntrance` / `TrophyDisplay` | trophy-race entrance (YES/NO, text `0xE8F`) / the trophy model |
| `0x0EF` | ARM9 | `ExitButton` | corner button that slides in, waits for a touch and slides out |
| `0x0F2` | ARM9 | `IconEditor` | icon/billboard paint editor |
| `0x0FA` / `0x0FB` / `0x0FC` | ov00 | `RemoteCar` / `RemoteHovercraft` / `RemotePlane` | another player's car / hovercraft / plane in network races (`Racer_GetObjectType`) |
| `0x10C` | ov01 | `FutureFunLandWarp` | warp to scene `0x7D` |
| `0x10D` | ov01 | `RaceDoorMenu` | race-door menu (Race, Balloon Touch Challenge, Boss 1st/2nd time, Boss Touch Challenge) |
| `0x10E` / `0x10F` / `0x110` | ov01 | `TajRaceChallenge` / `TajTargetChallenge` / `TajPickupChallenge` | Taj challenges: lap race / reach 8 targets in 1800 frames / first to 10 pickups (base `TajChallenge`) |
| `0x111` | ov01 | `ChallengeArrow` | arrow pointing at the next challenge target |
| `0x12D` | ARM9 | `LobbyVehicle` | vehicle shown in the multiplayer lobby |
| `0x12F` | ov02 | `SelectCharacterModel` | character model on the character-select screen |
| `0x14E` | ov00 | `AutopilotPickup` | autopilot pickup: a timing bar where a tap in the zone gives a boost |
| `0x152` / `0x154` / `0x155` | ov03 | `TouchPathControl` / `NullTouchControl` / `TouchSteerControl` | touch-screen racer controllers: draw a path on the minimap / dummy / drag-to-steer pad |
| `0x15D` | ov00 | `WishSceneryCluster` | Wish Race scenery placed by the track builder |
