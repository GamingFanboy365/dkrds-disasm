# Dixie Kong

Dixie Kong, Diddy's ponytailed girlfriend, is one of the two Kongs who join the race in the DS version. Diddy brings her along to Timber's Island at the start of the adventure, and she is playable from the start. On the track she is a carbon copy of Diddy: same speed, same acceleration, same handling, same weight.

| | |
|---|---|
| Type | Character (playable racer) |
| First appearance | Donkey Kong Country 2 (1995); new to Diddy Kong Racing in the DS version |
| Available | From the start |
| Weight class | Light (shares every number with Diddy Kong) |
| Select screen ratings | Speed 2, Handling 3, Acceleration 3 |
| Select-screen line | "Hi, I'm Dixie" |
| Appears in | Opening story, the endings |
| Asset IDs | race model `0x09DA`, hovercraft model `0x0D41`, select model `0x12A6`, cutscene model `0x05F5` |

## In the game

Dixie is a balanced, beginner-friendly pick. Every driving number she has is identical to [Diddy Kong](Diddy_Kong.md)'s, so choosing between them is purely a matter of taste. [Tiny Kong](Tiny_Kong.md) is the same again except that Tiny's car grips a bit better.

### Stats

| Stat | Select screen | What the game actually uses (rank of 12) |
|---|---|---|
| Top speed | ★★☆☆☆ (2/5) | car 5.75 (joint 8th), hovercraft 5.00 (joint 8th), plane 5.75 (joint 8th) |
| Acceleration | ★★★☆☆ (3/5) | car 0.27 (joint 4th), hovercraft 0.30 (joint 3rd) |
| Handling | ★★★☆☆ (3/5) | car steering 0.75 (joint 3rd) and grip 12 (joint 5th), hovercraft turning 3.73 (joint 6th) |
| Weight | not shown | 4 (light class) |

Bigger numbers are better (the game's own units). The select screen is honest about her: an all-rounder that trades top speed for a lively start and good steering. In bumps she is on the light side (weight 4), so heavier racers like [Krunch](Krunch.md) can shove her around.

### In the story

Dixie arrives on the island with Diddy and Tiny after Diddy answers Timber's letter, and takes part in the celebrations at the end. See [Story](Story.md).

### Voice and faces

She has a "Hi, I'm Dixie" greeting on the select screen, three hit lines and three laughs in races, and the usual four HUD face icons (overtaking, being hit, hitting, neck and neck).

## Differences from the N64 version

Dixie was not in the N64 game. She and [Tiny Kong](Tiny_Kong.md) take the places of [Banjo and Conker](Banjo_and_Conker.md), whom Rare could no longer use in a Nintendo game.

## Technical details

For ROM hackers and the curious (USA addresses; identical in EUR):

- **Character number 7.** Name text `0x0BE2` ("Dixie Kong", `Character_GetNameText`).
- **Driving stats**: character 7's block at `0x02097994` (0x34 bytes, found through the pointer table `0x02097C08` by `Racer_Init` and kept at racer `+0xB4`). Raw values (1.0 = `0x1000`): weight `+0x00` 0x4000; car grip `+0x04`/`+0x08` 0xC000/0xC00, car steering `+0x0C` 0xC00, car acceleration `+0x0E` 0x450, car top speed `+0x10` 0x5C00, `+0x12` 0x4000 (a speed threshold read by `CarRacer_UpdateVehiclePhysics`); plane top speed `+0x14` 0x5C00, plane handling `+0x18`/`+0x1C` 0x300/0x15B0, plane acceleration `+0x20` 0x5C00; hovercraft top speed `+0x24` 0x5000, handling `+0x28` 0x7A0, turn rate `+0x2C` 0x3BA0, acceleration `+0x30` 0x4CD. Readers: `CarRacer_InitStats`/`CarRacer_ApplyStatModifiers`, `PlaneRacer_InitStats`, `HovercraftRacer_InitStats`, `Racer_UpdateCollisionMass` (weight).
- **Select-screen ratings**: grid slot 3 of the ov02 table `0x02100D8C` (entry `0x02100DE0`), bytes `+0x16` speed = 2, `+0x17` handling = 3, `+0x18` acceleration = 3, drawn by `CharacterSelectScene_ShowCharacter` (ov07) next to the speedometer, steering-wheel and tyre icons of sprite `0x1299`. Nothing else reads these bytes.
- Her block `0x02097994` holds exactly the same 13 words as Diddy's `0x02097B00`.
- **Models**: race model `0x09DA` (car and plane), hovercraft model `0x0D41`, select model `0x12A6` (`Character_GetInfo`, scale 1.3). The cutscenes use a different, denser Dixie model, `0x05F5` (265 vertices against the select model's 199), in story shots `0x0CB0` and `0x0D07`, the final cutscene `0x0F5A` and Wizpig 2 defeated `0x12D4`. Both have the same 22-node skeleton.
- **Animations**: car/plane `0x09D7`, `0x09D4`, `0x09D5`, `0x09D8`, `0x09DD`, `0x09D9` (+ `0x09D6` car only); hovercraft `0x0EB2`, `0x0EAF`, `0x0EB0`, `0x0EB3`, `0x0EB5`, `0x0EB4`. Select clips: idle `0x064F`, select `0x05F6`, multiplayer pick `0x0651`.
- **Voice** (table `0x020981E8`): select `SE_HiImDixie` (142); hit `SE_DixieHit01`-`03` (144-146); laugh `SE_DixieLaugh01`-`03` (147-149).
- **Sprites**: icon pair `0x07EF`/`0x07F6`; HUD face icons (table `0x0209B90C`): overtake `0x0C10`, you hit her `0x0C0E`, she hits you `0x0C0F`, neck and neck `0x0C11`, palette `0x10ED`.
- `Racer_SetupNodeCallbacks` gives characters 7 (Dixie) and 4 (Tiny) extra node callbacks (nodes `0x0D`-`0x11`), the only racers that get them.

## Unused and cut content

- **Four cut select animations**: `0x0650` (9 frames), `0x0652` (7), `0x0653` (9) and `0x090C` (5), next to her three shipped clips; nothing loads them.
- **Unused scream**: `SE_DixieScream` (143) exists only in the sound-test level and is never played.
- **Extra model on the select screen**: the `Character_Select` level loads the cutscene model `0x05F5` as well, but the select screen shows `0x12A6`, so that copy is never drawn there.
- The never-played "Wizpig defeated" shot `0x0E17` also includes her.

See [Unused content](Unused_content.md) and [`unused.md`](../docs/unused.md).

## See also

- [Diddy Kong](Diddy_Kong.md), [Tiny Kong](Tiny_Kong.md), [Banjo and Conker](Banjo_and_Conker.md)
- [Differences from N64](Differences_from_N64.md)
- [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md)
