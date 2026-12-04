# Drumstick

Drumstick the rooster is a secret racer. Wizpig has turned him into a frog, and he hops around the middle of [Timber's Island](Timbers_Island.md) with the other frogs until you find a way to change him back. Once freed he is a heavy, fast racer who is hard to steer, much like [Krunch](Krunch.md).

| | |
|---|---|
| Type | Character (unlockable racer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Unlock | Fling a frog onto the special spot on the island, then run over the crested frog |
| Weight class | Heavy (shares most numbers with Krunch) |
| Select screen ratings | Speed 4, Handling 2, Acceleration 5 |
| Select-screen line | "I'm Drumstick" |
| Appears in | His own unlock scene |
| Asset IDs | race model `0x0532`, hovercraft model `0x0D42`, select model `0x1429`, unlock-scene model `0x05CC`, frog models `0x033D`/`0x033B` |

## In the game

### How to unlock him

1. Four frogs hop around the central island of Timber's Island. They are one of the island's [touch challenges](Touch_challenges.md).
2. Touch a frog, pull back with the stylus and let go to fling it through the air.
3. If a frog lands close to one particular spot on the island, it turns into a frog with a red rooster's crest and lets out one of Drumstick's squawks. Any of the four frogs will do, and the trick only works while Drumstick is still locked.
4. Drive over the crested frog. He gets squashed, the game saves, and a short scene shows Drumstick back to his old self: "Congratulations, you have unlocked Drumstick!"

From then on he is playable in single player and multiplayer ("Well done! You have unlocked Drumstick! He is now a playable character in both single player and multiplayer.").

You do **not** need any trophies first: the game only checks that Drumstick is still locked and that the frog landed in the right place.

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★★★☆ (4/5) | car 6.312 (3rd), hovercraft 5.125 (joint 1st), plane 5.875 (joint 1st) |
| Acceleration | ★★★★★ (5/5) | car 0.144 (joint 9th), hovercraft 0.18 (joint 8th) |
| Handling | ★★☆☆☆ (2/5) | car steering 0.45 (joint 11th) and grip 9 (joint 11th), hovercraft turning 3.50 (joint 11th) |
| Weight | not shown | 8 (heavy class) |

Bigger numbers are better (the game's own units). This is where the select screen is furthest from the truth:

- It gives him **5 bars of acceleration**, the joint best on the screen. In reality his acceleration is tied for the **lowest** in the car, exactly the same as Krunch's (2 bars), Taj's and Wizpig's (1 bar).
- His handling (2 bars) is honest: he has the weakest steering, grip and hovercraft turning in the game, tied with Krunch.
- His speed (4 bars) undersells him a little: only Taj and Wizpig have faster cars, and no one has a faster hovercraft or plane.

He and Krunch share every number except car top speed, where Drumstick is quicker (6.31 against 6.13). So think of him as "Krunch, but faster in the car".

At weight 8 he is heavy, so he can bully the light racers in bumps.

**Tip:** like Krunch, he is at his best on long, open tracks. Keep out of trouble, because getting back up to speed takes a while.

### Face icons

Drumstick has the usual four HUD face icons, but since computer opponents are only ever picked from the eight starting racers, he can never be your opponent in a single-player race. That means three of his faces (overtaking you, you hitting him, him hitting you) can never appear. The fourth, the "neck and neck" face, can show up when you are playing as him.

## Differences from the N64 version

- On N64 you simply ran over the frog with the rooster's crest once it turned up later in the adventure. On DS no crested frog appears on its own: you make one by flinging a frog onto the right spot with the stylus.
- His unlock scene and messages are new.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 9.** Name text `0x0BE4` ("Drumstick"); `0x1267` is a second copy of the name.
- **Driving stats**: character 9's block at `0x020979FC` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x8000; car grip `+0x04`/`+0x08` 0x9000/0x900, car steering `+0x0C` 0x733, car acceleration `+0x0E` 0x250, car top speed `+0x10` 0x6500, `+0x12` 0x1400 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5E00, plane handling `+0x18`/`+0x1C` 0x100/0x1200, plane acceleration `+0x20` 0x5A00; hovercraft top speed `+0x24` 0x5200, handling `+0x28` 0x5A0, turn rate `+0x2C` 0x37F0, acceleration `+0x30` 0x2E1. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 4 of the ov02 table `0x02100D8C` (entry `0x02100DFC`), bytes `+0x16` speed = 4, `+0x17` handling = 2, `+0x18` acceleration = 5, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- Compared with Krunch's block, only car top speed `+0x10` (`0x6500` against `0x6200`) and the car speed threshold `+0x12` (`0x1400` against `0x1000`) differ.
- **Unlock**: `HubFrog` (object `0x0BC`, ov01), four placed in `central_hub` (placements `0x00FC`, group 0, always present). `HubFrog_StatePullBack` handles the stylus pull, `HubFrog_StateFlung` the flight. When it lands, if misc flag `0x80` (`Progress_HasMiscFlags`, `0x020D14BC`) is clear, the frog is within 5.0 units of its target point (stored at frog `+0x2E0`; the hub's spline path `0x0C` with ID 700, at about (4.7, 9.8, 44.8), a little above the frogs' usual height) and the byte `0x020F71B0` is 0, `HubFrog_SwapModel` swaps model `0x033D` for the crested `0x033B` and the frog enters `HubFrog_StateTransformed` (hop, `SE_DrumHit01`). Running it over calls `HubFrog_Squash`, which sets misc flag `0x80` and saves; `HubFrog_Update` then exits to scene `0x9B` (`LEVEL_DRUMSTICK_UNLOCKED`, cutscene shot `0x0FED`), which returns to the hub (`0x7E`). No trophy, balloon or other progress flag is read anywhere in this chain.
- **Select grid**: `CharacterGrid_SpawnModels` shows "???" (text label `0x129`) in his slot until misc flag `0x80` is set.
- **Models**: race model `0x0532` (car and plane), hovercraft model `0x0D42`, select model `0x1429` (scale 1.6). His unlock scene uses an older model, `0x05CC`.
- **Animations**: car/plane `0x053A`, `0x0537`, `0x0538`, `0x053B`, `0x0578`, `0x053C` (+ `0x0539` car only); hovercraft `0x0EC6`, `0x0EC3`, `0x0EC4`, `0x0EC7`, `0x0EC9`, `0x0EC8`. Select clips: idle `0x05CF`, select `0x05CE`, multiplayer pick `0x05D1`.
- **Voice** (table `0x020981E8`): select `SE_ImDrumStick` (150); hit `SE_DrumHit01`-`03` (152-154; the frog's transformation also plays 152); laugh `SE_DrumLaugh01`-`03` (155-157).
- **Sprites**: icon pair `0x0993`/`0x0996`; HUD face icons (table `0x0209B90C`): overtake `0x0C0B`, you hit him `0x0C09`, he hits you `0x0C0A`, neck and neck `0x0C0C`, palette `0x10EC`. `PlayerInfo_RandomizeOpponentCharacters` only draws opponents from characters 1-8, so the first three can never be shown; the neck-and-neck notice shows both leaders, so `0x0C0C` can appear when the player is Drumstick.
- **Text**: `0x0BE4`/`0x1267` name, `0x12A7` and `0x1279` unlock messages.

## Unused and cut content

- **Three faces you never see**: his overtake, hit and got-hit HUD faces are loaded but can never be shown (see above).
- **Four cut select animations**: `0x05CD` (5 frames), `0x05D0` (13), `0x05D2` (7), `0x05D3` (9); nothing loads them.
- **Unused scream**: `SE_DrumScream` (151), only in the sound-test level.
- **A spare model on the select screen**: the `Character_Select` level loads the older Drumstick model `0x05CC` as well as `0x1429`, but only `0x1429` is shown there.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Krunch](Krunch.md), [Touch challenges](Touch_challenges.md), [Timber's Island](Timbers_Island.md)
- [Taj's Wishes Menu](Taj_Wishes_Menu.md) (shows unlocked racers)
