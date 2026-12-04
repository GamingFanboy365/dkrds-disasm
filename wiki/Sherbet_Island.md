# Sherbet Island

Sherbet Island is the beach world of [Adventure Mode](Adventure_Mode.md), ruled by [Bubbler](Bubbler.md) the
octopus. Its door on [Timber's Island](Timbers_Island.md) needs ten balloons, so most players get here third, after
[Dino Domain](Dino_Domain.md) and [Snowflake Mountain](Snowflake_Mountain.md). Inside are four seaside tracks (two of
them for the hovercraft only), Bubbler's boss door, T.T.'s locked wish door and the Sherbet Island
[Trophy Race](Trophy_Race.md).

| | |
|---|---|
| Type | World (Adventure hub) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Balloons to enter | 10 |
| Tracks | [Whale Bay](Whale_Bay.md), [Crescent Island](Crescent_Island.md), [Pirate Lagoon](Pirate_Lagoon.md), [Treasure Caves](Treasure_Caves.md) |
| Boss | [Bubbler](Bubbler.md) (raced in the hovercraft) |
| Wish Key | on [Crescent Island](Crescent_Island.md) |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 on every track |
| Hub music | The lobby theme shared by all world hubs |
| Asset IDs | hub world `0x0155`, hub objects `0x031C`, scene `0x7A` |

## In the game

### The hub

The Sherbet Island door on Timber's Island tells you "No Entry!!!" until you hold ten
[Golden Balloons](Golden_Balloon.md). Inside, the hub has water with moving waves, a few palm bushes and four track
doors:

| Door | Race needs | Balloon Touch needs | Adventure vehicle |
|---|---|---|---|
| [Whale Bay](Whale_Bay.md) | 10 | 17 | Hovercraft |
| [Crescent Island](Crescent_Island.md) | 11 | 18 | Car |
| [Pirate Lagoon](Pirate_Lagoon.md) | 13 | 20 | Hovercraft |
| [Treasure Caves](Treasure_Caves.md) | 16 | 22 | Car |

Whale Bay opens as soon as you can enter the world. Each door leads to its race until you have beaten Bubbler once;
after that it leads to the track's [Balloon Touch Challenge](Balloon_Touch_Challenge.md) and shows the second
number. Treasure Caves' 22 is the highest door price in the first three worlds.

The other doors are the exit back to Timber's Island, a double door to Bubbler, and T.T.'s wish door. The
[Trophy Race](Trophy_Race.md) entrance is also in the hub.

### The boss: Bubbler

Win all four Sherbet Island races and Bubbler's doors open. He races you over three laps in the
[Hovercraft](Hovercraft.md) and drops mines behind him. Beat him and he sends you off to collect his golden balloons
"from the Sherbet Island racetracks", which unlocks the four Balloon Touch Challenges. Pass them all for a rematch
("This time I will use my bubbles to stop you!"). Win it ("WELL DONE, SHRIMP!") for a piece of the
[Wizpig amulet](Amulets.md) and the Trophy Race. His Boss Touch Challenge unlocks after that. Full details:
[Boss races](Boss_races.md).

### Trophy Race

The Sherbet Island cup is Whale Bay, Crescent Island, Pirate Lagoon and Treasure Caves, in that order. Each race uses
the track's Adventure vehicle, so it alternates hovercraft, car, hovercraft, car. See [Trophy Race](Trophy_Race.md).

### Wish door and T.T.

[T.T.](TT.md) is trapped behind a door here as well. The [Wish Key](Wish_Key.md) is on
[Crescent Island](Crescent_Island.md) and only appears in Adventure races. With it the door opens onto the
[Wish Race](Wish_Race.md), where you draw your own track and race T.T. for a piece of his [amulet](Amulets.md).
Sherbet Island's wish race has its own beach "clouds" music.

### Balloon Touch Challenges

All four challenges use the ranks the rest of the game uses from here on: 40 balloons for bronze, 45 for silver and
all 50 for gold. Your first bronze on each track wins a Golden Balloon.

### Tips and trivia

- This is the only one of the first three worlds with two hovercraft-only tracks ([Whale Bay](Whale_Bay.md) and
  [Pirate Lagoon](Pirate_Lagoon.md)). The plane cannot be used on any Sherbet Island track except Treasure Caves.
- The cup order is not the order of the game's internal track list, which puts Pirate Lagoon before Crescent
  Island.
- The internal files spell the world "Sherbert" (for example the announcer sound and the wish race).
- European names: *Île Sorbet* (French), *Sherbet Island* (German), *Arcipelago Granita* (Italian),
  *Isla Sorbete* (Spanish).

## Unused and cut content

- **Placeholder Japanese name**: the leftover Japanese name list has only the filler text "パパパパパ" for this world.
- Each track had a cut **reverse Balloon Touch Challenge** (level files missing). The Pirate Lagoon and Treasure Caves
  entries have no main music and borrow Crescent Island's finish and replay tunes.
- **Pirate Lagoon** has a spare, unused copy of its music in the sound archive.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene `0x7A`** (`sherbet_island.lev`, ARM9 def `0x0208D228`): `+0x08` tune 1 `TUNE_LOBBY`, `+0x0C` world
  `0x0155`, `+0x0E` sky `0x0468` (also used by Crescent Island and Treasure Caves), `+0x10` placements `0x031C`.
  Hub world: 4 segments, 1,331 triangles, 913 vertices, 36 textures. Announcer `SE_sherbert_island` (280). Name text
  `0xEF4`.
- **Placements `0x031C`** (53 records): wave simulation (`0x43`), 4 palm `BillboardProp`s (`0x8E`), `TT` (`0xE0`),
  `TrophyRaceEntrance` (`0xE7`), four `0xD7` track doors, the `0xD2` boss pair, `0xCF`/`0x63` exit, `0x62`/`0xD3`
  wish door, seven `0x65`/`0x66` warp-zone pairs, 8 start positions.
- **Entrance:** Central Hub door (`0xAE`/`0xD0`) to track-table row 21 (`0x7A`), `+0x1C` = 10; refusal text
  `0x5A1`.
- **Track doors:** `+0x1C`/`+0x20` = 10/17, 11/18, 13/20, 16/22 (`HubDoor_Init`), rows 8-11 of `0x0209873C`.
  Track index 9 is Crescent Island (scene `0x1F`) and 10 is Pirate Lagoon (scene `0x1E`).
- **Boss:** row 29; `Hub_GetBossScene(0x7A)` = `0x86` (`boss_Bubbler.lev`); hovercraft
  (`BossRace_GetVehicleType`). Cutscenes `0xA3` `LEVEL_BUBBLERBOSS_BEFORERACE`, `0xA4` `_WIN`, `0xA5` `_LOSE`.
  Texts `0x118C`/`0x12CE` (balloons), `0x5B3` (rematch), `0x5B4` (amulet).
- **Wish door:** opens on progress flags24 bit 8 (`BattleKey` `0xA4` on Crescent Island); key cutscene `0x9A`
  `LEVEL_BEACHKEY`. Wish Race scene `0x8C` (`WISH_RACE_SHERBERT_ISLAND.lev`): `TUNE_BEACH_CLOUDS` (69), finish 109,
  replay 114.
- **Trophy Race:** cup 1 in `0x02099878` = scenes `0x1D`, `0x1F`, `0x1E`, `0x20`.
- **BTC ranks:** defs `0x31`-`0x34` `+0x18`/`+0x1A` = 40/45 on all four (the same as every later BTC, `0x35`-`0x3C`).
- **EUR:** placements identical; same geometry, but 8 of the 36 hub textures differ (indices 19, 20, 24, 28, 29,
  31, 33, 34).
- **Japanese name list** (EUR-only text table `0x030F`, see [docs/unused.md](../docs/unused.md)): the three world-name entries
  are all "パパパパパ", the table's usual filler.

## See also

- [Timber's Island](Timbers_Island.md) - [Snowflake Mountain](Snowflake_Mountain.md) - [Bubbler](Bubbler.md) -
  [Boss races](Boss_races.md) - [Wish Key](Wish_Key.md) - [Trophy Race](Trophy_Race.md)
