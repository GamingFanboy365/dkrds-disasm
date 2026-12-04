# Touch challenges

The hub island of the DS game is full of little stylus and microphone toys. Stop your vehicle next to one, tap it, and
the camera zooms in for a short touch-screen game: draw a shape in the sand, flick an ice block, scratch a lottery card,
rub Taj's lamp, fling a frog. Two of them hide [Golden Balloons](Golden_Balloon.md), and the rest pay out
[Rare Coins](Rare_Coin.md) or unlock things. This page covers the hub toys; the touch races on the tracks have their
own pages ([Balloon Touch Challenge](Balloon_Touch_Challenge.md), and the Boss Touch Challenges on
[Boss races](Boss_races.md)).

| | |
|---|---|
| Type | Hub mini-games (Adventure) |
| First appearance | new in DS |
| Where | the central island of [Timber's Island](Timbers_Island.md) |
| Balloons | 2 (drawing puzzle, ice block) |
| Controls | stylus, microphone |
| Asset IDs | objects `0x5F`, `0xAF`, `0xBF`, `0x61`, `0xAD`, `0x48`-`0x4A`, `0xBC`, `0xB4` |

## In the game

| Challenge | What you do | Reward |
|---|---|---|
| **Drawing puzzle** | A patch of sand you draw in with the stylus on an 8x8 grid. The game checks your drawing against three shapes. | a **square** gives you a scratch card; a **circle** gives 10 coins; a **balloon** gives a **Golden Balloon** |
| **Sliding ice block** | Flick a block of ice across the ice with a quick stylus swipe and steer it into the goal. It bounces off walls; if it goes wrong, it is reset. | a **Golden Balloon** frozen inside rises out of the block |
| **Scratch card** | Collect the card, then pick one of three cards, scratch it with the stylus and blow the dust away with the microphone. | coins |
| **Carving rock** | Carve a set outline into a rock on an 8x8 grid: a narrow neck at the top that opens into a wide, rounded bottom (a bottle or vase-like shape). Some cells must be carved and some must be left alone. | the rock rumbles and blows apart; it stays gone for good |
| **Palm catapults** | Two palm trees you bend back with the stylus to fire coconuts. | coconuts to knock things with |
| **Cracked walls** | Three cracked walls that can be broken. | coins |
| **Frogs** | Four frogs hop around the island. Tap one, pull back with the stylus and let go to fling it. Fling the right one onto the right spot and it turns back into [Drumstick](Drumstick.md). | [Drumstick](Drumstick.md) as a playable character |
| **Magic lamp** | In [Taj](Taj.md)'s tent, rub his lamp with the stylus. Taj appears in a cloud of smoke. | opens [Taj's Wishes Menu](Taj_Wishes_Menu.md) |

### The "secret balloon in the sand"
The sand drawing puzzle is the stylus tracing that hides a balloon: draw the outline of a balloon, round at the top
with a little knot at the bottom, and a Golden Balloon pops out. The other two shapes it knows (square and circle) give
the scratch card and coins.

### Balloon count
These two hub balloons, plus the five from [Taj's challenges](Taj_Challenges.md), the 20 races and the 20
[Balloon Touch Challenges](Balloon_Touch_Challenge.md), make up the 47 balloons of
[Adventure Mode](Adventure_Mode.md). Only the drawing puzzle and the ice block give balloons; the other toys give
coins, items or unlocks.

### Tips
- The drawing puzzle remembers which rewards you have already taken, separately for
  [Adventure 2](Adventure_2.md), so you can collect them again in the mirrored run.
- For the ice block, short sharp flicks work: the block only moves when the stylus travels far enough in a fraction of
  a second.

## Differences from the N64 version
On N64 a few balloons on Timber's Island were simply lying around, hidden in out-of-the-way spots. On DS the extra
hub balloons are earned through these touch games instead.

## Technical details
For ROM hackers and the curious:

- **Drawing puzzle:** `ShapePuzzle` (`0x5F`, at about 53.8, -3.8, -70.2 in `central_hub`) with canvas
  `ShapePuzzleCanvas` (`0x108`). Cells are 16 px on an 8x8 grid (64-bit mask `+0x2BC`). `ShapePuzzle_MatchPattern`
  (ov01 `0x020E879C`) compares it with three required/forbidden pairs at ov01 `0x020F5E88`: index 0 square, 1 circle,
  2 balloon. `ShapePuzzle_SetupReward` (`0x020E8818`) spawns `0x61` (scratch card), `0x10A` (coins) or `0x60` (golden
  balloon) and sets adventure flags 1, 2-`0x20` and `0x40` (`Progress_SetAdventureFlags`: `+0x114` in Adventure,
  `+0x115` in Adventure 2).
- **Ice block:** `SlidingIceBlock` (`0xBF`). A flick needs a drag of about 31 px within 10 frames
  (`SlidingIceBlock_StateFlick`); friction 0.95 per frame (`SlidingIceBlock_Move`). On success it carries a
  `GoldenBalloonReveal` (`0x109`) which rises after 300 frames and turns into a golden balloon
  (`GoldenBalloonReveal_Update` sets progress flag `0x40000`).
- **Carving rock:** `CarveRock` (`0xAF`) with stand `0x36` (model `0x8A4`). `CarveRock_IsShapeComplete`
  (ov01 `0x020E9A58`) checks the 8x8 mask against required words `0x42242424`/`0x18420081` and forbidden words
  `0x0081C3C3`/`0x81003C3C` (rows 0-3 and 4-7). Success: rumble, explode, flags110 `8`, save.
- **Scratch card:** `ScratchCardGame` (`0x61`): three cards, stylus scratch, microphone blow (`MicPrompt`), coins via
  `Progress_SetCoins`.
- **Others:** `PalmCatapult` (`0xAD`) firing `Coconut` (`0x107`); `HubCrackedWall` (`0x48`-`0x4A`, flags110 on break);
  `HubFrog` (`0xBC`, `HubFrog_StateFlung` swaps the model when the frog lands near its target while misc flag `0x80`
  is unset); `MagicLamp` (`0xB4`, intro text `0x0586`, enters scene `0x11` `LEVEL_FE_WISHES`).

## See also
- [Golden Balloon](Golden_Balloon.md), [Rare Coin](Rare_Coin.md)
- [Taj's challenges](Taj_Challenges.md), [Balloon Touch Challenge](Balloon_Touch_Challenge.md)
- [Drumstick](Drumstick.md), [Taj's Wishes Menu](Taj_Wishes_Menu.md)
- [Timber's Island](Timbers_Island.md)
