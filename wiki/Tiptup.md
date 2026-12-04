# Tiptup

Tiptup the turtle is the smallest racer on Timber's Island and one of the eight you can pick from the start. He is built for corners, not straights: the select screen gives him the lowest speed rating and the highest acceleration and handling, and the real numbers agree. He is a great pick for beginners and for twisty tracks.

| | |
|---|---|
| Type | Character (playable racer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Available | From the start |
| Weight class | Lightest (shares nearly every number with Pipsy) |
| Select screen ratings | Speed 1, Handling 5, Acceleration 5 |
| Select-screen line | "Hello, I'm Tiptup" |
| Appears in | Opening story, intro and credits, the endings |
| Asset IDs | race model `0x0535`, hovercraft model `0x0D43`, select/cutscene model `0x04CC` |

## In the game

Tiptup gets going faster than anyone and turns better than anyone, but runs out of puff on the straights. He and [Pipsy](Pipsy.md) are almost exact twins: the only difference anywhere in their numbers is hovercraft top speed, where Pipsy is a touch quicker. That makes Tiptup the slowest racer of all in the [Hovercraft](Hovercraft.md).

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★☆☆☆☆ (1/5) | car 5.625 (joint 11th), hovercraft 4.688 (12th), plane 5.438 (joint 11th) |
| Acceleration | ★★★★★ (5/5) | car 0.438 (joint 1st), hovercraft 0.50 (joint 1st) |
| Handling | ★★★★★ (5/5) | car steering 0.90 (joint 1st) and grip 18 (joint 1st), hovercraft turning 4.87 (joint 1st) |
| Weight | not shown | 2 (lightest class) |

Bigger numbers are better (the game's own units). The select screen is honest here: one bar of speed, five of acceleration and handling. A few extras it does not show:

- His car has the best grip in the game (18, joint with Pipsy) on top of the best steering.
- His planes also have the sharpest handling numbers, shared with Pipsy and [T.T.](TT.md).
- He is the lightest racer (weight 2, again tied with Pipsy), so he gets knocked around the most when racers bump into each other.

**Tip:** on tracks full of tight turns and boost pads he can beat the heavyweights, because he loses so little speed in the corners and gets back to full speed almost at once after a hit.

### In the story

Tiptup is among the islanders who cheer when the Kongs are on their way ("TIPTUP: YOU BET!"), and he is in the intro, the credits and the endings. See [Story](Story.md).

## Differences from the N64 version

His role is the same. He is one of the original eight racers kept unchanged in the line-up.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 1.** Name text `0x0BDC` ("Tiptup").
- **Driving stats**: character 1's block at `0x02097B34` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x2000; car grip `+0x04`/`+0x08` 0x12000/0x1200, car steering `+0x0C` 0xE66, car acceleration `+0x0E` 0x700, car top speed `+0x10` 0x5A00, `+0x12` 0x5000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5700, plane handling `+0x18`/`+0x1C` 0x400/0x2800, plane acceleration `+0x20` 0x5E00; hovercraft top speed `+0x24` 0x4B00, handling `+0x28` 0x8A0, turn rate `+0x2C` 0x4DF0, acceleration `+0x30` 0x800. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 1 of the ov02 table `0x02100D8C` (entry `0x02100DA8`), bytes `+0x16` speed = 1, `+0x17` handling = 5, `+0x18` acceleration = 5, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- Compared with Pipsy's block, only hovercraft top speed `+0x24` differs (`0x4B00` here, `0x4EC0` for Pipsy).
- **Models**: race model `0x0535` (car and plane), hovercraft model `0x0D43`, select model `0x04CC` (scale 1.0), which is also the cutscene Tiptup: story shots `0x0C6D`, `0x0D07`, `0x0D08`; intro/credits `0x0D1A`/`0x1196`; final cutscene `0x0F5A`/`0x0F7F`; Wizpig 2 defeated `0x12D4`.
- **Animations**: car/plane `0x0558`, `0x0555`, `0x0556`, `0x0559`, `0x057F`, `0x055A` (+ `0x0557` car only); hovercraft `0x0EEC`, `0x0EE6`, `0x0EEA`, `0x0EE7`, `0x0EE9`, `0x0EE8`. Select clips: idle `0x04B2`, select `0x04B1`, multiplayer pick `0x04B4`.
- **Voice** (table `0x020981E8`): select `SE_HelloImTipTop` (190); hit `SE_TipTopHit01`-`03` (192-194); laugh `SE_TipTopLaugh01`-`03` (195-197). The sound names spell him "TipTop".
- **Sprites**: icon pair `0x07F3`/`0x07FC`; HUD face icons (table `0x0209B90C`): overtake `0x0BF2`, you hit him `0x0BF0`, he hits you `0x0BF1`, neck and neck `0x0BF3`, palette `0x10E7`.
- **Text**: name `0x0BDC`; story `0x1480` ("TIPTUP: YOU BET!").

## Unused and cut content

- **Four cut select animations**: `0x04B0` (25 frames), `0x04B3` (121), `0x04B5` (41), `0x04B6` (61); nothing loads them.
- **Unused scream**: `SE_TipTopScream` (191), only in the sound-test level.
- He is also in the never-played "Wizpig defeated" shot `0x0E17`.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Pipsy](Pipsy.md), [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md)
- [Story](Story.md)
