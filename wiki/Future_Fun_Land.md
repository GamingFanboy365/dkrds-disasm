# Future Fun Land

Future Fun Land is the hidden fifth world of [Adventure Mode](Adventure_Mode.md): a space-age theme park out in space,
far from [Timber's Island](Timbers_Island.md), and the place where [Wizpig](Wizpig.md) makes his last stand. You only get there late in
the game, after beating Wizpig once and winning gold in all four world trophy races. It has four tracks, a
[Trophy Race](Trophy_Race.md) and the door to the final race against Wizpig, but no boss of its own and no
[Wish Key](Wish_Key.md).

| | |
|---|---|
| Type | World (Adventure hub) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| How to get there | Win gold in the four world trophy races and beat Wizpig's first race, then use the lighthouse on Timber's Island |
| Tracks | [Spacedust Alley](Spacedust_Alley.md), [Darkmoon Caverns](Darkmoon_Caverns.md), [Spaceport Alpha](Spaceport_Alpha.md), [Star City](Star_City.md) |
| Boss | none; the final [Wizpig](Wizpig.md) race (in the plane) starts here |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 on every track |
| Hub music | The lobby theme shared by all world hubs |
| Asset IDs | hub world `0x0104`, hub objects `0x04C7`, scene `0x7D` |

## In the game

### Getting there

1. **Wizpig's amulet.** Beat each of the four world bosses ([Tricky](Tricky.md), [Bluey](Bluey.md),
   [Bubbler](Bubbler.md) and [Smokey](Smokey.md)) a second time. Each rematch win gives you a piece of Wizpig's
   [amulet](Amulets.md), and each piece adds to the giant Wizpig head statue on Timber's Island.
2. **Wizpig's first race.** With all four pieces the head's mouth opens. Drive in and beat Wizpig (see
   [Boss races](Boss_races.md)).
3. **Four gold trophies.** Each gold trophy from the Dino Domain, Snowflake Mountain, Sherbet Island and Dragon
   Forest [Trophy Races](Trophy_Race.md) adds a piece to the sign at the lighthouse ("One piece of the signpost
   gained!").
4. **Lift-off.** With all four trophies in and Wizpig beaten, drive up to the lighthouse. It blasts off in a
   cutscene, and the game saves. From then on a warp stands where the lighthouse was: drive into it and you are
   whisked away to Future Fun Land, with the announcer calling out its name.

You can do steps 1-2 and step 3 in any order; the lighthouse only cares that both are done.

### The hub

The hub has four track doors, each showing the balloons you need:

| Door | Race needs | Balloon Touch needs | Adventure vehicle | Other vehicles |
|---|---|---|---|---|
| [Spacedust Alley](Spacedust_Alley.md) | 37 | 42 | Plane | Car, Hovercraft |
| [Darkmoon Caverns](Darkmoon_Caverns.md) | 39 | 43 | Car | Hovercraft |
| [Spaceport Alpha](Spaceport_Alpha.md) | 40 | 44 | Plane | Car, Hovercraft |
| [Star City](Star_City.md) | 41 | 45 | Car | Hovercraft, Plane |

Every race is three laps. Since there is no boss here, the doors switch to the
[Balloon Touch Challenges](Balloon_Touch_Challenge.md) as soon as you have won all four races. The challenges ask
for 40 balloons for bronze, 45 for silver and 50 for gold, and the first bronze on each wins a Golden Balloon.

The hub also has:

- **The exit** back to Timber's Island.
- **The Trophy Race entrance.** The Future Fun Land cup (Spacedust Alley, Darkmoon Caverns, Spaceport Alpha, Star
  City) opens once all four Balloon Touch Challenges are passed.
- **T.T.'s amulet door.** A double door that says "To enter this door, you must first collect all four pieces of
  T.T.'s amulet!". You get those pieces by beating [T.T.](TT.md) in the four [Wish Races](Wish_Race.md).
- **Wizpig's door.** It needs **47** balloons. If you are short, it tells you to finish the Future Fun Land trophy
  and win every balloon. Behind it is the final race, *Wizpig Strikes Back*, flown in the [Plane](Plane.md); a
  cutscene plays before it the first time. See [Boss races](Boss_races.md).

### Tips and trivia

- Future Fun Land has no Wish Key and no wish door: T.T.'s amulet pieces all come from the other four worlds.
- In [Adventure 2](Adventure_2.md) the game treats all four T.T. amulet pieces as already collected.
- European names: *Parc Lunaire* (French), *Übermorgenland* (German), *Futurolandia* (Italian and Spanish).

## Unused and cut content

- The four tracks each had a **reverse Balloon Touch Challenge** that was cut (their level files are missing). See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene `0x7D`** (`future_fun_land.lev`, ARM9 def `0x0208D1C8`): tune 1 `TUNE_LOBBY`, world `0x0104`, sky
  `0x046C`, placements `0x04C7`. Announcer `SE_future_funland` (281); track names `SE_SpaceDustAlley` (81),
  `SE_DarkMoonCaverns` (110), `SE_SpacePortAlpha` (80), `SE_StarCity` (79). Name text `0xEF7`.
- **Amulet and head:** `Progress_CountAmuletPieces` (`0x020403D8`) counts the second-win flags `0x40`/`0x100`/
  `0x400`/`0x1000`; `Progress_GetAmuletCutscene` maps 1-4 pieces to cutscenes `0xAD`-`0xB0`.
  `WizpigHeadStatue_Init` (ov01 `0x020E3A9C`) picks its model from the same four flags; text `0x12A8`, opening
  cutscene `0xB5`. In `HubScene_SetupPlacements` the Central Hub zone for `0x88` goes to `0xB1`
  (`LEVEL_WIZPIG_PRERACE`) until flags20 `0x100` is set. Winning sets flag `0x2000`.
- **Lighthouse:** `LighthouseLaunch` (type `0x84`, ov01 `0x020EB680` / update `0x020EB784`): model `0x717` or
  `0x719`-`0x71C` by the gold-trophy bits `0x8`/`0x800`/`0x80`/`0x8000` of Progress `+0x00`; active with all four,
  flag `0x2000` set and `0x8000` clear; contact sets `0x8000`, autosaves and plays `0x9C`
  (`LEVEL_LIGHTHOUSE_LAUNCH`, `TUNE_LIGHT_HOUSE` 94). `HubScene_Ctor` then spawns `FutureFunLandWarp` (`0x10C`):
  its update puts the racer on autopilot, plays `SE_teleport` (209, `0xD1`) and after 30 frames calls
  `HubVoice_PlaySceneName(0x7D)` and `Progress_SetCurrentHub(0x7D)`, which marks the hub as visited (this also
  unlocks its tracks on the single-player track select).
- **Track doors:** `+0x1C`/`+0x20` = 37/42, 39/43, 40/44, 41/45. `HubDoor_GetDestinationScene`: in `0x7D` the
  door switches to column 1 (BTC) when `Hub_GetTracksCompleted` reports all four race bits (Progress `+0x08`).
- **Vehicles** (`0x0208CF7C`, default/mask): entries 16-19 = 2/7, 0/3, 2/7, 0/7.
- **Trophy Race:** cup 4: scenes `0x25`-`0x28`. `Progress_IsWorldUnlocked(4)` needs bits 16-19 of `+0x0C` (all
  four BTC balloons); text `0x5A2` otherwise.
- **T.T. amulet door:** type `0xD1`, text `0x1372`, models `0x4DB`-`0x4DD` by `Progress_CountFlags25` (which
  returns 4 once Adventure 2 has started). It has no warp of its own.
- **Wizpig door:** `0x29` + `0xD4` (row 32), `+0x25C` = `0x2F` (47 balloons), text `0x14E1`. Destination: `0xB2`
  (`LEVEL_WIZPIG2_PRERACE`) until flags20 `0x200` is set, then `0x89` (`boss_Wizpig2.lev`,
  `BossRace_GetVehicleType` = 2). The same door type in the Central Hub leads to `0x88`. No trophy check was found
  in `HubDoor_GetDestinationScene`; the requirement in the code is the balloon count.
- **BTC ranks:** defs `0x39`-`0x3C`, 40/45.

## See also

- [Timber's Island](Timbers_Island.md) - [Dragon Forest](Dragon_Forest.md) - [Wizpig](Wizpig.md) -
  [Boss races](Boss_races.md) - [Amulets](Amulets.md) - [Trophy Race](Trophy_Race.md) - [Story](Story.md)
