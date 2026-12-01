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

The second list in each `.lev` manifest is **not** this type space (120
types listed by levels have no factory class, and 64 classes appear in no
level), so it cannot be used to declare object classes unused.

## Base object layout (partial)

From `Object_Ctor` (`0x0200E6BC` USA), `Object_Dtor` (`0x0200E770`) and their helpers:

| offset | meaning |
|---|---|
| `+0x00` | primary vtable |
| `+0x0C` | handle (`Object_NewHandle`: counter \| (kind + 1) << 28) |
| `+0x10` | factory type; the manager keeps a direct pointer for types below 8 |
| `+0x18` | current state: an 8-byte C++ member-function pointer (function, adjustment) |
| `+0x20` / `+0x2C` / `+0x38` | position / scale / rotation (read by `Object_GetMatrix`) |
| `+0x44` | flags: bit 0 = deletion requested (`Object_Destroy`), bit 1 = state just changed |
| `+0x46` | update priority: `ObjectManager_Add` keeps the list sorted by it |
| `+0x48` | secondary base: bounding box (vtable, then min corner at `+0x54` and size at `+0x60`), registered with the world |

Objects are state machines. `Object_SetState(obj, &Class::State)` stores
the handler and sets bit 1; each handler starts with
`Object_StateJustEntered(obj)`, which tests and clears that bit, so the
handler can run its one-time setup on the first frame.
