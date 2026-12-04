# Trophy Race

A Trophy Race is a four-race cup: you race all four tracks of a world back to back and score points for each
finishing position. Whoever has the most points at the end wins the world's trophy. In
[Adventure Mode](Adventure_Mode.md) the gold trophies are what complete the signpost to
[Future Fun Land](Future_Fun_Land.md); outside it, the cups can be raced in single player and multiplayer.

| | |
|---|---|
| Type | Game mode / race format |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Races | 4, one per track of the world |
| Points | 1st 9, 2nd 7, 3rd 5, 4th 3, 5th 1, 6th-8th 0 |
| Cups | [Dino Domain](Dino_Domain.md), [Snowflake Mountain](Snowflake_Mountain.md), [Sherbet Island](Sherbet_Island.md), [Dragon Forest](Dragon_Forest.md), [Future Fun Land](Future_Fun_Land.md), [DK Island](DK_Island.md) |
| Rewards | gold, silver or bronze [trophy](Trophies.md) |
| Asset IDs | points table ov02 `0x020FFC44`; entrance object `0xE7` |

## In the game

### Points
Every race in the cup pays out the same way, in one player and in multiplayer:

| Position | 1st | 2nd | 3rd | 4th | 5th | 6th | 7th | 8th |
|---|---|---|---|---|---|---|---|---|
| Points | 9 | 7 | 5 | 3 | 1 | 0 | 0 | 0 |

After the fourth race everyone is ranked by total points. Ties share a place, so two players on the same score both
get the same trophy. First place takes **gold**, second **silver**, third **bronze**; anyone lower just gets credit for
finishing the cup.

### Opening a cup in Adventure
Each world hub has a trophy race entrance. It asks "Would you like to attempt to win the trophy for this world?" once
the world is done, and otherwise tells you to complete all the world's tasks first.

| Cup | Opens when |
|---|---|
| Dino Domain | [Tricky](Tricky.md) beaten twice |
| Snowflake Mountain | [Bluey](Bluey.md) beaten twice |
| Sherbet Island | [Bubbler](Bubbler.md) beaten twice |
| Dragon Forest | [Smokey](Smokey.md) beaten twice |
| Future Fun Land | all four Future Fun Land [Balloon Touch Challenges](Balloon_Touch_Challenge.md) at bronze or better |
| DK Island | all four [DK Island](DK_Island.md) tracks bought from [Taj](Taj.md) (track select only) |

Only a better result is saved: a bronze never overwrites a gold you already have. If you already own the gold, the
entrance just congratulates you.

### The signpost
Each gold trophy from the four main worlds earns a piece of a signpost, and the game counts them down ("One piece of the
signpost gained! Three pieces remain!!"). With all four golds the signpost is complete; come back to it after beating
Wizpig to launch to [Future Fun Land](Future_Fun_Land.md).

### Tip
Consistency beats a single win: four 2nd places (28 points) lose to a racer who wins three times and finishes 5th once
(28 points too, a tie), but beat someone with two wins and two 4th places (24).

## Differences from the N64 version
- The DS game uses one points table for every number of players. There is no special scoring for two-player or
  online cups.
- A sixth cup, [DK Island](DK_Island.md), is new. It opens once its four tracks have been bought.

## Technical details
For ROM hackers and the curious:

- **Points:** byte table at ov02 `0x020FFC44` = `9, 7, 5, 3, 1, 0, 0, 0`, indexed by finishing position in
  `ResultsScene_Load` (ov02 `0x020E6AD0`); totals in `0x020D0CBC`. Racers whose standings entry `+4` is -1 get nothing.
  The same table is used whatever the player count.
- **Final ranking:** dense ranking by points (ties share a place): gold grade `8` (nibble mask written as `0x88888`),
  silver `4`, bronze `2`, others `1`. `ResultsScene_UpdateTrophyProgress` writes it with `Progress_SetNibble00` only
  if better, counts gold cups with `MATH_CountPopulation` for the signpost texts `0x1355`-`0x1358`, and shows the
  result texts `0x0F13`-`0x0F16`.
- **Nibbles** of progress `+0x00` follow the hub scene order: 0 Dino Domain (`0x79`), 1 Sherbet Island (`0x7A`),
  2 Snowflake Mountain (`0x7B`), 3 Dragon Forest (`0x7C`), 4 Future Fun Land (`0x7D`). Cup table `0x02099878`; no hub
  -> cup 5 (DK Island).
- **Entrance:** `TrophyRaceEntrance` (type `0xE7`, `TrophyRaceEntrance_Activate` ov01 `0x020ECB18`) uses
  `Progress_IsWorldUnlocked` (`0x0203FAD4`): flags `0x40` / `0x100` / `0x400` / `0x1000` (second boss wins), bits 16-19
  of `+0x0C` for Future Fun Land, misc flags `0x2000`/`0x4000`/`0x8000`/`0x10000` for DK Island. Texts `0x0E8F`
  (prompt), `0x05A2` (not ready), `0x12A5` (gold already).
- **Signpost / launch:** `LighthouseLaunch` (`0x84`) checks gold in all four (`+0x00` bits `8`, `0x80`, `0x800`,
  `0x8000`), then scene `0x9C` `LEVEL_LIGHTHOUSE_LAUNCH`. Signpost cutscenes `0xBC`-`0xBF`.

## See also
- [Trophies](Trophies.md)
- [Adventure Mode](Adventure_Mode.md), [Multiplayer](Multiplayer.md)
- [Future Fun Land](Future_Fun_Land.md), [DK Island](DK_Island.md)
