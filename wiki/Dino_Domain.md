# Dino Domain

Dino Domain is the first world of [Adventure Mode](Adventure_Mode.md): a prehistoric land of lakes, canyons, jungle
and a volcano, ruled by the giant triceratops [Tricky](Tricky.md). Its door in the [Timber's Island](Timbers_Island.md)
hub opens with a single balloon, so it is where every adventure starts. Inside are four tracks, Tricky's boss door,
T.T.'s locked wish door and the Dino Domain [Trophy Race](Trophy_Race.md).

| | |
|---|---|
| Type | World (Adventure hub) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Balloons to enter | 1 |
| Tracks | [Ancient Lake](Ancient_Lake.md), [Fossil Canyon](Fossil_Canyon.md), [Jungle Falls](Jungle_Falls.md), [Hot Top Volcano](Hot_Top_Volcano.md) |
| Boss | [Tricky](Tricky.md) (raced in the car) |
| Wish Key | on [Ancient Lake](Ancient_Lake.md) |
| Balloon Touch ranks | Bronze 25, Silver 35, Gold 50 on every track |
| Hub music | The lobby theme shared by all world hubs |
| Asset IDs | hub world `0x0153`, hub objects `0x00ED`, scene `0x79` |

## In the game

### The hub

You enter Dino Domain from Timber's Island through a door that needs just one
[Golden Balloon](Golden_Balloon.md), and the announcer calls out the world's name. The hub is a small area with a
ring of doors; each shows the number of balloons you need:

| Door | Race needs | Balloon Touch needs | Adventure vehicle |
|---|---|---|---|
| [Ancient Lake](Ancient_Lake.md) | 1 | 6 | Car |
| [Fossil Canyon](Fossil_Canyon.md) | 2 | 7 | Car |
| [Jungle Falls](Jungle_Falls.md) | 3 | 8 | Car |
| [Hot Top Volcano](Hot_Top_Volcano.md) | 5 | 10 | Plane |

A door leads to its race until you have beaten Tricky once; after that it also offers the track's
[Balloon Touch Challenge](Balloon_Touch_Challenge.md), and the number on the door changes to the second figure.
Once a challenge is passed the door shows the medal you earned instead.

The other doors are the exit back to Timber's Island, a double door to Tricky, and T.T.'s wish door. The
[Trophy Race](Trophy_Race.md) entrance is also in the hub.

### The boss: Tricky

The boss doors stay shut ("you must have all the balloons from this world") until you have won all four races. Then
you can race [Tricky](Tricky.md) in the car on his own course. Beat him and he sends you off to collect his golden
balloons, which unlocks the four Balloon Touch Challenges. Pass all four and Tricky's door gives you a rematch;
winning that earns a piece of the [Wizpig amulet](Amulets.md) and opens the Trophy Race. Tricky also has a third,
touch-screen challenge. Full details: [Boss races](Boss_races.md).

### Trophy Race

The Dino Domain cup is Ancient Lake, Fossil Canyon, Jungle Falls and Hot Top Volcano, in that order, each in its
default vehicle (so the last race is flown in the plane). The game asks you to "complete all the tasks from this
world" first. See [Trophy Race](Trophy_Race.md).

### Wish door and T.T.

[T.T.](TT.md) is trapped behind a door in this hub ("Help me! WizPig has trapped me behind this door. Find the
hidden key to unlock it."). The key is on [Ancient Lake](Ancient_Lake.md) and only appears in Adventure races.
With it, the door opens onto the [Wish Race](Wish_Race.md): draw a track with the stylus and beat T.T. on it to
free him and win a piece of his [amulet](Amulets.md). Dino Domain's wish race has its own "Dino clouds" music.

### Balloon Touch Challenges

All four Dino Domain challenges have the same, gentlest ranks in the game: 25 balloons for bronze, 35 for silver,
all 50 for gold. Your first bronze on each track wins a Golden Balloon.

### Tips and trivia

- The Dino Domain hub's level file loads a small yellow-and-green dinosaur model that nothing in the game ever
  uses (see [Unused content](Unused_content.md)).
- European names: *Domaine Dino* (French), *Dinoland* (German), *Regno di Dino* (Italian), *Reino de Dino*
  (Spanish).

## Unused and cut content

- **Unused dinosaur model** `0x033C`, listed only by this hub's manifest (details in [docs/unused.md](../docs/unused.md)).
- **A placement with no object**: the hub's object list has one record of type `0x0D`, which no code creates or
  reads.
- The four tracks each had a **reverse Balloon Touch Challenge** that was cut (their level files are missing).
- **Placeholder Japanese name**: the leftover Japanese track-name list gives real names for the twelve tracks of the
  first three worlds, but all three world names are just the filler text "パパパパパ".

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene `0x79`** (`dino_domain.lev`, ARM9 def `0x0208D210`): `+0x08` tune 1 `TUNE_LOBBY`, world `0x0153`, sky
  `0x0465`, placements `0x00ED`. Hub world: 4 segments, 2,487 triangles, 1,426 vertices, 29 textures. Announcer
  `SE_dino_domain` (284, `HubVoice_PlaySceneName`). Name text `0xEF3`. The hub also holds a `TT` (`0xE0`) record,
  three `BillboardProp`s (`0x53`) and seven `0x65`/`0x66` warp-zone pairs.
- **Entrance:** Central Hub door `0xAE`/`0xD0` linked to warp zone row 20 (`0x79`): `+0x1C` = 1.
- **Track doors:** four `0xD6` `HubDoor`s; each one's `0x65` warp zone holds the track-table row (0-3) at `+0x14`.
  `+0x1C` = race balloons, `+0x20` = BTC balloons (`HubDoor_Init`, `HubDoor_SetupBalloonCountDigits`).
  `HubDoor_GetDestinationScene`: track-table column 0 (race) until `Track_GetBossBeatenFlags` reports the first
  boss win, then column 1 (BTC). After the requirement is met the door shows a medal by
  `Progress_GetRankF4`.
- **Other doors:** `0xCF` + `0x63` (row 25) lead to `0x7E` (`central_hub`); the `0xD2` pair (row 27) is the boss
  door; `0x62` + `0xD3` is the wish door: scene `0x8A` (`LEVEL_FE_TRACK_EDITOR`) once progress flags24 bit 1 (the
  key, `BattleKey` `0xA1`) is set and flags25 bit 1 (T.T. freed here, `Progress_HubSceneMask`) is not.
- **Boss:** `Hub_GetBossScene(0x79)` = `0x84` (`boss_tricky.lev`); `BossRace_GetVehicleType` = 0 (car). The boss
  door needs `Hub_GetTracksCompleted` all-races; the rematch needs all four BTC bits as well; first visits go
  through cutscene `0x9D` (`LEVEL_TRICKYBOSS_BEFORERACE`); `0x9E`/`0x9F` are `LEVEL_TRICKYBOSS_WIN`/`_LOSE`. Boss music
  `TUNE_BOSS` (5) / `TUNE_BOSS_FINISH` (107).
- **Trophy Race:** cup 0 in `0x02099878` = scenes `0x15`, `0x16`, `0x17`, `0x18`; entrance `TrophyRaceEntrance`
  `0xE7`; vehicles from `TrophyRace_GetDefaultVehicle`.
- **Wish Race:** scene `0x8B` (`WISH_RACE_DINO_DOMAIN.lev`): `TUNE_DINO_CLOUDS` (17), finish 108, replay 113. Key
  cutscene `0x97` (`LEVEL_DINOKEY`).
- **BTC ranks:** defs `0x29`-`0x2C` `+0x18`/`+0x1A` = 25/35 on all four.
- **EUR:** the exit door pair (`0xCF`, `0x63`) is moved by about 0.8 units and turned slightly, and the Trophy
  Race entrance faces a different angle (`+0x14` -94,618 -> -67,284). The hub world differs in 4 of its 29
  textures; geometry is the same.
- **Japanese name list** (EUR-only text table `0x030F`, see [docs/unused.md](../docs/unused.md)): the three world-name entries
  are all "パパパパパ", the table's usual filler.

## See also

- [Timber's Island](Timbers_Island.md) - [Snowflake Mountain](Snowflake_Mountain.md) - [Tricky](Tricky.md) -
  [Boss races](Boss_races.md) - [Wish Key](Wish_Key.md) - [Trophy Race](Trophy_Race.md)
