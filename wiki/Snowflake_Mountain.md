# Snowflake Mountain

Snowflake Mountain is the snowy world of [Adventure Mode](Adventure_Mode.md), home of [Bluey](Bluey.md) the walrus.
Its door in the [Timber's Island](Timbers_Island.md) hub needs only two balloons, so it is usually the second world
you visit. Inside are four winter tracks, Bluey's boss door, T.T.'s locked wish door and the Snowflake Mountain
[Trophy Race](Trophy_Race.md).

| | |
|---|---|
| Type | World (Adventure hub) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Balloons to enter | 2 |
| Tracks | [Everfrost Peak](Everfrost_Peak.md), [Walrus Cove](Walrus_Cove.md), [Snowball Valley](Snowball_Valley.md), [Frosty Village](Frosty_Village.md) |
| Boss | [Bluey](Bluey.md) (raced in the hovercraft) |
| Wish Key | on [Snowball Valley](Snowball_Valley.md) |
| Balloon Touch ranks | Bronze 35, Silver 40, Gold 50 (Frosty Village: bronze 28) |
| Hub music | The lobby theme shared by all world hubs |
| Asset IDs | hub world `0x0353`, hub objects `0x00F0`, scene `0x7B` |

## In the game

### The hub

The Snowflake Mountain door on Timber's Island opens with two [Golden Balloons](Golden_Balloon.md); step through
and the announcer calls out the world's name. The hub has eight trees you can bump to shake, and four track doors:

| Door | Race needs | Balloon Touch needs | Adventure vehicle |
|---|---|---|---|
| [Everfrost Peak](Everfrost_Peak.md) | 2 | 10 | Plane |
| [Walrus Cove](Walrus_Cove.md) | 3 | 11 | Car |
| [Snowball Valley](Snowball_Valley.md) | 6 | 14 | Car |
| [Frosty Village](Frosty_Village.md) | 9 | 16 | Car |

Because Everfrost Peak only needs two balloons, you can fly it as soon as the world opens. A door leads to its race
until you have beaten Bluey once; after that it leads to the track's
[Balloon Touch Challenge](Balloon_Touch_Challenge.md), and the number on the door changes to the second figure.
Once a challenge is passed the door shows the medal you earned.

The other doors are the exit back to Timber's Island, a double door to Bluey, and T.T.'s wish door. The
[Trophy Race](Trophy_Race.md) entrance is also here.

### The boss: Bluey

Bluey's doors stay shut until you have won all four Snowflake Mountain races. His race is a one-lap downhill dash in
the [Hovercraft](Hovercraft.md), with giant snowballs rolling down at you. Win and he sends you to collect his golden
balloons "from around the Snowflake Mountain racetracks", which unlocks the four Balloon Touch Challenges. Pass all
four for a rematch; winning it earns a piece of the [Wizpig amulet](Amulets.md) and opens the Trophy Race. After
that his door also offers the Boss Touch Challenge. Full details: [Boss races](Boss_races.md).

### Trophy Race

The Snowflake Mountain cup is Everfrost Peak, Walrus Cove, Snowball Valley and Frosty Village, in that order. Each
race uses the track's Adventure vehicle, so the cup opens with a plane race. See [Trophy Race](Trophy_Race.md).

### Wish door and T.T.

[T.T.](TT.md) is shut behind a door in this hub too. The [Wish Key](Wish_Key.md) that opens it is on
[Snowball Valley](Snowball_Valley.md) and only appears in Adventure races. Behind the door is the
[Wish Race](Wish_Race.md): draw your own course and beat T.T. on it to win a piece of his [amulet](Amulets.md). The
Snowflake Mountain wish race has its own icy "clouds" music.

### Balloon Touch Challenges

Snowflake Mountain asks for more than Dino Domain: 35 balloons for bronze and 40 for silver, with gold at all 50.
The exception is [Frosty Village](Frosty_Village.md), the last track, where bronze needs only 28. Your first bronze
on each track wins a Golden Balloon.

### Tips and trivia

- The ranks here sit between Dino Domain (25/35) and the later worlds, which all use 40/45.
- European names: *Montagne Flocon* (French), *Schneeberg* (German), *Monte Fioccodineve* (Italian),
  *Montaña Copo de Nieve* (Spanish).

## Unused and cut content

- **Placeholder Japanese name**: like the other two early worlds, the leftover Japanese name list has only the
  filler text "パパパパパ" for Snowflake Mountain.
- Each of the four tracks had a cut **reverse Balloon Touch Challenge**; the level files are missing. The one for
  Snowball Valley even names Everfrost Peak's music.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene `0x7B`** (`snowflake_mountain.lev`, ARM9 def `0x0208D1B0`): `+0x08` tune 1 `TUNE_LOBBY`, `+0x0C` world
  `0x0353`, `+0x0E` sky `0x046B`, `+0x10` placements `0x00F0`. Unlike the other hub defs, `+0x14` is a pointer,
  `0x020985CC`, the same address as Everfrost Peak's fog settings (so probably hub fog; not traced further). Hub
  world: 4 segments, 1,845 triangles, 1,071 vertices, 31 textures. Announcer `SE_snowflake_mountain` (279). Name
  text `0xEF5`.
- **Placements `0x00F0`** (59 records): 8 `ShakeTree` (`0xB0`), `TT` (`0xE0`), `TrophyRaceEntrance` (`0xE7`),
  four `0xD7` track doors, the `0xD2` boss pair, `0xCF`/`0x63` exit, `0x62`/`0xD3` wish door, seven `0x65`/`0x66`
  warp-zone pairs, 8 start positions.
- **Entrance:** Central Hub door (`0xAE`/`0xD0`) to track-table row 22 (`0x7B`), `+0x1C` = 2.
- **Track doors:** `+0x1C`/`+0x20` = 2/10, 3/11, 6/14, 9/16 (`HubDoor_Init`); rows 4-7 of `0x0209873C`;
  destination chosen by `HubDoor_GetDestinationScene` (race until the boss is first beaten, then BTC).
- **Boss:** row 28; `Hub_GetBossScene(0x7B)` = `0x85` (`boss_wally.lev`, the walrus's internal name is "Wally");
  `BossRace_GetVehicleType` = 1 (hovercraft). Cutscenes `0xA0` `LEVEL_WALLYBOSS_BEFORERACE`, `0xA1` `_WIN`, `0xA2`
  `_LOSE`. Texts `0x5B0` and `0x1191` send you after his balloons.
- **Wish door:** opens on progress flags24 bit 4 (`BattleKey` `0xA3`, on Snowball Valley); key cutscene `0x99`
  `LEVEL_ICEKEY`. Wish Race scene `0x8D` (`WISH_RACE_SNOWFLAKE_MOUNTAIN.lev`): `TUNE_ICE_CLOUDS` (70), finish 110,
  replay 115.
- **Trophy Race:** cup 2 in `0x02099878` = scenes `0x19`, `0x1A`, `0x1B`, `0x1C`.
- **BTC ranks:** defs `0x2D`-`0x30` `+0x18`/`+0x1A` = 35/40, 35/40, 35/40, 28/40.
- **EUR:** placements identical; the hub world has the same geometry but 4 of its 31 textures differ (indices 13,
  16, 17, 28).
- **Japanese name list** (EUR-only text table `0x030F`, see [docs/unused.md](../docs/unused.md)): the three world-name entries
  are all "パパパパパ", the table's usual filler.

## See also

- [Timber's Island](Timbers_Island.md) - [Dino Domain](Dino_Domain.md) - [Sherbet Island](Sherbet_Island.md) -
  [Bluey](Bluey.md) - [Boss races](Boss_races.md) - [Trophy Race](Trophy_Race.md)
