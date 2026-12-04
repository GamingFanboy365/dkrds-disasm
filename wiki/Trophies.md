# Trophies

Trophies are the prizes of the [Trophy Race](Trophy_Race.md), the four-race cup at the end of each world. Finish the
cup first and you take home a gold trophy; second and third place get silver and bronze, and anyone else still gets a
small trophy for finishing. In [Adventure Mode](Adventure_Mode.md) the gold trophies of the first four worlds complete
the signpost that sends you to [Future Fun Land](Future_Fun_Land.md), and your best trophy for each world is shown
above its Trophy Race entrance.

| | |
|---|---|
| Type | Reward |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Kinds | gold, silver, bronze, plus a finisher's trophy |
| Cups | [Dino Domain](Dino_Domain.md), [Snowflake Mountain](Snowflake_Mountain.md), [Sherbet Island](Sherbet_Island.md), [Dragon Forest](Dragon_Forest.md), [Future Fun Land](Future_Fun_Land.md), [DK Island](DK_Island.md) |
| Saved for | the five Adventure worlds |
| Asset IDs | models `0x685` gold, `0x686` silver, `0x684` bronze, `0x687` finisher; objects `0xE7`, `0x10B`, `0x142` |

## In the game

### Winning a trophy
- Each cup is the world's four tracks raced back to back for points. The full rules and points table are on the
  [Trophy Race](Trophy_Race.md) page.
- Rank after the last race decides the trophy:

  | Final place | Trophy | Message |
  |---|---|---|
  | 1st | gold | "You won the trophy race!" |
  | 2nd | silver | "You were runner-up in the trophy race!" |
  | 3rd | bronze | "You placed third in the trophy race!" |
  | lower | finisher's trophy | "You completed the trophy race." |

- The results screen shows your trophy spinning. Only a better trophy replaces the one you have.

### Opening a cup in Adventure
- Each world hub has a Trophy Race entrance. Until the world is done it says: "To enter the Trophy Race, You must
  complete all the tasks from this world. Keep racing."
- For the first four worlds that means beating the guardian twice. In Future Fun Land you need all four Balloon Touch
  Challenges.
- With a gold already in hand, the entrance just says "Congratulations, you have won the gold trophy in this world!"
- The entrance shows your best trophy for that world on a stand with the world's own base.

### The cups

| Cup | Tracks |
|---|---|
| Dino Domain | [Ancient Lake](Ancient_Lake.md), [Fossil Canyon](Fossil_Canyon.md), [Jungle Falls](Jungle_Falls.md), [Hot Top Volcano](Hot_Top_Volcano.md) |
| Snowflake Mountain | [Everfrost Peak](Everfrost_Peak.md), [Walrus Cove](Walrus_Cove.md), [Snowball Valley](Snowball_Valley.md), [Frosty Village](Frosty_Village.md) |
| Sherbet Island | [Whale Bay](Whale_Bay.md), [Crescent Island](Crescent_Island.md), [Pirate Lagoon](Pirate_Lagoon.md), [Treasure Caves](Treasure_Caves.md) |
| Dragon Forest | [Windmill Plains](Windmill_Plains.md), [Greenwood Village](Greenwood_Village.md), [Boulder Canyon](Boulder_Canyon.md), [Haunted Woods](Haunted_Woods.md) |
| Future Fun Land | [Spacedust Alley](Spacedust_Alley.md), [Darkmoon Caverns](Darkmoon_Caverns.md), [Spaceport Alpha](Spaceport_Alpha.md), [Star City](Star_City.md) |
| DK Island | [Thunder Cove](Thunder_Cove.md), [Meandering Mount](Meandering_Mount.md), [Splashdown Pass](Splashdown_Pass.md), [Strangled Shrine](Strangled_Shrine.md) |

The DK Island cup is only raced from the track select menu, once its four tracks have been bought.

### The signpost
Each gold from Dino Domain, Snowflake Mountain, Sherbet Island and Dragon Forest adds a piece to the signpost by the
lighthouse ("One piece of the signpost gained! Three pieces remain!!"). With all four: "The signpost is complete! Come
to the sign after defeating Wizpig. Who knows where you will end up!" That trip takes you to
[Future Fun Land](Future_Fun_Land.md).

## Differences from the N64 version
- The DK Island cup is new.

## Technical details
For ROM hackers and the curious:

- **Grades:** Progress `+0x00`, one nibble per world (0 Dino Domain, 1 Sherbet Island, 2 Snowflake Mountain, 3 Dragon
  Forest, 4 Future Fun Land): `8` gold, `4` silver, `2` bronze, `1` finished. `ResultsScene_UpdateTrophyProgress`
  writes the grade with `Progress_SetNibble00` only when it is better. Texts `0x0F13`-`0x0F16`.
- **Cups:** table `0x02099878`, six cups of four tracks; cup 5 (DK Island) is used when no world hub is selected.
- **Entrance:** `TrophyRaceEntrance` (`0xE7`, placed in the five world hubs) checks `Progress_IsWorldUnlocked`; texts
  `0x0E8F`, `0x05A2`, `0x12A5`. `TrophyRaceEntrance_SpawnTrophy` spawns a `TrophyDisplay` (`0x10B`) with model
  `0x684`-`0x687` by grade and base `0x67F`-`0x683` by world.
- **Results:** `ResultsTrophy` (`0x142`) is the spinning trophy on the results screen.
- **Signpost:** texts `0x1355`-`0x1358`, cutscenes `0xBC`-`0xBF`; `LighthouseLaunch` checks gold in all four first
  nibbles.

## See also
- [Trophy Race](Trophy_Race.md)
- [Adventure Mode](Adventure_Mode.md), [Future Fun Land](Future_Fun_Land.md)
- [Golden Balloon](Golden_Balloon.md), [Amulets](Amulets.md)
