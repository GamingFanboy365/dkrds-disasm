# Taj

Taj is the friendly genie elephant who lives on [Timber's Island](Timbers_Island.md). He welcomes you to the island, swaps your vehicle, sets his own [challenges](Taj_Challenges.md) and runs the [Wishes menu](Taj_Wishes_Menu.md) where you spend your coins. Finish the whole adventure and he becomes a playable racer too: a heavyweight with the joint fastest car in the game.

| | |
|---|---|
| Type | Character (story character, challenge rival, unlockable racer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Unlock | Beat Wizpig's second race (in Future Fun Land) in Adventure Mode |
| Weight class | Heaviest (shares every racing number with Wizpig) |
| Select screen ratings | Speed 5, Handling 1, Acceleration 1 |
| Select-screen line | "Hello there, I'm Taj" |
| Appears in | The central island, his tent, his challenges, the Wishes menu, the endings |
| Asset IDs | race model `0x0F24`, hovercraft model `0x0F26`, select/hub model `0x0F20` (also `0x032A`), cutscene model `0x0E15` |

## In the game

### Taj on the island

"Hello There, I am Taj. Welcome to the Island." Taj is the first face you meet in [Adventure Mode](Adventure_Mode.md). He wanders the central island and appears at several spots; bump into him to talk. He can:

- **Change your vehicle** between [Car](Car.md), [Hovercraft](Hovercraft.md) and [Plane](Plane.md) with a magic word ("Abracadabra!", "Alla-kazoo!", "Alla-kazaam!").
- **Start one of his challenges.** Three of them are races against Taj himself, riding his magic carpet. See [Taj's Challenges](Taj_Challenges.md).
- **Take you to the Wishes menu**, the shop where you buy [upgrades](Vehicle_upgrades.md), paint jobs and extras. You can also get there by rubbing the magic lamp in his tent ("How can I help you?"). See [Taj's Wishes Menu](Taj_Wishes_Menu.md).
- **Teleport you to his tent.**

When you reach certain balloon totals he comes to find you himself, because he has something new to offer.

### How to unlock him

Beat Wizpig in his second race, the plane race in [Future Fun Land](Future_Fun_Land.md), in the first run of Adventure Mode. After the ending a scene shows Taj joining in: "Well done! You have unlocked Taj! He is now a playable character in both single player and multiplayer." (Beating that same race again in [Adventure 2](Adventure_2.md) unlocks [Wizpig](Wizpig.md).) See [Boss races](Boss_races.md).

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★★★★ (5/5) | car 7.00 (joint 1st), hovercraft 5.082 (joint 3rd), plane 5.875 (joint 1st) |
| Acceleration | ★☆☆☆☆ (1/5) | car 0.144 (joint 9th), hovercraft 0.15 (joint 11th) |
| Handling | ★☆☆☆☆ (1/5) | car steering 0.65 (joint 7th) and grip 12 (joint 5th), hovercraft turning 4.87 (joint 1st) |
| Weight | not shown | 10 (heaviest class) |

Bigger numbers are better (the game's own units). Taj and Wizpig share every racing number, so whichever you prefer, they drive the same. The select screen paints them as pure speed demons, which is half right:

- **Speed 5 bars** is true in the car and plane: his car's top speed of 7.0 is the best in the game (tied with Wizpig) by a long way. His hovercraft is less special, joint 3rd.
- **Acceleration 1 bar** is fair: he is slow to get going, though in the car he is no slower than [Krunch](Krunch.md) and [Drumstick](Drumstick.md), who show 2 and 5 bars.
- **Handling 1 bar** is unfair. His car steers better than Krunch's, Drumstick's, [Bumper](Bumper.md)'s and [Timber](Timber.md)'s, and his hovercraft turns as sharply as anyone's.
- He is the heaviest racer (weight 10, tied with Wizpig), so he wins most bumping matches.

**Tip:** in the car on a fast, flowing track, he is very hard to catch once he is up to speed. Avoid getting hit, since recovering takes him the longest.

### Voice and faces

As a racer he has a select-screen greeting, three "ouch" lines and a laugh. He has the usual four HUD face icons, but he is never picked as a computer opponent, so you can only ever see his "neck and neck" face, when you are playing as him.

## Differences from the N64 version

- On N64 Taj was not playable. He is a new racer on DS.
- Taj now lives in a tent you can visit, and he runs the new Wishes menu shop.
- His challenges include new ones (blowing out torches with the microphone, collecting tokens). See [Taj's Challenges](Taj_Challenges.md).

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 11.** Name text `0x0F51` ("Taj"); `0x1266` is a second copy.
- **Driving stats**: character 11's block at `0x02097A64` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0xA000; car grip `+0x04`/`+0x08` 0xC000/0xC000, car steering `+0x0C` 0xA66, car acceleration `+0x0E` 0x250, car top speed `+0x10` 0x7000, `+0x12` 0x4000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5E00, plane handling `+0x18`/`+0x1C` 0x100/0x2800, plane acceleration `+0x20` 0x5A00; hovercraft top speed `+0x24` 0x5150, handling `+0x28` 0x8A0, turn rate `+0x2C` 0x4DF0, acceleration `+0x30` 0x266. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 7 of the ov02 table `0x02100D8C` (entry `0x02100E50`), bytes `+0x16` speed = 5, `+0x17` handling = 1, `+0x18` acceleration = 1, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- His block is word-for-word the same as Wizpig's. In both, the second car grip word `+0x08` is `0xC000`, equal to `+0x04`; every other racer has `+0x08` = `+0x04` / 16. `CarRacer_UpdateVehiclePhysics` blends between the two words, so for these two the blend does nothing and they keep full grip at both ends; it looks like a data slip in the two new racers' blocks.
- **Unlock**: `BossScene_StateFinish` (ov03): when the beaten flag `0x4000` (scene `0x89`, rocket Wizpig) is set in game mode 0 (Adventure), misc flag `0x200` is set and cutscene `0xCE` (Taj unlocked, shot `0x1490`) is queued. `CharacterGrid_SpawnModels` shows "???" until flag `0x200` is set.
- **Hub objects** (ov01): `Taj` (`0x073`, menu, challenges, vehicle change, teleport to the tent scene `0x7F`, wishes scene `0x11`; `Taj_StateTalk`, `Taj_StateMenu`, `Taj_PlayMagicWord`); `TajRival` (`0x05E`, Taj on the carpet in the challenges); `MagicLamp` (`0x0B4`, `MagicLamp_StateRub`); `WishesTaj` (`0x13B`, ov02, on the Wishes screen).
- **Models**: race model `0x0F24` (car and plane), hovercraft model `0x0F26`, select model `0x0F20` (also the "Taj unlocked" shot `0x1490`). The hub uses `0x032A`, which is byte-for-byte identical to `0x0F20`. Cutscenes use `0x0E15` (shots `0x0E2C` balloon win, `0x0F5A`/`0x0F7F` final, `0x0FAE`, `0x0FDB` start of the game, `0x12D3`/`0x12D4`, and the unused `0x0E17`).
- **Animations**: car/plane `0x0F3E`, `0x0F3B`, `0x0F3C`, `0x0F3F`, `0x0F41`, `0x0F40` (+ `0x0F3D` car only); hovercraft `0x0F2F`, `0x0F2C`, `0x0F2D`, `0x0F31`, `0x0F33`, `0x0F32`. Select clips: idle `0x0F57`, select and multiplayer pick both `0x0F56`. Hub clips `0x04BC`, `0x04BD`, `0x04BF`, `0x04C0`, `0x083A`, `0x0BB3`.
- **Voice**: select `SE_Taj_HelloThereImTaj` (215); hit `SE_Taj_Hit_01`-`03` (254-256); the three laugh slots of table `0x020981E8` all hold `SE_Taj_Laugh` (253). Hub lines: `SE_Taj_HelloFriend` (211), `SE_Taj_Abracadabra`/`AllaKazoo`/`AllaKazaam` (212-214), `SE_Taj_SelectAVehicle` (217), `SE_Taj_HowCanIHelpYou` (219).
- **Sprites**: icon pair `0x1444`/`0x0956`; HUD face icons (table `0x0209B90C`): overtake `0x14D2`, you hit him `0x14D0`, he hits you `0x14D1`, neck and neck `0x14D3`, palette `0x14D5`. Opponents come only from characters 1-8, so the first three are never shown.
- **Text**: `0x0F51`/`0x1266` name, `0x1250` (welcome), `0x1278` (unlocked), `0x1487` ("Why don't you visit Taj?").

## Unused and cut content

- **Three unused hub lines**: "Come with me" (`SE_Taj_ComeWithMe`, 216), "Select a challenge" (`SE_Taj_SelectAChallenge`, 218) and "Welcome, I will..." (`SE_Taj_WelcomeIWill`, 220) are loaded with the central island but never played.
- **Three faces you never see**: his overtake, hit and got-hit HUD faces.
- **Cut animations**: `0x04BE` (121 frames), `0x0E21` (31) and `0x0E27` (21) are never loaded.
- **Cushions**: three cushion objects that racers can push around (blue, purple and red) exist in the code but are placed nowhere; they were probably meant for Taj's tent.
- **Duplicate model**: his hub model and select model are two identical copies of the same file.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Taj's Challenges](Taj_Challenges.md), [Taj's Wishes Menu](Taj_Wishes_Menu.md), [Taj Token](Taj_Token.md)
- [Wizpig](Wizpig.md), [Boss races](Boss_races.md), [Timber's Island](Timbers_Island.md)
