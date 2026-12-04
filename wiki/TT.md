# T.T.

T.T. is a walking, talking stopwatch and the game's speed expert. He sets the ghost times in [Time Trial](Time_Trial.md), gets locked up by Wizpig behind the Wish Doors in [Adventure Mode](Adventure_Mode.md), and challenges you to the [Wish Races](Wish_Race.md). Beat all of his ghost times and he joins the roster as a secret racer with some of the best numbers in the game.

| | |
|---|---|
| Type | Character (unlockable racer; Time Trial and Wish Race opponent) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Unlock | Match or beat his Time Trial ghost with every vehicle on all 20 original tracks |
| Weight class | Middle |
| Select screen ratings | Speed 5, Handling 4, Acceleration 5 |
| Select-screen line | "I'm T.T." |
| Appears in | Every world hub, Wish Races, Time Trial, the Track Editor tutorials |
| Asset IDs | race model `0x0536`, hovercraft model `0x0D4C`, select/hub model `0x05EC`, cutscene model `0x0F80`, ghosts `0x10C8`, `0x13BD`-`0x1403` |

## In the game

### T.T. in Adventure Mode

- **Trapped behind the Wish Doors.** In each of the four main worlds, T.T. calls out from behind a locked door: "Help me! WizPig has trapped me behind this door. Find the hidden key to unlock it. Hurry!!!" Find the world's [Wish Key](Wish_Key.md), open the door, draw a track and race him in a [Wish Race](Wish_Race.md). Each win earns a piece of **T.T.'s amulet** ("Congratulations, you have won a piece of the T.T. amulet.").
- **Walking the hubs.** Once freed, T.T. strolls around that world's hub. Touch him and he says "Phew, thank you for rescuing me!" and gives you a hint.
- **The T.T. door.** With all four amulet pieces you can go through the T.T. door in [Future Fun Land](Future_Fun_Land.md) ("To enter this door, you must first collect all four pieces of T.T.'s amulet!"). See [Amulets](Amulets.md).
- **Track Editor teacher.** T.T.'s face marks the dots you join up in the first guided Wish Races ("join the T.T. icons together to create a racetrack!"). See [Track Editor](Track_Editor.md).

### How to unlock him

T.T. tells you himself: "You can unlock me as a playable character! Beat all my ghost times on every track, with every available vehicle, in single race mode!"

- Go to [Time Trial](Time_Trial.md). Every track has a T.T. ghost for each vehicle it allows. The menu shows "T.T. beaten!" or "T.T. unbeaten." for each.
- You need to **match or beat** his time (a tie counts) on all 20 tracks of the four main worlds and Future Fun Land, once for each vehicle each track allows. That comes to **46 races**.
- The four [DK Island](DK_Island.md) tracks also have T.T. ghosts, but they are optional.
- When the last one falls, the unlock scene plays: "Well done! You have unlocked T.T.! He is now a playable character in both single player and multiplayer."

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★★★★ (5/5) | car 5.938 (5th), hovercraft 5.082 (joint 3rd), plane 5.832 (5th) |
| Acceleration | ★★★★★ (5/5) | car 0.312 (3rd), hovercraft 0.17 (10th) |
| Handling | ★★★★☆ (4/5) | car steering 0.75 (joint 3rd) and grip 12 (joint 5th), hovercraft turning 4.87 (joint 1st) |
| Weight | not shown | 6 (middle class) |

Bigger numbers are better (the game's own units). T.T. is a great all-rounder, but the select screen oversells him a little:

- **Speed 5 bars?** His car is only 5th fastest. [Taj](Taj.md) and [Wizpig](Wizpig.md) (7.0), [Drumstick](Drumstick.md) and [Krunch](Krunch.md) are all faster in the car, and he is also behind several racers in the plane.
- **Acceleration 5 bars** is fair in the car (3rd best, behind only [Tiptup](Tiptup.md) and [Pipsy](Pipsy.md)), but his hovercraft is one of the slowest to pick up speed.
- **Handling 4 bars**: his car steers exactly like [Diddy Kong](Diddy_Kong.md)'s (3 bars) and grips no better, though his hovercraft turns as well as anyone's and his plane handling matches the little racers'.

All the same, he has no real weak spot in the car, which is why he is a favourite once unlocked.

### In Time Trial and Wish Races

In [Time Trial](Time_Trial.md), T.T.'s ghost races alongside you as a see-through T.T. In a Wish Race he is a real opponent, using his own racer and stats.

## Differences from the N64 version

- On N64 T.T. was also unlocked by beating his Time Trial times, but there were no Wish Races: on DS he is trapped behind the new Wish Doors, and he wanders the hubs once freed.
- On DS, beating him on the [DK Island](DK_Island.md) tracks is optional.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 10.** Name text `0x0BE5` ("T.T."); `0x1265` is a second copy. [Time Trial](Time_Trial.md) puts his ghost in racer slot 2 as character 10.
- **Driving stats**: character 10's block at `0x02097A30` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x6000; car grip `+0x04`/`+0x08` 0xC000/0xC00, car steering `+0x0C` 0xC00, car acceleration `+0x0E` 0x500, car top speed `+0x10` 0x5F00, `+0x12` 0x4000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5D50, plane handling `+0x18`/`+0x1C` 0x400/0x2800, plane acceleration `+0x20` 0x5D00; hovercraft top speed `+0x24` 0x5150, handling `+0x28` 0x8A0, turn rate `+0x2C` 0x4DF0, acceleration `+0x30` 0x2B8. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 8 of the ov02 table `0x02100D8C` (entry `0x02100E6C`), bytes `+0x16` speed = 5, `+0x17` handling = 4, `+0x18` acceleration = 5, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- **Unlock check** (`RaceScene_SaveResults`, ov00): in Time Trial (the race-type check reads `0x027E0B90`), if the player's time is less than or equal to the T.T. ghost's (or no T.T. ghost exists), `Progress_SetBit2C` marks that track and vehicle. When `Progress_HasBit2CForAllTracks` is true (tracks 0-19, each vehicle for which `Track_IsVehicleAllowed` is true: 46 combinations) and the current track is 0x13 or lower, misc flag `0x100` is set and `Progress_AddPendingCutscene(0x13, 0xCD)` queues `LEVEL_TT_UNLOCKED`. `CharacterGrid_SpawnModels` shows "???" until flag `0x100` is set.
- **Hub object**: `TT` (`0xE0`), `TT_StateWalkPath` follows spline path 1 in each world hub, `TT_StateTalk` shows `0x0BDA`/`0x0BDB` and the other hint texts.
- **Models**: race model `0x0536` (car and plane), hovercraft model `0x0D4C`, select model `0x05EC` (scale 1.0), which is also the T.T. of the four world hubs, the Track Editor and the "T.T. unlocked" shot `0x148F`. Cutscenes use a copy, `0x0F80` (shots `0x0FAE`, `0x12D4`); `0x0333` is a third copy listed only by a test level.
- **Animations**: car/plane `0x055E`, `0x055B`, `0x055C`, `0x055F`, `0x057D`, `0x0560` (+ `0x055D` car only); hovercraft `0x0FCE`, `0x0FCB`, `0x0FCC`, `0x0FCF`, `0x0FD1`, `0x0FD0`. Select clips: idle `0x05EF`, select `0x05EE`, multiplayer pick `0x05F1`; hub walk `0x05F3`.
- **Ghosts**: 72 ghost assets (`0x10C8`, `0x13BD`-`0x1403`), 57 distinct; see [Time Trial](Time_Trial.md) and [docs/formats.md](../docs/formats.md).
- **Voice** (table `0x020981E8`): select `SE_ImTT` (92); hit `SE_TT_Hit01`-`03` (122-124); laugh `SE_TT_Laugh01`-`03` (119-121).
- **Sprites**: icon pair `0x09E8`/`0x0995`; HUD face icons (table `0x0209B90C`): overtake `0x0BED`, you hit him `0x0BEB`, he hits you `0x0BEC`, neck and neck `0x0BEE`, palette `0x10E6`. T.T. is never a random opponent (`PlayerInfo_RandomizeOpponentCharacters` uses 1-8), but he races as character 10 in Wish Races, where the faces can show; the notices are switched off in Time Trial.
- **Text**: `0x0BE5`/`0x1265` name; `0x05A3` (trapped), `0x0BDA` (thanks), `0x0BDB` (unlock hint), `0x13B7` and `0x142E`-`0x1431` (amulet), `0x1372` (T.T. door), `0x1449`/`0x144A` (beaten / unbeaten), `0x1277` (unlocked), `0x0BCB` ("T.T.'s WISH RACE").

## Unused and cut content

- **Unused voice lines**: `SE_HiThereImTT` (95, a longer greeting), three overtake lines `SE_TT_OT_01`-`03` (116-118) and `SE_TT_Scream` (125). None is ever loaded outside the sound-test level.
- **Cut select animations**: `0x05ED`, `0x05F0`, `0x05F2`, plus `0x04C5`, a second export of his idle `0x05EF`.
- **An older T.T.**: clips `0x04C3`/`0x04C4` are for a T.T. skeleton with one extra bone (perhaps for a held prop) that no shipped model has.
- **Duplicate ghosts**: 15 of the 72 T.T. ghost assets are byte-identical copies, filling the slots of vehicles a track does not allow, and are never loaded. Ten more ghost recordings in an older format (`0x10C9`, `0x10CA`, `0x1110`-`0x1117`) are not used by anything.
- **T.T. picture frame**: sprites `0x09B2`-`0x09B4`, a framed T.T. picture, are in no level and never shown.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Time Trial](Time_Trial.md), [Wish Race](Wish_Race.md), [Wish Key](Wish_Key.md), [Amulets](Amulets.md)
- [Track Editor](Track_Editor.md), [Future Fun Land](Future_Fun_Land.md)
