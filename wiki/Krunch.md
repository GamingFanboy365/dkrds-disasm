# Krunch

Krunch the crocodile is the bruiser of the starting line-up: heavy, fast once he gets going, and hard to steer. He starts out as one of Wizpig's sneaky followers in the story but races for you from the start.

| | |
|---|---|
| Type | Character (playable racer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Available | From the start |
| Weight class | Heavy (shares most numbers with Drumstick) |
| Select screen ratings | Speed 4, Handling 2, Acceleration 2 |
| Select-screen line | "Hi, I'm Krunch" |
| Appears in | Opening story, the endings |
| Asset IDs | race model `0x0531`, hovercraft model `0x0D45`, select/cutscene model `0x05D4` |

## In the game

Krunch is the fastest of the eight starting racers in every vehicle. No one has a faster hovercraft (he ties with [Drumstick](Drumstick.md)), no one has a faster plane (he ties with Drumstick, [Taj](Taj.md) and [Wizpig](Wizpig.md)), and only those three have faster cars. The price is that he is slow to accelerate and has the weakest steering, grip and hovercraft turning in the game (tied with Drumstick).

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★★★☆ (4/5) | car 6.125 (4th), hovercraft 5.125 (joint 1st), plane 5.875 (joint 1st) |
| Acceleration | ★★☆☆☆ (2/5) | car 0.144 (joint 9th), hovercraft 0.18 (joint 8th) |
| Handling | ★★☆☆☆ (2/5) | car steering 0.45 (joint 11th) and grip 9 (joint 11th), hovercraft turning 3.50 (joint 11th) |
| Weight | not shown | 8 (heavy class) |

Bigger numbers are better (the game's own units). The select screen is mostly fair to him, with one catch: his acceleration (2 bars) is exactly the same as Taj's and Wizpig's (1 bar) in the car, and even a little better than theirs in the hovercraft.

At weight 8 he is one of the heavy racers, so bumping into him hurts the little ones more than it hurts him. Only Taj and Wizpig are heavier.

**Tip:** pick Krunch for wide, open tracks with long straights. Avoid crashes and tight hairpins, because getting back up to speed takes him a long time.

### Krunch and Drumstick

Drumstick is almost an exact copy of Krunch. They share weight, acceleration, steering, grip, hovercraft and plane top speeds. The only difference is that Drumstick's car is faster (6.31 against 6.13), and that is it, even though the select screen gives Drumstick 5 bars of acceleration to Krunch's 2.

### In the story

In the opening, Krunch sees the Kongs heading off and decides to follow them ("KRUNCH: WHERE THOSSSE KONGSSS GOING? I WILL FOLLOW!!!"). See [Story](Story.md).

## Differences from the N64 version

His role is the same. He is one of the original eight racers kept in the line-up.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 8.** Name text `0x0BE3` ("Krunch").
- **Driving stats**: character 8's block at `0x020979C8` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x8000; car grip `+0x04`/`+0x08` 0x9000/0x900, car steering `+0x0C` 0x733, car acceleration `+0x0E` 0x250, car top speed `+0x10` 0x6200, `+0x12` 0x1000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5E00, plane handling `+0x18`/`+0x1C` 0x100/0x1200, plane acceleration `+0x20` 0x5A00; hovercraft top speed `+0x24` 0x5200, handling `+0x28` 0x5A0, turn rate `+0x2C` 0x37F0, acceleration `+0x30` 0x2E1. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 10 of the ov02 table `0x02100D8C` (entry `0x02100EA4`), bytes `+0x16` speed = 4, `+0x17` handling = 2, `+0x18` acceleration = 2, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- Compared with Drumstick's block, Krunch differs only in car top speed `+0x10` (`0x6200` against `0x6500`) and the car speed threshold `+0x12` (`0x1000` against `0x1400`).
- **Models**: race model `0x0531` (car and plane), hovercraft model `0x0D45`, select model `0x05D4` (scale 1.1), which is also the cutscene Krunch: story shot `0x0CB0` and `0x0D07`; final cutscene `0x0F5A`; Wizpig 2 defeated `0x12D4`.
- **Animations**: car/plane `0x054C`, `0x0549`, `0x054A`, `0x054D`, `0x057B`, `0x054E` (+ `0x054B` car only); hovercraft `0x0EDB`, `0x0ED8`, `0x0ED9`, `0x0EDC`, `0x0EDE`, `0x0EDD`. Select clips: idle `0x05D8`, select `0x05D7`, multiplayer pick `0x05DA`.
- **Voice** (table `0x020981E8`): select `SE_HiImKrunch` (158); hit `SE_KrunchHit01`-`03` (160-162); laugh `SE_KrunchLaugh01`-`03` (163-165).
- **Sprites**: icon pair `0x07F1`/`0x07F9`; HUD face icons (table `0x0209B90C`): overtake `0x0C06`, you hit him `0x0C04`, he hits you `0x0C05`, neck and neck `0x0C07`, palette `0x10EB`.
- **Text**: name `0x0BE3`; story `0x147E`.

## Unused and cut content

- **Four cut select animations**: `0x05D6` (5 frames), `0x05D9` (15), `0x05DB` (7), `0x05DC` (9); nothing loads them.
- **Unused scream**: `SE_KrunchScream` (159), only in the sound-test level.
- He is also in the never-played "Wizpig defeated" shot `0x0E17`.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Drumstick](Drumstick.md), [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md)
- [Story](Story.md)
