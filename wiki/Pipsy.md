# Pipsy

Pipsy the mouse is one of the eight racers you can pick from the start. Like her near-twin [Tiptup](Tiptup.md), she is tiny, nimble and quick off the line, but slow on long straights. She is an excellent choice for beginners and for tracks with lots of corners.

| | |
|---|---|
| Type | Character (playable racer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Available | From the start |
| Weight class | Lightest (shares nearly every number with Tiptup) |
| Select screen ratings | Speed 1, Handling 5, Acceleration 5 |
| Select-screen line | "Hi, I'm Pipsy" |
| Appears in | Opening story, the endings |
| Asset IDs | race model `0x0533`, hovercraft model `0x0D47`, select/cutscene model `0x05D5` |

## In the game

Pipsy has the joint best acceleration, steering and grip in the game and the joint lowest top speed in the car and the plane. Her numbers are identical to Tiptup's in every vehicle except one: her hovercraft is a little faster than his, so between the two of them, Pipsy is the better pick on water.

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★☆☆☆☆ (1/5) | car 5.625 (joint 11th), hovercraft 4.922 (11th), plane 5.438 (joint 11th) |
| Acceleration | ★★★★★ (5/5) | car 0.438 (joint 1st), hovercraft 0.50 (joint 1st) |
| Handling | ★★★★★ (5/5) | car steering 0.90 (joint 1st) and grip 18 (joint 1st), hovercraft turning 4.87 (joint 1st) |
| Weight | not shown | 2 (lightest class) |

Bigger numbers are better (the game's own units). The select screen describes her well. What it does not show is her weight: at 2 she and Tiptup are the lightest racers, so heavier characters can push them aside in a scrum.

**Tip:** her quick recovery after spins and hits makes her forgiving on busy tracks full of weapons.

### In the story

Pipsy is the one who spots that help is coming ("PIPSY: THEY ARE ON THEIR WAY!") in the opening story, and she appears in the endings. See [Story](Story.md).

### On the select screen

Pipsy's model is so small that the character grid draws her a bit bigger than the others (about 1.4 times), and the game sets up her select-screen animation in a slightly different way from everyone else's.

## Differences from the N64 version

Her role is the same. She is one of the original eight racers kept in the line-up.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 2.** Name text `0x0BDD` ("Pipsy").
- **Driving stats**: character 2's block at `0x02097B68` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x2000; car grip `+0x04`/`+0x08` 0x12000/0x1200, car steering `+0x0C` 0xE66, car acceleration `+0x0E` 0x700, car top speed `+0x10` 0x5A00, `+0x12` 0x5000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5700, plane handling `+0x18`/`+0x1C` 0x400/0x2800, plane acceleration `+0x20` 0x5E00; hovercraft top speed `+0x24` 0x4EC0, handling `+0x28` 0x8A0, turn rate `+0x2C` 0x4DF0, acceleration `+0x30` 0x800. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 0 of the ov02 table `0x02100D8C` (entry `0x02100D8C`), bytes `+0x16` speed = 1, `+0x17` handling = 5, `+0x18` acceleration = 5, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- Compared with Tiptup's block, only hovercraft top speed `+0x24` differs (`0x4EC0` here, `0x4B00` for Tiptup).
- **Models**: race model `0x0533` (car and plane), hovercraft model `0x0D47`, select model `0x05D5` (`Character_GetInfo` scale 1.0; the grid model is scaled by `0x1600` = 1.375 in `CharacterGrid_SpawnModels`; animation mode `+0x1C` = 0, every other character has 1). `0x05D5` is also the cutscene Pipsy: story shots `0x0C6D`, `0x0D07`, `0x0D08`; final cutscene `0x0F5A`; Wizpig 2 defeated `0x12D4`.
- **Animations**: car/plane `0x0546`, `0x0543`, `0x0544`, `0x0547`, `0x057A`, `0x0548` (+ `0x0545` car only); hovercraft `0x0EBE`, `0x0EBB`, `0x0EBC`, `0x0EBF`, `0x0EC1`, `0x0EC0`. Select clips: idle `0x05DF`, select `0x05DE`, multiplayer pick `0x05E1`.
- **Voice** (table `0x020981E8`): select `SE_HiImPipsi` (166); hit `SE_PipsiHit01`-`03` (168-170); laugh `SE_PipsiLaugh01`-`03` (171-173). The sound names spell her "Pipsi".
- **Sprites**: icon pair `0x07F5`/`0x07F8`; HUD face icons (table `0x0209B90C`): overtake `0x0C01`, you hit her `0x0BFF`, she hits you `0x0C00`, neck and neck `0x0C02`, palette `0x10EA`.
- **Text**: name `0x0BDD`; story `0x0FC0` ("PIPSY: THEY ARE ON THEIR WAY!").

## Unused and cut content

- **Four cut select animations**: `0x05DD` (5 frames), `0x05E0` (13), `0x05E2` (5), `0x05E3` (9); nothing loads them.
- **Unused scream**: `SE_PipsiScream` (167), only in the sound-test level.
- She is also in the never-played "Wizpig defeated" shot `0x0E17`.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Tiptup](Tiptup.md), [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md)
- [Story](Story.md)
