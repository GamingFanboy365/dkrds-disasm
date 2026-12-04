# Tiny Kong

Tiny Kong, Dixie's little sister, is the other Kong who joins the race in the DS version. She comes to Timber's Island with Diddy and Dixie and is playable from the start. She drives almost exactly like Diddy and Dixie, with one small hidden bonus: her car grips the road better.

| | |
|---|---|
| Type | Character (playable racer) |
| First appearance | Donkey Kong 64 (1999); new to Diddy Kong Racing in the DS version |
| Available | From the start |
| Weight class | Light (same as Diddy and Dixie) |
| Select screen ratings | Speed 2, Handling 3, Acceleration 3 |
| Select-screen line | "Hi, I'm Tiny" |
| Appears in | Opening story |
| Asset IDs | race model `0x09A5`, hovercraft model `0x0D44`, select/cutscene model `0x05F4` |

## In the game

Tiny is a balanced racer. Her speed, acceleration, steering, hovercraft and plane numbers and her weight are all the same as [Diddy Kong](Diddy_Kong.md)'s and [Dixie Kong](Dixie_Kong.md)'s. The one difference is car grip, which is a quarter higher (15 instead of 12), level with [Timber](Timber.md) and second only to [Tiptup](Tiptup.md) and [Pipsy](Pipsy.md). In practice that makes Tiny the best of the three Kongs if you spend most of your time in the [Car](Car.md).

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★☆☆☆ (2/5) | car 5.75 (joint 8th), hovercraft 5.00 (joint 8th), plane 5.75 (joint 8th) |
| Acceleration | ★★★☆☆ (3/5) | car 0.27 (joint 4th), hovercraft 0.30 (joint 3rd) |
| Handling | ★★★☆☆ (3/5) | car steering 0.75 (joint 3rd) and grip 15 (joint 3rd), hovercraft turning 3.73 (joint 6th) |
| Weight | not shown | 4 (light class) |

Bigger numbers are better (the game's own units). The select screen shows Tiny with exactly the same ratings as Diddy and Dixie, so her extra grip is a secret.

### In the story

Tiny travels to the island with Diddy and Dixie at the start of the adventure. See [Story](Story.md).

### Voice and faces

She greets you with "Hi, I'm Tiny" on the select screen and has three hit lines, three laughs and the usual four HUD face icons.

## Differences from the N64 version

Tiny was not in the N64 game. She and [Dixie Kong](Dixie_Kong.md) replace [Banjo and Conker](Banjo_and_Conker.md).

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 4.** Name text `0x0BDF` ("Tiny Kong").
- **Driving stats**: character 4's block at `0x02097B9C` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x4000; car grip `+0x04`/`+0x08` 0xF000/0xF00, car steering `+0x0C` 0xC00, car acceleration `+0x0E` 0x450, car top speed `+0x10` 0x5C00, `+0x12` 0x4000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5C00, plane handling `+0x18`/`+0x1C` 0x300/0x15B0, plane acceleration `+0x20` 0x5C00; hovercraft top speed `+0x24` 0x5000, handling `+0x28` 0x7A0, turn rate `+0x2C` 0x3BA0, acceleration `+0x30` 0x4CD. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 5 of the ov02 table `0x02100D8C` (entry `0x02100E18`), bytes `+0x16` speed = 2, `+0x17` handling = 3, `+0x18` acceleration = 3, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- Compared with Diddy's block `0x02097B00`, only the first car grip word differs (`0xF000` instead of `0xC000`; the second word `+0x08` is 1/16 of it in both).
- **Models**: race model `0x09A5` (car and plane), hovercraft model `0x0D44`, select model `0x05F4` (scale 1.3), which is also the Tiny of story shots `0x0CB0` and `0x0D07`.
- **Animations**: car/plane `0x09A1`, `0x099E`, `0x099F`, `0x09A3`, `0x09DC`, `0x09A4` (+ `0x09A0` car only); hovercraft `0x0F7C`, `0x0EA8`, `0x0EA9`, `0x0F7D`, `0x0EAE`, `0x0F7E`. Select clips: idle `0x05F9`, select `0x05F8`, multiplayer pick `0x06E4`.
- **Voice** (table `0x020981E8`): select `SE_HiImTiny` (182); hit `SE_TinyHit01`-`03` (184-186); laugh `SE_TinyLaugh01`-`03` (187-189).
- **Sprites**: icon pair `0x07F0`/`0x07F7`; HUD face icons: overtake `0x0BF7`, you hit her `0x0BF5`, she hits you `0x0BF6`, neck and neck `0x0BF8`, palette `0x10E8`.
- Like Dixie, she gets the extra node callbacks (nodes `0x0D`-`0x11`) in `Racer_SetupNodeCallbacks`.

## Unused and cut content

- **Four cut select animations**: `0x0657` (9 frames), `0x06E2` (9), `0x06E3` (7) and `0x090D` (5); nothing loads them.
- **Unused scream**: `SE_TinyScream` (183), only in the sound-test level.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Diddy Kong](Diddy_Kong.md), [Dixie Kong](Dixie_Kong.md), [Banjo and Conker](Banjo_and_Conker.md)
- [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md)
