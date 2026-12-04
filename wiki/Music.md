# Music

The music of Diddy Kong Racing DS was composed by David Wise, who is credited for "Music and Sound Effects". The DS version keeps the original 1997 soundtrack for most places. It adds new themes for the four [DK Island](DK_Island.md) tracks, new themes for several returning courses, and music for the new DS-only scenes such as [Taj's tent](Timbers_Island.md) and the [Wish Races](Wish_Race.md). Every course has three versions of its tune: the race music, a short finish jingle and a replay version. All 126 pieces of music are sequences inside the game's sound archive. Ten of them are never played.

| | |
|---|---|
| Type | Soundtrack |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Composer | David Wise |
| Pieces | 126 sequences: 116 used, 10 unused |
| New courses with new music | Thunder Cove, Meandering Mount, Splashdown Pass, Strangled Shrine |
| Returning courses with new music | Jungle Falls, Snowball Valley, Pirate Lagoon, Treasure Caves, Windmill Plains, Spaceport Alpha |
| Asset IDs | `game/sound_data.sdat` (sequences `TUNE_*`) |

## In the game

### Courses

Each course plays its tune in every mode that uses the course: race, Time Trial, Balloon Touch, Silver Coin and Token Tussle.

| Course | Tune | Notes |
|---|---|---|
| [Ancient Lake](Ancient_Lake.md) | Ancient Lake | |
| [Fossil Canyon](Fossil_Canyon.md) | Fossil Canyon | |
| [Jungle Falls](Jungle_Falls.md) | Jungle Falls | New on DS; the older jungle tune plays over the credits |
| [Hot Top Volcano](Hot_Top_Volcano.md) | Hot Top | |
| [Everfrost Peak](Everfrost_Peak.md) | Everfrost | |
| [Walrus Cove](Walrus_Cove.md) | Walrus Cove | |
| [Snowball Valley](Snowball_Valley.md) | "Ice 04" | New on DS |
| [Frosty Village](Frosty_Village.md) | Frosty Village | |
| [Whale Bay](Whale_Bay.md) | Whale Bay | |
| [Crescent Island](Crescent_Island.md) | Crescent Isle | |
| [Pirate Lagoon](Pirate_Lagoon.md) | "Beach 02" | New on DS |
| [Treasure Caves](Treasure_Caves.md) | "Beach 03" | New on DS |
| [Windmill Plains](Windmill_Plains.md) | Windmill | New on DS |
| [Greenwood Village](Greenwood_Village.md) | Greenwood | |
| [Boulder Canyon](Boulder_Canyon.md) | Boulder | |
| [Haunted Woods](Haunted_Woods.md) | Haunted Woods | |
| [Spacedust Alley](Spacedust_Alley.md) | Space Port | The old Spaceport Alpha tune moved here |
| [Darkmoon Caverns](Darkmoon_Caverns.md) | Dark Moon | |
| [Spaceport Alpha](Spaceport_Alpha.md) | "New Space" | New on DS |
| [Star City](Star_City.md) | Star City | |
| [Thunder Cove](Thunder_Cove.md) | DK Jungle | New on DS |
| [Meandering Mount](Meandering_Mount.md) | DK Jungle 2 | New on DS |
| [Splashdown Pass](Splashdown_Pass.md) | DK Jungle 3 | New on DS |
| [Strangled Shrine](Strangled_Shrine.md) | "Jung 04" | New on DS |

### Everywhere else

| Where | Tune |
|---|---|
| Title and main menu | DKR Intro |
| Multiplayer, Download Play and Wi-Fi menus | Player Select (lite) |
| Character select, track select | Player Select (extended) |
| Results screen | Results |
| Track Editor (Wish Race menu) | Tick Tock |
| [Timber's Island](Timbers_Island.md) | Central. Taj's challenges switch to the Taj theme. |
| Taj's tent | "Indi Tent" |
| World hubs and Future Fun Land, Taj's Wishes Menu | Lobby |
| Battle arenas | Battle, plus Battle End |
| Boss races (Tricky, Bluey, Bubbler, Smokey) | Boss, plus Boss Finish |
| Wizpig races | Wizpig Race, with Wizpig Start and Wizpig Finish jingles |
| Wish Races | Dino / Beach / Ice / Forest "Clouds", one per world, each with finish and replay versions |
| Story intro | FMV01 Story |
| Taj's first appearance | FMV02 Taj Entrance |
| Opening sequence | FMV04 Start Sequence |
| Key found, trophy sign piece | FMV05 Key |
| Amulet pieces, characters unlocked | FMV06 Amulet |
| Wizpig head opening | FMV07 Wiz Yawn |
| Lighthouse launch | Light House |
| Boss talks before and after races | Boss RHM, Boss Info, Boss Lose |
| Golden Balloon won | Balloon Fanfare |
| Losing to Wizpig | Wizpig "U Lose" |
| Wizpig's rocket crash, final party | Wizpig Crash, Final Party, FMV10 Party Scene |
| Credits | Jungle One |

Trivia:

- The cutscene tunes are numbered FMV01 to FMV10, but numbers 08 and 09 do not exist. FMV03 (a Taj talk theme) exists but is never played.
- Smokey's boss cutscenes are wired up differently from the other three bosses. In his "win" scene the music is the one the others use in their "lose" scene, and his "lose" scene uses the pre-race boss tune.

## Differences from the N64 version

- Six returning courses got new themes: Jungle Falls, Snowball Valley, Pirate Lagoon, Treasure Caves, Windmill Plains and Spaceport Alpha. Spacedust Alley now uses the tune that was Spaceport Alpha's, and the old Jungle Falls-style jungle tune survives as the credits music.
- The four DK Island tracks and the DS-only scenes have their own music: Taj's tent, the Wish Races and the Track Editor.

## Technical details

For ROM hackers and the curious:

- **Where the music lives:** all music is in `game/sound_data.sdat`, and [docs/sound.md](../docs/sound.md) has the full sequence, bank and sample tables.
- **How a scene picks its music:**
  - A scene's music comes from its `SceneDef`: `+0x08` main tune, `+0x0C` FINISH, `+0x0E` REPLAY, and `+0x1C` / `+0x1E` for the start and finish jingles in boss scenes.
  - `RootScene_Update` preloads those fields.
  - `Music_Start` / `Music_Request` play only preloaded tunes, plus the hub constant 68 (`TUNE_TAJ_LITE`, `Music_Request(68)` during Taj challenges).
- **Course tunes:** they are `TUNE_<COURSE>_LITE` / `_FINISH` / `_REPLAY`.

  | course | tune numbers | bank |
  |---|---|---|
  | Ancient Lake | 18-20 | 21 |
  | Spacedust Alley (`TUNE_SPACE_PORT_*`) | 51-53 | 32 |
  | Spaceport Alpha (`TUNE_NEW_SPACE*`) | 64-66 | 37 |
  | Thunder Cove (`TUNE_DK_JUNGLE_*`) | 72-74 | 43 (`DK_JUNGLE2` 44, `DK_JUNGLE3` 46) |
  | Pirate Lagoon (`TUNE_BEACH_02`, `TUNE_BEACH02_*`) | 97-99 | 59 |
  | Treasure Caves (`TUNE_BEACH_03*`) | 102-104 | 62 |
  | Windmill Plains (`TUNE_WINDMILL*`) | 117-119 | 63 |
  | Snowball Valley (`TUNE_ICE_04` / `TUNE_ICE_*`) | 120-122 | 64 |
  | Strangled Shrine (`TUNE_JUNG_*`) | 123-125 | 65 |

  Most of the new course themes come late in the list, in banks 43-46 and 59-65, after the original course banks 21-35. That fits their being later additions. Jungle Falls (bank 23) is the exception: its new theme sits among the original banks.
- **Other key tunes:**

  | tune | used for |
  |---|---|
  | `TUNE_CENTRAL_LITE` (67) | central hub `0x7E` |
  | `TUNE_LOBBY` (1) | `0x11`, `0x79`-`0x7D` |
  | `TUNE_INDI_TENT` (6) | `0x7F` |
  | `TUNE_DKR_INTRO` (4) | `0x09` |
  | `TUNE_PLAYER_SELECT_LITE` (2) | `0x0A`-`0x0D`, `0x14` |
  | `TUNE_PLAYER_SELECT_EX` (79) | `0x0E`, `0x12` |
  | `TUNE_RESULTS` (78) | `0x13` |
  | `TUNE_TICK_TOCK` (3) | `0x8A` |
  | `TUNE_JUNGLE_ONE` (10) | credits `0xB7` |
  | `TUNE_BOSS_RHM` (84) | the pre-race cutscenes and `0xA8` |
- **Boss cutscenes:** the boss "WIN" cutscenes `0x9E` / `0xA1` / `0xA4` use `TUNE_BOSS_LOSE` (13) and the "LOSE" ones `0x9F` / `0xA2` / `0xA5` use `TUNE_BOSS_INFO` (12). Smokey's pair is shifted: `0xA7` (WIN) uses `TUNE_BOSS_INFO` and `0xA8` (LOSE) uses `TUNE_BOSS_RHM`.
- **Shared files:** several sequences share one file:
  - the three DK Island REPLAY tunes, and likewise the three DK Island FINISH tunes
  - `TUNE_BEACH_02a` with `TUNE_BEACH_02`
  - `TUNE_WIZPIG_START2` with `TUNE_WIZPIG_START`
- **Credits:** text `0x1392` "MUSIC AND SOUND EFFECTS" / `0x1393` "DAVID WISE".

## Unused and cut content

Ten sequences are never played (details in [docs/sound.md](../docs/sound.md) and [docs/unused.md](../docs/unused.md)):

| # | name | notes |
|---|---|---|
| 0 | `TUNE_BLANK` | A 36-byte empty sequence |
| 8 | `TUNE_BIG_DOOR` | Probably meant for the big world doors |
| 9 | `TUNE_BOSS_TALK` | |
| 14 | `TUNE_CONGA_PARTY2` | Party music |
| 15 | `TUNE_CONGA_1` | Party music |
| 16 | `TUNE_END_SEQUENCE` | An ending theme, possibly a cut part of the finale |
| 83 | `TUNE_DOOR_CLSD` | "Door closed" jingle |
| 88 | `TUNE_FMV03_TAJ_TALK` | The missing cutscene tune between FMV02 and FMV04 |
| 96 | `TUNE_BEACH_02a` | Same data as the Pirate Lagoon theme, slightly quieter |
| 112 | `TUNE_WIZPIG_START2` | Same data as the Wizpig start jingle |

The code also contains an unused "music change" trigger zone (`MusicChangeAction`) that could have switched tunes on entering an area. No level ever creates one. Eleven of the 66 instrument banks are unused as well.

## See also

- [docs/sound.md](../docs/sound.md), [Sound Recorder](Sound_Recorder.md)
- [Differences from N64](Differences_from_N64.md), [Unused content](Unused_content.md)
- [DK Island](DK_Island.md), [Wish Race](Wish_Race.md), [Boss races](Boss_races.md)
