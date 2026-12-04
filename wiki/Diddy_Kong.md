# Diddy Kong

Diddy Kong is the star of the game: the red-capped monkey who answers Timber's letter, rounds up his friends and comes to the island to stop Wizpig. He is one of the eight racers you can pick from the start, the character the game picks for you by default, and the "middle of the road" choice: average speed, decent acceleration and handling, and a light build.

| | |
|---|---|
| Type | Character (playable racer) |
| First appearance | Donkey Kong Country (1994); in this series, Diddy Kong Racing (N64, 1997) |
| Available | From the start (default pick) |
| Weight class | Light (shares every number with Dixie Kong) |
| Select screen ratings | Speed 2, Handling 3, Acceleration 3 |
| Select-screen line | "Hi, I'm Diddy" |
| Appears in | Opening story, intro and credits, the endings |
| Asset IDs | race model `0x0509`, hovercraft model `0x0D40`, select/cutscene model `0x04CB` |

## In the game

Diddy is a balanced racer and a safe first pick. He is the default character: if no one has been chosen yet, the game puts you in Diddy's seat. He drives exactly like [Dixie Kong](Dixie_Kong.md) in every vehicle, and almost exactly like [Tiny Kong](Tiny_Kong.md) (Tiny's car grips the road a little better).

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★☆☆☆ (2/5) | car 5.75 (joint 8th), hovercraft 5.00 (joint 8th), plane 5.75 (joint 8th) |
| Acceleration | ★★★☆☆ (3/5) | car 0.27 (joint 4th), hovercraft 0.30 (joint 3rd) |
| Handling | ★★★☆☆ (3/5) | car steering 0.75 (joint 3rd) and grip 12 (joint 5th), hovercraft turning 3.73 (joint 6th) |
| Weight | not shown | 4 (light class) |

Bigger numbers are better (the game's own units; speed is roughly distance per frame). The select screen gets Diddy about right: he really is an all-rounder, slower than the heavy racers and quicker off the line than them. His car is joint 8th fastest of 12 at top speed, but has the 4th-best acceleration and 3rd-best steering.

Two things the select screen does not tell you:

- **Weight matters in bumps.** When two racers collide, the lighter one gets pushed around more. Diddy sits in the light class (4), heavier only than [Tiptup](Tiptup.md) and [Pipsy](Pipsy.md).
- **Computer opponents do not use these numbers the same way.** Every computer racer's top speed is set by its race position, not its character, and in cars they all borrow Diddy's figures. So Diddy is, in a sense, the "template" racer every car opponent is built on.

Vehicle upgrades from [Taj's Wishes Menu](Taj_Wishes_Menu.md) add the same percentage boosts to every character, so they never change who is better at what.

### In the story

Diddy gets Timber's plea for help (delivered by [Squawks](Squawks.md)), writes back that he will round up the other Kongs and be there shortly, and arrives with [Tiny Kong](Tiny_Kong.md) and [Dixie Kong](Dixie_Kong.md). He is in the opening story, the intro and credits, and both endings. See [Story](Story.md).

### Voice

Diddy has a select-screen greeting, three "ouch" lines when hit and three laughs that play when he zooms past someone. There is also a scream that the game loads but never plays (see below).

### Face icons

During single-player races a little face pops up on the HUD when something happens between you and an opponent: one face for "they overtook you" (with a laugh), one for "you hit them", one for "they hit you" and one for "neck and neck at the finish". Diddy has all four.

## Differences from the N64 version

- Diddy has the same role as in the original, but the friends he brings are now [Tiny Kong](Tiny_Kong.md) and [Dixie Kong](Dixie_Kong.md) instead of [Banjo and Conker](Banjo_and_Conker.md).

## Technical details

For ROM hackers and the curious (USA addresses; every table below is byte-identical in EUR):

- **Character number 3.** `Character_GetNameText` gives text `0x0BDE` ("Diddy Kong") and also falls back to it for unknown numbers. `PlayerInfo_RandomizeOpponentCharacters` puts character 3 in player 0's slot when it is empty, and `Racer_Init` falls back to his icon pair `0x07EE`/`0x07ED` when a character has none.
- **Driving stats**: character 3's block at `0x02097B00` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x4000; car grip `+0x04`/`+0x08` 0xC000/0xC00, car steering `+0x0C` 0xC00, car acceleration `+0x0E` 0x450, car top speed `+0x10` 0x5C00, `+0x12` 0x4000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5C00, plane handling `+0x18`/`+0x1C` 0x300/0x15B0, plane acceleration `+0x20` 0x5C00; hovercraft top speed `+0x24` 0x5000, handling `+0x28` 0x7A0, turn rate `+0x2C` 0x3BA0, acceleration `+0x30` 0x4CD. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 2 of the ov02 table `0x02100D8C` (entry `0x02100DC4`), bytes `+0x16` speed = 2, `+0x17` handling = 3, `+0x18` acceleration = 3, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- **Computer racers**: `Racer_Init` also stores `0x02097C18[8]` (Diddy's block `0x02097B00`) at racer `+0xB8`. `CarRacer_InitStats` and `CarRacer_ApplyStatModifiers` use `+0xB8` instead of `+0xB4` when the racer's CPU byte (info `+0x1C`, `Racer_IsCpuFlagClear`) is set, so every computer car uses Diddy's car numbers whatever its character. `RaceScene_UpdateRace` then overrides every CPU racer's top speed each frame with `Racer_GetAiSpeedForRank` (vfunc `0x40`). Planes and hovercraft keep their own block (hovercraft also copy Diddy's `+0x30` into `+0x8F8`). Opponents are drawn only from characters 1-8 (`PlayerInfo_RandomizeOpponentCharacters`).
- **Upgrades**: `Racer_GetStatModifiers` uses the table `0x02097C70`, which points all twelve characters at the same block `0x02097E54` (14 upgrade kinds x 12 s16 percentages), so upgrades are character-neutral.
- **Third boss challenge**: when `Scene_IsBoss` and word `0x020D0C24` == 3, `Racer_Init` replaces the player's block with `0x02097ACC` (weight 3.0, car grip 21.0, top speed 5.875, otherwise Diddy's numbers), whoever the character is. See [Boss races](Boss_races.md).
- **Models**: race model `0x0509` (car and plane, from `Racer_GetCharacterAssetsForVehicle` tables `0x0208CC2C`/`0x0208CCFC`), hovercraft model `0x0D40` (table `0x0208CB5C`), select model `0x04CB` (`Character_GetInfo` `0x02098D04 + 3*0x34`, scale 1.1). `0x04CB` is also the cutscene Diddy: story shots `0x0CB0`, `0x0CB6`, `0x0CB7`, `0x0CC2`, `0x0D07`; intro/credits `0x0D1A`/`0x1196`; final cutscene `0x0F5A`; Wizpig 2 defeated `0x12D3`, `0x12D4`. The pencil he writes his reply with is model `0x0CBA` (story shots `0x0CC2`/`0x0CC3`).
- **Animations**: car/plane clips `0x056A`, `0x0567`, `0x0568`, `0x056B`, `0x0579`, `0x056C` (+ `0x0569` car only); hovercraft clips `0x0EE2`, `0x0EDF`, `0x0EE0`, `0x0EE3`, `0x0EE5`, `0x0EE4` (played by `Racer_PlayCharacterAnim`). Select clips: idle `0x04AB`, select `0x04AA`, multiplayer pick `0x04AD`.
- **Voice** (`Character_GetVoiceSounds`, table `0x020981E8`): select `SE_HiImDiddy` (134); hit `SE_DiddyHit01`-`03` (136-138); laugh `SE_DiddyLaugh01`-`03` (139-141).
- **Sprites**: icon pair `0x07EE`/`0x07ED` (table `0x0208CB28`, used by `Racer_Init` and `LobbyPlayerList_SetIcon`); HUD face icons (table `0x0209B90C`, `HudNotice_HandleMessage`): overtake `0x0C15`, you hit him `0x0C13`, he hits you `0x0C14`, neck and neck `0x0C16`, palette `0x10E5`.
- **Text**: name `0x0BDE`; story lines `0x0FB8` (Timber's letter "DIDDY, WE NEED YOUR HELP..."), `0x0FBB` (his reply), `0x0FBC`.

## Unused and cut content

- **Four cut select-screen animations**: `0x04A9` (21 frames), `0x04AC` (121), `0x04AE` (61), `0x04AF` (61). They sit between his three shipped select clips in the archive, run up to two seconds, and nothing loads them: about seven select animations were made and three were kept.
- **A scream nobody hears**: `SE_DiddyScream` (135) is loaded by the Wishes menu level but never played. Every racer has such a scream; the others are not even loaded.
- **Unused shot**: the cutscene shot `0x0E07`, loaded only by an orphan level list, animates Diddy's model; no scene plays it.
- **Unused Download Play icon**: a Diddy Kong head icon (`0x08D8`/`0x08D9`, also the loose files `2264.bin`/`2265.bin`) in banner-icon format, different from the cartridge's own icon, which shows Wizpig.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Dixie Kong](Dixie_Kong.md), [Tiny Kong](Tiny_Kong.md)
- [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md), [Vehicle upgrades](Vehicle_upgrades.md)
- [Story](Story.md), [Adventure Mode](Adventure_Mode.md)
