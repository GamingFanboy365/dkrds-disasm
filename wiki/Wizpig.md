# Wizpig

Wizpig is the villain of Diddy Kong Racing: a scheming pig wizard who has taken over [Timber's Island](Timbers_Island.md). He hypnotises the island's four guardians, chases Timber's friends around, and waits at the end of the adventure as the final boss, twice. Beat him in [Adventure 2](Adventure_2.md) and he even joins your roster.

| | |
|---|---|
| Type | Character (main villain, final boss, unlockable racer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Unlock | Beat his second race (in Future Fun Land) in Adventure 2 |
| Weight class | Heaviest (shares every racing number with Taj) |
| Select screen ratings | Speed 5, Handling 1, Acceleration 1 |
| Select-screen line | "I am Wizpig!" |
| Appears in | The opening and endings, two boss races, the island's giant head, Haunted Woods |
| Asset IDs | race model `0x0F25`, hovercraft model `0x0F27`, select model `0x0F21`, boss (on foot) `0x0339`, rocket race `0x10C2` + rocket `0x0F9A` |

## In the game

### The villain

In the opening story Wizpig is right behind Timber and the gang, promising "WHEN I CATCH YOU, I WILL SMASH YOU INTO FISH FOOD!" Around the island his face is everywhere:

- **The giant Wizpig head** in the middle of the island fills in as you win pieces of his amulet from the four guardians. With all four, its mouth opens: "Enter the mouth and defeat Wizpig!!!" Each piece you collect is announced ("WIZPIG AMULET SECTION GAINED, THREE PARTS REMAIN!" ... "EXCELLENT!!! THE WIZPIG AMULET IS NOW COMPLETE!"). See [Amulets](Amulets.md).
- **A ghostly Wizpig head** floats along the track in [Haunted Woods](Haunted_Woods.md).
- He is also the face on the game's cartridge icon in the DS menu.

### Boss race 1: inside the head

You race Wizpig in your [car](Car.md) over three laps inside his stone head. Wizpig runs the course **on foot** in his robes, leaping over parts of it, and laughs at you whenever he gets past. There are no weapon balloons on this course, so it is a pure race. Win, and he escapes, vowing revenge.

### Boss race 2: Future Fun Land

The rematch is a three-lap [plane](Plane.md) race in [Future Fun Land](Future_Fun_Land.md), with Wizpig strapped to a rocket. The course throws a laser-firing spaceship, rolling asteroids and electric hazards at you, but this time there are red and blue [weapon balloons](Weapon_balloons.md), and a missile will knock Wizpig off his stride for a moment. Win to see the true ending: "WELL DONE! YOU HAVE DEFEATED WIZPIG. THE ISLAND IS SAFE ONCE MORE!"

Both races are covered in more detail on [Boss races](Boss_races.md).

### How to unlock him

- Beat his second race in the first run of [Adventure Mode](Adventure_Mode.md): that unlocks [Taj](Taj.md) and opens [Adventure 2](Adventure_2.md).
- Beat the same race again in Adventure 2: "Well done! You have unlocked Wizpig! He is now a playable character in both single player and multiplayer."

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★★★★ (5/5) | car 7.00 (joint 1st), hovercraft 5.082 (joint 3rd), plane 5.875 (joint 1st) |
| Acceleration | ★☆☆☆☆ (1/5) | car 0.144 (joint 9th), hovercraft 0.15 (joint 11th) |
| Handling | ★☆☆☆☆ (1/5) | car steering 0.65 (joint 7th) and grip 12 (joint 5th), hovercraft turning 4.87 (joint 1st) |
| Weight | not shown | 10 (heaviest class) |

Bigger numbers are better (the game's own units). As a racer, Wizpig is Taj's exact double: same speed, acceleration, handling and weight in every vehicle.

- **Speed 5 bars** is deserved: his car's top speed of 7.0 is the best in the game (with Taj), and his plane is joint fastest.
- **Acceleration 1 bar** is fair, though in the car he is no slower than [Krunch](Krunch.md) or [Drumstick](Drumstick.md).
- **Handling 1 bar** sells him short: his car steers better than Krunch, Drumstick, [Bumper](Bumper.md) and [Timber](Timber.md), and his hovercraft turns as tightly as anyone's.
- At weight 10 he is the heaviest racer (with Taj), so he barges smaller racers out of the way.

He is so big that the select screen shrinks his model to about a third of its size to fit him in.

### Voice and faces

As a racer he says "I am Wizpig!" when picked and has three hit lines and three laughs; the boss versions of Wizpig use the same laughs and grunts. He has four HUD face icons too, but since he is never a computer opponent in normal races, only the "neck and neck" face can ever appear (when you are playing as him).

## Differences from the N64 version

- Wizpig was not playable on N64. He is a new unlockable racer on DS.
- His two races keep their N64 layout: on foot in his head, then on a rocket in Future Fun Land.
- The N64 names "Wizpig's First Strike" and "Wizpig Strikes Back" are not used anywhere in the DS text.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 12.** Name text `0x0F52` ("Wizpig"); `0x1268` is a second copy.
- **Driving stats**: character 12's block at `0x02097A98` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0xA000; car grip `+0x04`/`+0x08` 0xC000/0xC000, car steering `+0x0C` 0xA66, car acceleration `+0x0E` 0x250, car top speed `+0x10` 0x7000, `+0x12` 0x4000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5E00, plane handling `+0x18`/`+0x1C` 0x100/0x2800, plane acceleration `+0x20` 0x5A00; hovercraft top speed `+0x24` 0x5150, handling `+0x28` 0x8A0, turn rate `+0x2C` 0x4DF0, acceleration `+0x30` 0x266. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 11 of the ov02 table `0x02100D8C` (entry `0x02100EC0`), bytes `+0x16` speed = 5, `+0x17` handling = 1, `+0x18` acceleration = 1, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- His block is the same as Taj's, including the odd second car grip word `+0x08` = `0xC000` (see [Taj](Taj.md)).
- **Unlock**: `BossScene_StateFinish` (ov03) sets misc flag `0x400` and queues cutscene `0xCF` (`LEVEL_WIZPIG_UNLOCKED`, shot `0x1491`) when the scene `0x89` beaten flag `0x4000` is set in game mode 2 (Adventure 2). In game mode 0 the same event unlocks Taj. The scene `0x88` race sets beaten flag `0x2000`.
- **Boss objects** (ov03): `WizpigBoss` (`0x0DE`, scene `0x88` `boss_Wizpig.lev`): `WizpigBoss_StateIdle`/`StateRun`/`StateJump`/`StateHit`/`StateRecover`, voices through `WizpigBoss_PlayOvertakeVoice` and `WizpigBoss_PlayRandomHitVoice` (racer sounds 247-252). `WizpigRocketBoss` (`0x0DF`, scene `0x89` `boss_Wizpig2.lev`) with `RocketExhaust` (`0x15B`) and `WizpigShockRing` (`0x15C`): states Idle, Launch, TakeOff, StartGlide, Glide, Run, Hit, ShockRing, Recover. Hazards in `0x89`: `LaserSpaceship` (`0x057`), `RollingAsteroid` (`0x0A6`), `ElectricZone` (`0x0DB`), `ElectricHazard` (`0x0E6`).
- **Other objects**: `WizpigHeadStatue` (`0x0D5`, ov01, central island), `WizpigGhostHead` (`0x0BB`, ov00, Haunted Woods, model `0x0454`).
- **Models**: race model `0x0F25` (car and plane), hovercraft model `0x0F27`, select model `0x0F21` (31 nodes, drawn at scale `0x59A` = 0.35 by `SelectCharacterModel_LoadModel`, which special-cases object type `0x139`). The robed Wizpig `0x0339` is the boss of scene `0x88` and the Wizpig of cutscene shots `0x0C6D`, `0x0F5A`, `0x0F7F`, `0x0FAE`, `0x1097`, `0x1128`, `0x133B` and the "Wizpig unlocked" shot `0x1491`. Scene `0x89` uses `0x10C2` and the rocket `0x0F9A`.
- **Animations**: car/plane `0x0F45`, `0x0F42`, `0x0F43`, `0x0F46`, `0x0F48`, `0x0F47` (+ `0x0F44` car only); hovercraft `0x0F37`, `0x0F34`, `0x0F35`, `0x0F38`, `0x0F3A`, `0x0F39`. Select clips: idle `0x0F59`, select and multiplayer pick both `0x0F58`. Boss on foot: `0x03D9` run, `0x03DB` hit, `0x03DC` recover, `0x11BC`, `0x11C0`, `0x11C1` jump. Rocket: `0x13BB`, `0x1198`, `0x13BC`, `0x12D8`.
- **Voice** (table `0x020981E8`): select `SE_I_Am_Wizpig` (246); hit `SE_Wizpig_Hit_01`-`03` (250-252); laugh `SE_Wizpig_Laugh_01`-`03` (247-249).
- **Sprites**: icon pair `0x1445`/`0x11BE`; HUD face icons (table `0x0209B90C`): overtake `0x14CE`, you hit him `0x14CC`, he hits you `0x14CD`, neck and neck `0x14CF`, palette `0x14D4`. The first three are never shown (opponents come only from characters 1-8).
- **Text**: `0x0F52`/`0x1268` name; `0x1481` (story), `0x12A8` ("Enter the mouth..."), `0x12A9` ("Wizpig has nowhere to hide!!"), `0x10A3`-`0x10A6` (amulet), `0x1359` (defeated), `0x127A` (unlocked).

## Unused and cut content

- **Six taunts nobody hears**: "Sorry to break the party, worms", "But I had to say goodbye", "C U later, worms", "You can't beat me", "Well, lookie here" and "It's the little worm" (`SE_Sorry_2_Break_The_Party_Worms` ... `SE_Its_The_Little_Worm`, 240-245). They are not loaded by any level, so the boss races never use them.
- **Three faces you never see**: his overtake, hit and got-hit HUD faces.
- **Unused robed-Wizpig animations**: `0x03DD` and `0x03DE`, made for a more detailed 36-bone robed Wizpig, are loaded with his first race but never played, and `0x0F5C` is a clip for yet another version of that skeleton.
- **A glitch you can see**: the "Wizpig 2 defeated" cutscene (`0x12B1`) plays a 36-bone animation on the 29-bone rocket-race model, so part of his mesh follows the wrong bones.
- **A cutscene that never plays**: the 66-second "Wizpig defeated" shot `0x0E17` (scene `0x93`) is never requested, which is just as well, because it needs a model (`0x0E14`) that is missing from the game.
- **Wizpig touch challenges**: the boss code can set up touch-screen versions of both Wizpig races, but no menu can start them. See [Boss races](Boss_races.md).

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Boss races](Boss_races.md), [Taj](Taj.md), [Amulets](Amulets.md)
- [Adventure Mode](Adventure_Mode.md), [Adventure 2](Adventure_2.md), [Future Fun Land](Future_Fun_Land.md)
- [Story](Story.md), [Haunted Woods](Haunted_Woods.md)
