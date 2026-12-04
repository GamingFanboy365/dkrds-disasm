# Bumper

Bumper the badger is one of the eight racers you can pick from the start, a solid middleweight who is a little faster than the Kongs and a little slower to get going. He shares almost every number with [Timber](Timber.md), which makes him one of the select screen's odder cases.

| | |
|---|---|
| Type | Character (playable racer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Available | From the start |
| Weight class | Middle (shares most numbers with Timber) |
| Select screen ratings | Speed 3, Handling 3, Acceleration 2 |
| Select-screen line | "Hi, my name's Bumper" |
| Appears in | Opening story, intro and credits, the endings |
| Asset IDs | race model `0x0514`, hovercraft model `0x0D3F`, select/cutscene model `0x04CA` |

## In the game

Bumper is a middle-of-the-pack all-rounder with a bit more top speed than the Kongs. His hovercraft and plane numbers are exactly the same as Timber's, and so are his car's speed, acceleration and steering. The only difference is car grip: Timber's car holds the road better (15 against Bumper's 12).

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★★☆☆ (3/5) | car 5.875 (joint 6th), hovercraft 5.062 (joint 6th), plane 5.812 (joint 6th) |
| Acceleration | ★★☆☆☆ (2/5) | car 0.207 (joint 7th), hovercraft 0.20 (joint 6th) |
| Handling | ★★★☆☆ (3/5) | car steering 0.60 (joint 9th) and grip 12 (joint 5th), hovercraft turning 3.56 (joint 9th) |
| Weight | not shown | 6 (middle class) |

Bigger numbers are better (the game's own units). Compared with the select screen:

- Bumper shows **2 acceleration** while Timber shows **3**, but their acceleration is exactly the same in every vehicle.
- Both show **3 handling**, yet Timber's car actually grips better. In other words, the two badges are swapped round: the one real difference is in handling, not acceleration.

At weight 6 he is in the middle class with Timber and [T.T.](TT.md), so he can shove the Kongs and the small racers about.

### In the story

He gets the line "BUMPER: WIZPIG HAD BETTER WATCH OUT, THE KONGS ARE COMING!" in the opening, and appears in the intro, credits and endings. See [Story](Story.md).

## Differences from the N64 version

His role is the same. He is one of the original eight racers kept in the line-up.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 5.** Name text `0x0BE0` ("Bumper").
- **Driving stats**: character 5's block at `0x02097BD0` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x6000; car grip `+0x04`/`+0x08` 0xC000/0xC00, car steering `+0x0C` 0x99A, car acceleration `+0x0E` 0x350, car top speed `+0x10` 0x5E00, `+0x12` 0x2000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5D00, plane handling `+0x18`/`+0x1C` 0x200/0x1300, plane acceleration `+0x20` 0x5B80; hovercraft top speed `+0x24` 0x5100, handling `+0x28` 0x6A0, turn rate `+0x2C` 0x38F0, acceleration `+0x30` 0x333. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 9 of the ov02 table `0x02100D8C` (entry `0x02100E88`), bytes `+0x16` speed = 3, `+0x17` handling = 3, `+0x18` acceleration = 2, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- Compared with Timber's block, only the first car grip word `+0x04` differs (`0xC000` here, `0xF000` for Timber).
- **Models**: race model `0x0514` (car and plane), hovercraft model `0x0D3F`, select model `0x04CA` (scale 1.1), which is also the cutscene Bumper: story shots `0x0C6D`, `0x0D07`, `0x0D08`; intro/credits `0x0D1A`/`0x1196`; final cutscene `0x0F5A`/`0x0F7F`; Wizpig 2 defeated `0x12D4`.
- **Animations**: car/plane `0x0564`, `0x0561`, `0x0562`, `0x0565`, `0x057C`, `0x0566` (+ `0x0563` car only); hovercraft `0x0ED4`, `0x0ED1`, `0x0ED2`, `0x0ED5`, `0x0ED7`, `0x0ED6`. Select clips: idle `0x04A4`, select `0x04A3`, multiplayer pick `0x04A6`.
- **Voice** (table `0x020981E8`): select `SE_HiMyNamesBumper` (126); hit `SE_BumperHit01`-`03` (128-130); laugh `SE_BumperLaugh01`-`03` (131-133).
- **Sprites**: icon pair `0x07F4`/`0x07FB`; HUD face icons (table `0x0209B90C`): overtake `0x0C1A`, you hit him `0x0C18`, he hits you `0x0C19`, neck and neck `0x0C1B`, palette `0x10EE`.
- **Text**: name `0x0BE0`; story `0x147F`.

## Unused and cut content

- **Four cut select animations**: `0x04A2` (27 frames), `0x04A5` (121), `0x04A7` (61), `0x04A8` (61); nothing loads them.
- **Unused scream**: `SE_BumperScream` (127), only in the sound-test level.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Timber](Timber.md), [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md)
- [Story](Story.md)
