# Dragon Forest

Dragon Forest is the fourth and last regular world of [Adventure Mode](Adventure_Mode.md): a land of green fields,
old villages, a river canyon and a haunted wood, ruled by the dragon [Smokey](Smokey.md). Its door on
[Timber's Island](Timbers_Island.md) needs 16 [Golden Balloons](Golden_Balloon.md), the most of the four world doors.
Inside are four tracks, Smokey's boss door, T.T.'s wish door and the Dragon Forest [Trophy Race](Trophy_Race.md).

| | |
|---|---|
| Type | World (Adventure hub) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Balloons to enter | 16 |
| Tracks | [Windmill Plains](Windmill_Plains.md), [Greenwood Village](Greenwood_Village.md), [Boulder Canyon](Boulder_Canyon.md), [Haunted Woods](Haunted_Woods.md) |
| Boss | [Smokey](Smokey.md) (raced in the plane) |
| Wish Key | on [Boulder Canyon](Boulder_Canyon.md) |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 on every track |
| Hub music | The lobby theme shared by all world hubs |
| Asset IDs | hub world `0x0324`, hub objects `0x04CE`, scene `0x7C` |

## In the game

### The hub

You enter from Timber's Island through the big door that needs 16 balloons, and the announcer calls out
"Dragon Forest". The hub has a ring of doors, each showing the balloons you need:

| Door | Race needs | Balloon Touch needs | Adventure vehicle | Other vehicles |
|---|---|---|---|---|
| [Windmill Plains](Windmill_Plains.md) | 16 | 23 | Plane | Car, Hovercraft |
| [Greenwood Village](Greenwood_Village.md) | 17 | 24 | Car | Hovercraft |
| [Boulder Canyon](Boulder_Canyon.md) | 20 | 30 | Hovercraft | none |
| [Haunted Woods](Haunted_Woods.md) | 22 | 35 | Car | Hovercraft |

Every race is three laps. Each door leads to its race until you beat Smokey the first time; after that it leads to
the track's [Balloon Touch Challenge](Balloon_Touch_Challenge.md) and the number on the door changes to the second
figure. Once Smokey has been beaten twice, a door opens a small menu instead, so you can replay either one.

The other doors are the exit back to Timber's Island, Smokey's double door and T.T.'s wish door. The
[Trophy Race](Trophy_Race.md) entrance is in the hub too, and once you free T.T. he walks around here.

### The boss: Smokey

Smokey's door stays shut until you have won all four Dragon Forest races. Then you race [Smokey](Smokey.md) in the
plane; the first time, a short cutscene plays before the race. Beat him and the four Balloon Touch Challenges open.
Win a Golden Balloon in all four and Smokey's door gives you a rematch ("Go and finish all challenges..." is
what it tells you until then). Winning the rematch earns a piece of
[Wizpig's amulet](Amulets.md) and opens the Trophy Race. See [Boss races](Boss_races.md).

### Balloon Touch Challenges

All four Dragon Forest challenges ask for 40 balloons for bronze, 45 for silver and all 50 for gold, the same as
Future Fun Land and tougher than the first three worlds. Your first bronze on each track wins a Golden Balloon.

### Trophy Race

The Dragon Forest cup is Windmill Plains, Greenwood Village, Boulder Canyon and Haunted Woods, in that order, each
in its default vehicle (plane, car, hovercraft, car). It opens once Smokey has been beaten twice. A gold trophy
here is one of the four pieces you need to reach [Future Fun Land](Future_Fun_Land.md).

### Wish door and T.T.

[T.T.](TT.md) is locked behind a door in this hub. The key is hidden on [Boulder Canyon](Boulder_Canyon.md) and
only appears in Adventure races. With it, the door takes you into the [Wish Race](Wish_Race.md): draw your own
track with the stylus, then beat T.T. on it to free him and win a piece of his [amulet](Amulets.md). Dragon
Forest's wish race has its own "forest clouds" music.

### Tips and trivia

- Smokey and the final Wizpig race are the two boss races flown in the plane.
- In Adventure, Dragon Forest asks for all three vehicles: the plane on Windmill Plains, the car on Greenwood
  Village and Haunted Woods, and the hovercraft on Boulder Canyon.
- European names: *Forêt des Dragons* (French), *Drachenwald* (German), *Foresta del Drago* (Italian), *Bosque del
  Dragón* (Spanish).

## Unused and cut content

- The four tracks each had a **reverse Balloon Touch Challenge** that was cut (their level files are missing). See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene `0x7C`** (`dragon_forest.lev`, ARM9 def `0x0208D240`): tune 1 `TUNE_LOBBY`, world `0x0324`, sky
  `0x0468`, placements `0x04CE`. Announcer `SE_dragon_forest` (282, `HubVoice_PlaySceneName`); track names
  `SE_WindMillPlains` (115), `SE_GreenWoodVillage` (97), `SE_BoulderCanyon` (112), `SE_HauntedWoods` (96). Name
  text `0xEF6`. The hub holds a `TT` (`0xE0`) and a `TrophyRaceEntrance` (`0xE7`).
- **Entrance:** Central Hub door `0xAE`/`0xD0`, warp-zone row 23: `+0x1C` = 16.
- **Track doors:** `HubDoor` types `0xD6`/`0xD7`, `+0x1C` race and `+0x20` BTC balloons: 16/23, 17/24, 20/30,
  22/35. `HubDoor_GetDestinationScene`: column 0 (race) until `Track_GetBossBeatenFlags` shows the first Smokey
  win (flag `0x800`), column 1 (BTC) after it, scene 0 (`RaceDoorMenu`, which forces the default vehicle via
  `RaceDoorMenu_StartSelected`) after the second win (flag `0x1000`).
- **Vehicles:** `Track_IsVehicleAllowed` (`0x02041224`) and `Track_GetDefaultVehicle` (`0x02041240`) read the
  2-byte table `0x0208CF7C` (byte 0 default, byte 1 mask): entries 12-15 = 2/7, 0/3, 1/2, 0/3.
- **Other doors:** exit `0xCF` + `0x63` (row 25) to `0x7E`; boss `0xD2` pair (row 30) to `0x87`
  (`boss_Smokey.lev`, `BossRace_GetVehicleType` = 2, plane); first visit via cutscene `0xA6`
  (`LEVEL_SMOKEYBOSS_BEFORERACE`), results `0xA7`/`0xA8`. Boss door texts `0x5A4` (needs all races) and `0x132E`
  (rematch needs all challenges). Wish door `0x62` + `0xD3`: key bit 2 in flags24 (`BattleKey` `0xA2` on Boulder
  Canyon), to scene `0x8A` (`LEVEL_FE_TRACK_EDITOR`) until flags25 has this world's bit.
- **Wish Race:** scene `0x8E` (`WISH_RACE_DRAGON_FOREST.lev`): `TUNE_FOREST_CLOUDS` (71), finish 111, replay 116.
  Key cutscene `0x98` (`LEVEL_DRAGONKEY`).
- **BTC ranks:** defs `0x35`-`0x38` `+0x18`/`+0x1A` = 40/45 (gold is fixed at 50 in
  `BalloonChallengeScene_StateResults`, ov00 `0x020F0F9C`, which also gives the Golden Balloon in Adventure modes
  only).
- **Trophy Race:** cup 3 (`TrophyRace_CupFromHub(0x7C)`): scenes `0x23`, `0x22`, `0x21`, `0x24`. The entrance
  checks flag `0x1000` (`Progress_IsWorldUnlocked`); gold is nibble 3 of Progress `+0x00` (bit `0x8000`), which
  `LighthouseLaunch` counts.
- **CPU speed:** among scenes `0x21`-`0x28` and `0xC0`-`0xC3`, `Racer_GetTrackSpeedScale` has non-default values
  only for Windmill Plains, Greenwood Village and Haunted Woods (see the track pages).

## See also

- [Timber's Island](Timbers_Island.md) - [Sherbet Island](Sherbet_Island.md) - [Future Fun Land](Future_Fun_Land.md)
  - [Smokey](Smokey.md) - [Boss races](Boss_races.md) - [Wish Key](Wish_Key.md) - [Trophy Race](Trophy_Race.md)
