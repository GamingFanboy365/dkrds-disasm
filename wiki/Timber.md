# Timber

Timber the tiger is the reason the whole adventure happens. His parents left him in charge of their island, Wizpig took it over, and Timber sent [Squawks](Squawks.md) with a letter asking Diddy for help. He is playable from the start and is a middleweight with a hidden edge in the car.

| | |
|---|---|
| Type | Character (playable racer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Available | From the start |
| Weight class | Middle (shares most numbers with Bumper) |
| Select screen ratings | Speed 3, Handling 3, Acceleration 3 |
| Select-screen line | "Hi, I'm Timber" |
| Appears in | Opening story, the endings |
| Asset IDs | race model `0x0534`, hovercraft model `0x0D46`, select/cutscene model `0x05EB` |

## In the game

Timber shows three bars in every category, the picture of an all-rounder. Underneath he is a near twin of [Bumper](Bumper.md): same top speeds, same acceleration, same steering, same weight. The difference is that Timber's car grips the road better (15 against Bumper's 12). That makes Timber the better of the two in the [Car](Car.md), and they are equal in the [Hovercraft](Hovercraft.md) and [Plane](Plane.md).

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★★☆☆ (3/5) | car 5.875 (joint 6th), hovercraft 5.062 (joint 6th), plane 5.812 (joint 6th) |
| Acceleration | ★★★☆☆ (3/5) | car 0.207 (joint 7th), hovercraft 0.20 (joint 6th) |
| Handling | ★★★☆☆ (3/5) | car steering 0.60 (joint 9th) and grip 15 (joint 3rd), hovercraft turning 3.56 (joint 9th) |
| Weight | not shown | 6 (middle class) |

Bigger numbers are better (the game's own units). Compared with the select screen:

- His **acceleration** is rated 3 like Diddy's, but it is really lower than Diddy's and identical to Bumper's, who is rated 2.
- His **handling** is rated 3 like Diddy's, but his car steering (0.60) is below Diddy's (0.75); the extra grip partly makes up for it.
- His **top speed** really is a step above the Kongs' in every vehicle.

At weight 6 he is in the middle class, so he holds his own in bumps against the Kongs and the light racers.

### In the story

The opening shows Timber's letter ("Wizpig has taken control of our beautiful island! Please help us. Timber."), Squawks bringing Diddy's answer, and Timber leading everyone away with Wizpig right behind. See [Story](Story.md) and [Timber's Island](Timbers_Island.md).

## Differences from the N64 version

Timber's role and story are the same as in the original; the opening is shorter and told with in-engine cutscenes and text.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 6.** Name text `0x0BE1` ("Timber").
- **Driving stats**: character 6's block at `0x02097960` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x6000; car grip `+0x04`/`+0x08` 0xF000/0xF00, car steering `+0x0C` 0x99A, car acceleration `+0x0E` 0x350, car top speed `+0x10` 0x5E00, `+0x12` 0x2000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5D00, plane handling `+0x18`/`+0x1C` 0x200/0x1300, plane acceleration `+0x20` 0x5B80; hovercraft top speed `+0x24` 0x5100, handling `+0x28` 0x6A0, turn rate `+0x2C` 0x38F0, acceleration `+0x30` 0x333. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 6 of the ov02 table `0x02100D8C` (entry `0x02100E34`), bytes `+0x16` speed = 3, `+0x17` handling = 3, `+0x18` acceleration = 3, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- Compared with Bumper's block `0x02097BD0`, only the first car grip word differs (`0xF000` against `0xC000`).
- **Models**: race model `0x0534` (car and plane), hovercraft model `0x0D46`, select model `0x05EB` (scale 1.3), which is also the cutscene Timber: story shots `0x0C6D`, `0x0CC3`, `0x0D07`, `0x0D08`, final cutscene `0x0F5A`/`0x0F7F`, Wizpig 2 defeated `0x12D4`.
- **Animations**: car/plane `0x0552`, `0x054F`, `0x0550`, `0x0553`, `0x057E`, `0x0554` (+ `0x0551` car only); hovercraft `0x0ECD`, `0x0ECA`, `0x0ECB`, `0x0ECE`, `0x0ED0`, `0x0ECF`. Select clips: idle `0x05E6`, select `0x05E5`, multiplayer pick `0x05E8`.
- **Voice** (table `0x020981E8`): select `SE_HiImTimber` (174); hit `SE_TimberHit01`-`03` (176-178); laugh `SE_TimberLaugh01`-`03` (179-181).
- **Sprites**: icon pair `0x07F2`/`0x07FA`; HUD face icons: overtake `0x0BFC`, you hit him `0x0BFA`, he hits you `0x0BFB`, neck and neck `0x0BFD`, palette `0x10E9`.
- **Text**: name `0x0BE1`; story `0x0FB7` ("TIMBER: QUICK, FOLLOW ME, WIZPIG IS RIGHT BEHIND US!!!"), `0x0FBA` (his letter), `0x0FBD` ("TIMBER: LOOK, IT IS SQUAWKS!...").

## Unused and cut content

- **Four cut select animations**: `0x05E4` (5 frames), `0x05E7` (9), `0x05E9` (7), `0x05EA` (9); nothing loads them.
- **Unused scream**: `SE_TimberScream` (175), only in the sound-test level.
- He also appears in the never-played "Wizpig defeated" shot `0x0E17`.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Bumper](Bumper.md), [Squawks](Squawks.md), [Timber's Island](Timbers_Island.md)
- [Story](Story.md)
