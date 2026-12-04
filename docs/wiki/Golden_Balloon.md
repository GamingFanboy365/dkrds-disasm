# Golden Balloon

Golden Balloons are the main prize of [Adventure Mode](Adventure_Mode.md). You win them by beating races and
challenges, and you need them to open the doors on [Timber's Island](Timbers_Island.md): every world door and every
track door asks for a certain number. There are 47 in all, and the last door of the game wants every one of them.

| | |
|---|---|
| Type | Collectible (Adventure progress) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Total | 47 |
| Used for | opening world and track doors, the final Wizpig door |
| Asset IDs | object `0x60`; billboard `0x60B` |

## In the game

### Where to find them

| Source | Balloons |
|---|---|
| Winning each of the 20 Adventure races for the first time | 20 |
| Reaching bronze or better in each of the 20 [Balloon Touch Challenges](Balloon_Touch_Challenge.md) for the first time | 20 |
| [Taj's challenges](Taj_Challenges.md) in the hub: car, plane and hovercraft races, the torch challenge and the token challenge | 5 |
| Hub [touch challenges](Touch_challenges.md): the balloon shape in the drawing puzzle and the sliding ice block | 2 |
| **Total** | **47** |

- A race only gives a balloon for **first place**.
- Balloons won in the hub appear as a big golden balloon you drive into. If you leave without grabbing it, it is
  waiting on the island the next time you come back.

### What they open
- **World doors** on the central island: 1 balloon for [Dino Domain](Dino_Domain.md), 2 for
  [Snowflake Mountain](Snowflake_Mountain.md), 10 for [Sherbet Island](Sherbet_Island.md) and 16 for
  [Dragon Forest](Dragon_Forest.md).
- **Track doors** inside each world have two numbers: one for the race and a higher one for its
  [Balloon Touch Challenge](Balloon_Touch_Challenge.md). In Dino Domain these are 1/6, 2/7, 3/8 and 5/10. The full list
  is on the [Adventure Mode](Adventure_Mode.md) page.
- **Taj** offers new challenges when you reach 4, 6, 24 and 28 balloons.
- The door to the final race against [Wizpig](Wizpig.md) needs every balloon.

### Tips
- Early on, alternate between worlds: Snowflake Mountain opens with only 2 balloons, so you do not have to finish all
  of Dino Domain first.
- The two hub puzzles and Taj's races are easy balloons that do not need any racing skill on the tracks.

## Differences from the N64 version
- The second balloon of each N64 track came from the silver coin challenge; on DS it comes from the
  [Balloon Touch Challenge](Balloon_Touch_Challenge.md).
- Two of the free island balloons now come from touch-screen puzzles.

## Technical details
For ROM hackers and the curious:

- **Object:** `GoldenBalloon` (`0x60`, `GoldenBalloon_Init` `0x02042C34`). `GoldenBalloon_Collect` removes the minimap
  icon, spawns a sparkle (`0x38`), calls `Progress_AddBalloon` and plays `SE_key_01`.
- **Count:** Progress `+0x23`. `Progress_GetBalloons` (`0x0203F974`) returns 47 instead when the game mode
  (`0x020D0C2C`) is 0 and Adventure 2 has been started (`+0x64`), so the first adventure counts as complete.
- **Sources:** `Progress_AddBalloon` is called from `RaceScene_SaveResults` (race win, `Progress_SetBit08`),
  `BalloonChallengeScene_StateResults` (first bronze, `+0x0C`) and `GoldenBalloon_Collect`. Hub balloons are spawned
  by `Taj_StateTalk`, `ShapePuzzle_SetupReward` and `GoldenBalloonReveal`.
- **Respawn:** balloons won but not picked up are tracked in Progress `+0x26` and placed again on the next hub load.
- **Doors:** hub placement types `0xD6`/`0xD7` hold the race (`+0x1C`) and Balloon Touch (`+0x20`) counts; world doors
  `0xAE` + `0xD0` need 1 / 2 / 10 / 16.

## See also
- [Adventure Mode](Adventure_Mode.md), [Timber's Island](Timbers_Island.md)
- [Balloon Touch Challenge](Balloon_Touch_Challenge.md), [Taj's challenges](Taj_Challenges.md)
- [Wish Key](Wish_Key.md), [Amulets](Amulets.md), [Trophies](Trophies.md)
