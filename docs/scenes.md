# Scene table

Every screen of the game -- menus, races, hubs, boss races, cutscenes --
is a *scene*: a global C++ object constructed at boot by a static
initializer. Generated from the disassembly by `tools/scenes.py`
(also writes `config/<ver>/scenes.json`).

## How it works (USA addresses; EUR in parentheses)

```
Scene_Ctor(Scene *this, const SceneDef *def)      0x020417D4 (0x02041C8C)
    this->vtable = base vtable; this->prev = this->next = NULL;
    this->def = def;                               // +0x0C
    SceneList_Register(this);                      // list head at 0x020D2464

Scene_Find(u32 id)                                 0x02041824 (0x02041CDC)
    for (s = list.head; s; s = s->next) if (s->def->id == id) return s;
    return NULL;
```

Subclasses (race, hub, cutscene, menu, ...) call `Scene_Ctor` and then
install their own vtable; `TrackSelectScene_Ctor` and `ResultsScene_Ctor`
in overlay 2 are thin wrappers that forward `def`. The static
initializers live in the ARM9 binary for scenes defined there and in each
overlay's `.sinit` for scenes defined in overlays, so a scene only exists
while its overlay is loaded:

| defined in | scenes |
|---|---|
| ARM9 | races `0x15`-`0x28`, `0x3D`-`0x50`, hubs `0x79`-`0x7F`, bosses `0x84`-`0x89`, Wish Races `0x8B`-`0x8E`, DK Island `0xC0`-`0xC3`, `0xC8`-`0xCB`, `0x01` |
| ov00 | Balloon Touch Challenges `0x29`-`0x3C`, races `0x51`-`0x64`, reverse BTC `0x65`-`0x78`, battles `0x80`-`0x83`, DK Island `0xC4`-`0xC7` |
| ov02 | front end `0x09`-`0x0D`, `0x12`-`0x14`, track editor `0x8A`, ESRB `0xCC` |
| ov04 | cutscenes `0x90`-`0xBF`, unlock scenes `0xCD`-`0xD0` |
| ov07 | character select `0x0E`, wishes `0x11` |

Which class runs each scene (race, hub, boss, cutscene, menu ...) and
which overlay holds it is listed in [`engine.md`](engine.md#startup-and-interrupts).

### `SceneDef` layout

Common header:

| offset | type | meaning |
|---|---|---|
| 0x00 | u32 | scene ID (the value stored to switch scenes) |
| 0x04 | char * | level manifest in `game/` (opened case-insensitively; scene `0xB7` names `LEVEL_credits.lev` while the file is `LEVEL_CREDITS.lev`) |

The rest depends on the class. Observed so far:

- **Cutscenes (ov04)**: `+0x08` the music sequence (`TUNE_*` number, see
  `docs/sound.md`), `+0x0C`/`+0x10` zero. The definition is 0x14 bytes;
  what follows it in memory is the next class's vtable, not part of the
  definition. Each cutscene scene object's vtable slot 0 is a creator
  (`Cut<Name>_Create`, e.g. `CutIntro_Create` `0x020E3CBC`) that
  allocates the running scene, calls `CutsceneScene` (base) and installs
  the cutscene's own class; all 52 cutscene scenes have their own class
  (`config/usa/names_ov04.txt`).
- **Front-end scenes (ov02/ov07)**: `+0x08` a small number, later words
  point to data in the overlay; some (`0x0B`, `0x0D`, `0x14`) chain to a
  second scene ID + level (e.g. `0x0D` Wi-Fi menu -> `0x0A` lobby).
- **ARM9 races** (36 bytes): `+0x08`, `+0x0C`, `+0x0E` the LITE / FINISH /
  REPLAY music sequences (e.g. 18, 19, 20 for Ancient Lake), `+0x10` u16 = the track's world
  geometry asset (type `0x9A` in `assets.bin`, `0x0216` for Ancient Lake),
  `+0x12` u16 and `+0x14` another u16 pair, `+0x1A`/`+0x1C`/`+0x1E` three
  T.T. ghost assets (car, plane, hovercraft; see "Ghost records" in `docs/formats.md`), `+0x20` a pointer shared by related scenes. `0x15`-`0x28` and
  `0x3D`-`0x50` share the first six words and differ at `+0x18`/`+0x1C`
  (`0x15`: `0x10C8000B 0x13BD13BE`; `0x3D`: `0x0000000B 0`), i.e. the same
  track in two modes.
- **Balloon Touch Challenge (ov00)**: 0x20 bytes. `+0x08` the main music
  sequence, `+0x0C` u16 world geometry asset and `+0x0E` u16 sky-dome
  model (both passed to `LevelWorld_Ctor`), `+0x10` the placement list
  (`0x01DB` for Ancient Lake), `+0x14` fog settings (`Fog_Apply`, 0 =
  none), `+0x18` two u16 values that rise by world,
  `+0x1C`/`+0x1E` the FINISH / REPLAY sequences. The definitions sit next
  to each other in memory, so `+0x24` of one is just the level-name field
  of the next (for Ancient Lake that happens to be
  `reverse_btc_ancient_lake.lev`); the forward and reverse challenges are
  linked only through the track table (column `+0x10`, below).
- **Scene `0x01`** has no level: a boot/root scene with a callback at
  `0x02047E31`.

## Unused scene IDs and missing files

- IDs `0x00`, `0x02`-`0x08`, `0x0F`, `0x10` and `0x8F` are not defined
  (switching to them finds no scene). `Game_GetBootScene` (`0x0203ED40`)
  still returns `0x07` when the word at `0x027FFC20` is non-zero (it
  otherwise boots into `0x0A` as a Download Play child or `0xCC`, the
  ESRB screen); the game never sets that word.
- **Scenes `0x65`-`0x78` are fully defined "reverse" Balloon Touch
  Challenges for all 20 N64 tracks, but none of their
  `reverse_btc_*.lev` manifests exist** in `game/`. The track table even
  has a column for them. The mode was cut and its
  level files were dropped, while the code and scene definitions shipped
  in both USA and EUR.
- No scene uses these level files: `ALL_TRACKS_1`, `ALL_TRACKS_2`,
  `ARTUROTESTLEVEL`, `BENTESTLEVEL`, `LEVEL_DEBUG_MENU`,
  `LEVEL_DL_MINIGAMES`, `LEVEL_DWC_TEST`, `LEVEL_INTRO_PART2`,
  `LEVEL_MB_TEST`, `LEVEL_STORY_PART2`, `LEVEL_STORY_PART3`,
  `LEVEL_TEXT_MENU`, `ROBTESTLEVEL`, `SFXTESTLEVEL`, `TREVTESTLEVEL`,
  `wish_race_test` (`ALWAYS_LOADED.lev` is opened directly by the engine).

## Full table (USA; EUR has the same IDs, levels and modules)

<!-- scenes:start -->
| id | level | defined in | def | file exists |
|---|---|---|---|---|
| `0x01` | - | arm9 | `0x02099940` |  |
| `0x09` | `Front_end_car.lev` | ov02 | `0x02100CA4` | yes |
| `0x0A` | `LEVEL_FE_MPLOBBY.lev` | ov02 | `0x02100380` | yes |
| `0x0B` | `LEVEL_FE_1CART.lev` | ov02 | `0x02100398` | yes |
| `0x0C` | `LEVEL_FE_1CART_WISH.lev` | ov02 | `0x021003A4` | yes |
| `0x0D` | `LEVEL_FE_WIFI.lev` | ov02 | `0x02100374` | yes |
| `0x0E` | `Character_Select.lev` | ov07 | `0x02108E04` | yes |
| `0x11` | `LEVEL_FE_WISHES.lev` | ov07 | `0x02108D44` | yes |
| `0x12` | `LEVEL_TRACK_SELECT.lev` | ov02 | `0x020FF48C` | yes |
| `0x13` | `LEVEL_RESULTS.lev` | ov02 | `0x020FFBE4` | yes |
| `0x14` | `LEVEL_FE_MP_TRACK_SELECT.lev` | ov02 | `0x02100368` | yes |
| `0x15` | `forward_ancient_lake.lev` | arm9 | `0x0208D39C` | yes |
| `0x16` | `forward_fossil_canyon.lev` | arm9 | `0x0208D3C0` | yes |
| `0x17` | `forward_jungle_falls.lev` | arm9 | `0x0208D408` | yes |
| `0x18` | `forward_hot_top_volcano.lev` | arm9 | `0x0208D450` | yes |
| `0x19` | `forward_everfrost_peak.lev` | arm9 | `0x0208D498` | yes |
| `0x1A` | `forward_walrus_cove.lev` | arm9 | `0x0208D4E0` | yes |
| `0x1B` | `forward_snowball_valley.lev` | arm9 | `0x0208D528` | yes |
| `0x1C` | `forward_frosty_village.lev` | arm9 | `0x0208D54C` | yes |
| `0x1D` | `forward_whale_bay.lev` | arm9 | `0x0208D594` | yes |
| `0x1E` | `forward_pirate_lagoon.lev` | arm9 | `0x0208D600` | yes |
| `0x1F` | `forward_crescent_island.lev` | arm9 | `0x0208D648` | yes |
| `0x20` | `forward_treasure_caves.lev` | arm9 | `0x0208D690` | yes |
| `0x21` | `forward_boulder_canyon.lev` | arm9 | `0x0208D6FC` | yes |
| `0x22` | `forward_greenwood_village.lev` | arm9 | `0x0208D744` | yes |
| `0x23` | `forward_windmill_plains.lev` | arm9 | `0x0208D7B0` | yes |
| `0x24` | `forward_haunted_woods.lev` | arm9 | `0x0208D7F8` | yes |
| `0x25` | `forward_space_dust_alley.lev` | arm9 | `0x0208D81C` | yes |
| `0x26` | `forward_darkmoon_caverns.lev` | arm9 | `0x0208D864` | yes |
| `0x27` | `forward_spaceport_alpha.lev` | arm9 | `0x0208D888` | yes |
| `0x28` | `forward_star_city.lev` | arm9 | `0x0208D8AC` | yes |
| `0x29` | `btc_ancient_lake.lev` | ov00 | `0x020F6E78` | yes |
| `0x2A` | `btc_fossil_canyon.lev` | ov00 | `0x020F6EF8` | yes |
| `0x2B` | `btc_jungle_falls.lev` | ov00 | `0x020F6F18` | yes |
| `0x2C` | `btc_hot_top_volcano.lev` | ov00 | `0x020F6F58` | yes |
| `0x2D` | `btc_everfrost_peak.lev` | ov00 | `0x020F6F78` | yes |
| `0x2E` | `btc_walrus_cove.lev` | ov00 | `0x020F6FD8` | yes |
| `0x2F` | `btc_snowball_valley.lev` | ov00 | `0x020F6FF8` | yes |
| `0x30` | `btc_frosty_village.lev` | ov00 | `0x020F7058` | yes |
| `0x31` | `btc_whale_bay.lev` | ov00 | `0x020F7078` | yes |
| `0x32` | `btc_pirate_lagoon.lev` | ov00 | `0x020F6C18` | yes |
| `0x33` | `btc_crescent_island.lev` | ov00 | `0x020F6C38` | yes |
| `0x34` | `btc_treasure_caves.lev` | ov00 | `0x020F6C78` | yes |
| `0x35` | `btc_boulder_canyon.lev` | ov00 | `0x020F6C98` | yes |
| `0x36` | `btc_greenwood_village.lev` | ov00 | `0x020F6CF8` | yes |
| `0x37` | `btc_windmill_plains.lev` | ov00 | `0x020F6D18` | yes |
| `0x38` | `btc_haunted_woods.lev` | ov00 | `0x020F6D58` | yes |
| `0x39` | `btc_space_dust_alley.lev` | ov00 | `0x020F6D78` | yes |
| `0x3A` | `btc_darkmoon_caverns.lev` | ov00 | `0x020F6DF8` | yes |
| `0x3B` | `btc_spaceport_alpha.lev` | ov00 | `0x020F6E18` | yes |
| `0x3C` | `btc_star_city.lev` | ov00 | `0x020F6E58` | yes |
| `0x3D` | `forward_ancient_lake.lev` | arm9 | `0x0208D8F4` | yes |
| `0x3E` | `forward_fossil_canyon.lev` | arm9 | `0x0208D93C` | yes |
| `0x3F` | `forward_jungle_falls.lev` | arm9 | `0x0208D960` | yes |
| `0x40` | `forward_hot_top_volcano.lev` | arm9 | `0x0208D258` | yes |
| `0x41` | `forward_everfrost_peak.lev` | arm9 | `0x0208D27C` | yes |
| `0x42` | `forward_walrus_cove.lev` | arm9 | `0x0208D2A0` | yes |
| `0x43` | `forward_snowball_valley.lev` | arm9 | `0x0208D2C4` | yes |
| `0x44` | `forward_frosty_village.lev` | arm9 | `0x0208D30C` | yes |
| `0x45` | `forward_whale_bay.lev` | arm9 | `0x0208D354` | yes |
| `0x46` | `forward_pirate_lagoon.lev` | arm9 | `0x0208D378` | yes |
| `0x47` | `forward_crescent_island.lev` | arm9 | `0x0208D3E4` | yes |
| `0x48` | `forward_treasure_caves.lev` | arm9 | `0x0208D42C` | yes |
| `0x49` | `forward_boulder_canyon.lev` | arm9 | `0x0208D4BC` | yes |
| `0x4A` | `forward_greenwood_village.lev` | arm9 | `0x0208D504` | yes |
| `0x4B` | `forward_windmill_plains.lev` | arm9 | `0x0208D570` | yes |
| `0x4C` | `forward_haunted_woods.lev` | arm9 | `0x0208D5DC` | yes |
| `0x4D` | `forward_space_dust_alley.lev` | arm9 | `0x0208D66C` | yes |
| `0x4E` | `forward_darkmoon_caverns.lev` | arm9 | `0x0208D6D8` | yes |
| `0x4F` | `forward_spaceport_alpha.lev` | arm9 | `0x0208D768` | yes |
| `0x50` | `forward_star_city.lev` | arm9 | `0x0208D7D4` | yes |
| `0x51` | `forward_ancient_lake.lev` | ov00 | `0x020F6934` | yes |
| `0x52` | `forward_fossil_canyon.lev` | ov00 | `0x020F69C4` | yes |
| `0x53` | `forward_jungle_falls.lev` | ov00 | `0x020F69E8` | yes |
| `0x54` | `forward_hot_top_volcano.lev` | ov00 | `0x020F6A30` | yes |
| `0x55` | `forward_everfrost_peak.lev` | ov00 | `0x020F6A54` | yes |
| `0x56` | `forward_walrus_cove.lev` | ov00 | `0x020F6AC0` | yes |
| `0x57` | `forward_snowball_valley.lev` | ov00 | `0x020F6AE4` | yes |
| `0x58` | `forward_frosty_village.lev` | ov00 | `0x020F6B2C` | yes |
| `0x59` | `forward_whale_bay.lev` | ov00 | `0x020F6B50` | yes |
| `0x5A` | `forward_pirate_lagoon.lev` | ov00 | `0x020F6814` | yes |
| `0x5B` | `forward_crescent_island.lev` | ov00 | `0x020F685C` | yes |
| `0x5C` | `forward_treasure_caves.lev` | ov00 | `0x020F68EC` | yes |
| `0x5D` | `forward_boulder_canyon.lev` | ov00 | `0x020F6958` | yes |
| `0x5E` | `forward_greenwood_village.lev` | ov00 | `0x020F6A0C` | yes |
| `0x5F` | `forward_windmill_plains.lev` | ov00 | `0x020F6A78` | yes |
| `0x60` | `forward_haunted_woods.lev` | ov00 | `0x020F6B08` | yes |
| `0x61` | `forward_space_dust_alley.lev` | ov00 | `0x020F6B74` | yes |
| `0x62` | `forward_darkmoon_caverns.lev` | ov00 | `0x020F6880` | yes |
| `0x63` | `forward_spaceport_alpha.lev` | ov00 | `0x020F697C` | yes |
| `0x64` | `forward_star_city.lev` | ov00 | `0x020F6A9C` | yes |
| `0x65` | `reverse_btc_ancient_lake.lev` | ov00 | `0x020F6E98` | **missing** |
| `0x66` | `reverse_btc_fossil_canyon.lev` | ov00 | `0x020F6F38` | **missing** |
| `0x67` | `reverse_btc_jungle_falls.lev` | ov00 | `0x020F6F98` | **missing** |
| `0x68` | `reverse_btc_hot_top_volcano.lev` | ov00 | `0x020F7018` | **missing** |
| `0x69` | `reverse_btc_everfrost_peak.lev` | ov00 | `0x020F7098` | **missing** |
| `0x6A` | `reverse_btc_walrus_cove.lev` | ov00 | `0x020F6C58` | **missing** |
| `0x6B` | `reverse_btc_snowball_valley.lev` | ov00 | `0x020F6CB8` | **missing** |
| `0x6C` | `reverse_btc_frosty_village.lev` | ov00 | `0x020F6D38` | **missing** |
| `0x6D` | `reverse_btc_whale_bay.lev` | ov00 | `0x020F6D98` | **missing** |
| `0x6E` | `reverse_btc_pirate_lagoon.lev` | ov00 | `0x020F6E38` | **missing** |
| `0x6F` | `reverse_btc_crescent_island.lev` | ov00 | `0x020F6EB8` | **missing** |
| `0x70` | `reverse_btc_treasure_caves.lev` | ov00 | `0x020F6FB8` | **missing** |
| `0x71` | `reverse_btc_boulder_canyon.lev` | ov00 | `0x020F70B8` | **missing** |
| `0x72` | `reverse_btc_greenwood_village.lev` | ov00 | `0x020F6CD8` | **missing** |
| `0x73` | `reverse_btc_windmill_plains.lev` | ov00 | `0x020F6DB8` | **missing** |
| `0x74` | `reverse_btc_haunted_woods.lev` | ov00 | `0x020F6ED8` | **missing** |
| `0x75` | `reverse_btc_space_dust_alley.lev` | ov00 | `0x020F70D8` | **missing** |
| `0x76` | `reverse_btc_darkmoon_caverns.lev` | ov00 | `0x020F6DD8` | **missing** |
| `0x77` | `reverse_btc_spaceport_alpha.lev` | ov00 | `0x020F7038` | **missing** |
| `0x78` | `reverse_btc_star_city.lev` | ov00 | `0x020F70F8` | **missing** |
| `0x79` | `dino_domain.lev` | arm9 | `0x0208D210` | yes |
| `0x7A` | `sherbet_island.lev` | arm9 | `0x0208D228` | yes |
| `0x7B` | `snowflake_mountain.lev` | arm9 | `0x0208D1B0` | yes |
| `0x7C` | `dragon_forest.lev` | arm9 | `0x0208D240` | yes |
| `0x7D` | `future_fun_land.lev` | arm9 | `0x0208D1C8` | yes |
| `0x7E` | `central_hub.lev` | arm9 | `0x0208D1E0` | yes |
| `0x7F` | `taj_tent.lev` | arm9 | `0x0208D1F8` | yes |
| `0x80` | `battle_fire_mountain.lev` | ov00 | `0x020F6838` | yes |
| `0x81` | `battle_darkwater_beach.lev` | ov00 | `0x020F68A4` | yes |
| `0x82` | `battle_icicle_pyramid.lev` | ov00 | `0x020F68C8` | yes |
| `0x83` | `battle_smokeys_castle.lev` | ov00 | `0x020F6910` | yes |
| `0x84` | `boss_tricky.lev` | arm9 | `0x0208CFC0` | yes |
| `0x85` | `boss_wally.lev` | arm9 | `0x0208D008` | yes |
| `0x86` | `boss_Bubbler.lev` | arm9 | `0x0208D02C` | yes |
| `0x87` | `boss_Smokey.lev` | arm9 | `0x0208CFE4` | yes |
| `0x88` | `boss_Wizpig.lev` | arm9 | `0x0208D050` | yes |
| `0x89` | `boss_Wizpig2.lev` | arm9 | `0x0208D074` | yes |
| `0x8A` | `LEVEL_FE_TRACK_EDITOR.lev` | ov02 | `0x021005DC` | yes |
| `0x8B` | `WISH_RACE_DINO_DOMAIN.lev` | arm9 | `0x0208D5B8` | yes |
| `0x8C` | `WISH_RACE_SHERBERT_ISLAND.lev` | arm9 | `0x0208D840` | yes |
| `0x8D` | `WISH_RACE_SNOWFLAKE_MOUNTAIN.lev` | arm9 | `0x0208D918` | yes |
| `0x8E` | `WISH_RACE_DRAGON_FOREST.lev` | arm9 | `0x0208D720` | yes |
| `0x90` | `LEVEL_INTRO.lev` | ov04 | `0x020E8524` | yes |
| `0x91` | `LEVEL_STORY.lev` | ov04 | `0x020E92E0` | yes |
| `0x92` | `LEVEL_BALLOON_WIN.lev` | ov04 | `0x020E84BC` | yes |
| `0x93` | `LEVEL_WIZPIG_DEFEATED.lev` | ov04 | `0x020E8578` | yes |
| `0x94` | `LEVEL_FINAL_CUTSCENE.lev` | ov04 | `0x020E8634` | yes |
| `0x95` | `LEVEL_WIZPIGEND_BEFORESPACE.lev` | ov04 | `0x020E86A0` | yes |
| `0x96` | `LEVEL_TAJ_STARTGAME.lev` | ov04 | `0x020E8710` | yes |
| `0x97` | `LEVEL_DINOKEY.lev` | ov04 | `0x020E8778` | yes |
| `0x98` | `LEVEL_DRAGONKEY.lev` | ov04 | `0x020E88A4` | yes |
| `0x99` | `LEVEL_ICEKEY.lev` | ov04 | `0x020E8840` | yes |
| `0x9A` | `LEVEL_BEACHKEY.lev` | ov04 | `0x020E87DC` | yes |
| `0x9B` | `LEVEL_DRUMSTICK_UNLOCKED.lev` | ov04 | `0x020E8908` | yes |
| `0x9C` | `LEVEL_LIGHTHOUSE_LAUNCH.lev` | ov04 | `0x020E8978` | yes |
| `0x9D` | `LEVEL_TRICKYBOSS_BEFORERACE.lev` | ov04 | `0x020E89E4` | yes |
| `0x9E` | `LEVEL_TRICKYBOSS_WIN.lev` | ov04 | `0x020E8A54` | yes |
| `0x9F` | `LEVEL_TRICKYBOSS_LOSE.lev` | ov04 | `0x020E8AC0` | yes |
| `0xA0` | `LEVEL_WALLYBOSS_BEFORERACE.lev` | ov04 | `0x020E8B2C` | yes |
| `0xA1` | `LEVEL_WALLYBOSS_WIN.lev` | ov04 | `0x020E8B9C` | yes |
| `0xA2` | `LEVEL_WALLYBOSS_LOSE.lev` | ov04 | `0x020E8C04` | yes |
| `0xA3` | `LEVEL_BUBBLERBOSS_BEFORERACE.lev` | ov04 | `0x020E8C70` | yes |
| `0xA4` | `LEVEL_BUBBLERBOSS_WIN.lev` | ov04 | `0x020E8CE4` | yes |
| `0xA5` | `LEVEL_BUBBLERBOSS_LOSE.lev` | ov04 | `0x020E8D50` | yes |
| `0xA6` | `LEVEL_SMOKEYBOSS_BEFORERACE.lev` | ov04 | `0x020E8DBC` | yes |
| `0xA7` | `LEVEL_SMOKEYBOSS_WIN.lev` | ov04 | `0x020E8E2C` | yes |
| `0xA8` | `LEVEL_SMOKEYBOSS_LOSE.lev` | ov04 | `0x020E8E98` | yes |
| `0xA9` | `LEVEL_TT_AMULET_PART1.lev` | ov04 | `0x020E8F04` | yes |
| `0xAA` | `LEVEL_TT_AMULET_PART2.lev` | ov04 | `0x020E8F70` | yes |
| `0xAB` | `LEVEL_TT_AMULET_PART3.lev` | ov04 | `0x020E8FDC` | yes |
| `0xAC` | `LEVEL_TT_AMULET_PART4.lev` | ov04 | `0x020E9048` | yes |
| `0xAD` | `LEVEL_WIZPIG_AMULET_PART1.lev` | ov04 | `0x020E90B4` | yes |
| `0xAE` | `LEVEL_WIZPIG_AMULET_PART2.lev` | ov04 | `0x020E9124` | yes |
| `0xAF` | `LEVEL_WIZPIG_AMULET_PART3.lev` | ov04 | `0x020E9194` | yes |
| `0xB0` | `LEVEL_WIZPIG_AMULET_PART4.lev` | ov04 | `0x020E9204` | yes |
| `0xB1` | `LEVEL_WIZPIG_PRERACE.lev` | ov04 | `0x020E9274` | yes |
| `0xB2` | `LEVEL_WIZPIG2_PRERACE.lev` | ov04 | `0x020E9340` | yes |
| `0xB3` | `LEVEL_WIZPIG2_WIN.lev` | ov04 | `0x020E93AC` | yes |
| `0xB4` | `LEVEL_WIZPIG2_LOSE.lev` | ov04 | `0x020E9414` | yes |
| `0xB5` | `LEVEL_WIZPIGHEADOPEN.lev` | ov04 | `0x020E947C` | yes |
| `0xB6` | `LEVEL_PLAYERLOSE.lev` | ov04 | `0x020E94F4` | yes |
| `0xB7` | `LEVEL_credits.lev` | ov04 | `0x020E955C` | yes |
| `0xB8` | `LEVEL_WIZPIG2DEFEATED.lev` | ov04 | `0x020E95B4` | yes |
| `0xB9` | `LEVEL_WIZPIG2DEFEATEDPART2.lev` | ov04 | `0x020E9620` | yes |
| `0xBA` | `LEVEL_WIZPIG2DEFEATEDPART3.lev` | ov04 | `0x020E9690` | yes |
| `0xBB` | `LEVEL_WIZPIGBOSS_LOSE.lev` | ov04 | `0x020E9700` | yes |
| `0xBC` | `LEVEL_TROPHYSIGN1.lev` | ov04 | `0x020E976C` | yes |
| `0xBD` | `LEVEL_TROPHYSIGN2.lev` | ov04 | `0x020E97D4` | yes |
| `0xBE` | `LEVEL_TROPHYSIGN3.lev` | ov04 | `0x020E983C` | yes |
| `0xBF` | `LEVEL_TROPHYSIGN4.lev` | ov04 | `0x020E98A4` | yes |
| `0xC0` | `forward_thunder_cove.lev` | arm9 | `0x0208D2E8` | yes |
| `0xC1` | `forward_meandering_mount.lev` | arm9 | `0x0208D474` | yes |
| `0xC2` | `forward_splashdown_pass.lev` | arm9 | `0x0208D6B4` | yes |
| `0xC3` | `forward_strangled_shrine.lev` | arm9 | `0x0208D8D0` | yes |
| `0xC4` | `forward_thunder_cove.lev` | ov00 | `0x020F6B98` | yes |
| `0xC5` | `forward_meandering_mount.lev` | ov00 | `0x020F69A0` | yes |
| `0xC6` | `forward_splashdown_pass.lev` | ov00 | `0x020F6BBC` | yes |
| `0xC7` | `forward_strangled_shrine.lev` | ov00 | `0x020F6BE0` | yes |
| `0xC8` | `forward_thunder_cove.lev` | arm9 | `0x0208D330` | yes |
| `0xC9` | `forward_meandering_mount.lev` | arm9 | `0x0208D624` | yes |
| `0xCA` | `forward_splashdown_pass.lev` | arm9 | `0x0208D984` | yes |
| `0xCB` | `forward_strangled_shrine.lev` | arm9 | `0x0208D78C` | yes |
| `0xCC` | `ESRB_SCREEN.lev` | ov02 | `0x020FF354` | yes |
| `0xCD` | `LEVEL_TT_UNLOCKED.lev` | ov04 | `0x020E990C` | yes |
| `0xCE` | `LEVEL_TAJ_UNLOCKED.lev` | ov04 | `0x020E9974` | yes |
| `0xCF` | `LEVEL_WIZPIG_UNLOCKED.lev` | ov04 | `0x020E99DC` | yes |
| `0xD0` | `LEVEL_SILVERCOIN_UNLOCKED.lev` | ov04 | `0x020E9A84` | yes |
<!-- scenes:end -->

## Track table

`Track_FromScene` (`0x02040E64` USA) maps any scene ID to a track index
through a table at `0x0209873C`: 20 records of 0x1C bytes, ended by a
record whose index is -1.

| offset | meaning |
|---|---|
| `+0x00` | track index (`0x00`-`0x13`) |
| `+0x04` | hub scene the track belongs to (`0x79` Dino Domain, `0x7A` Sherbet Island, `0x7B` Snowflake Mountain, `0x7C` Dragon Forest, `0x7D` Future Fun Land) |
| `+0x08` | race scene (`0x15`-`0x28`, ARM9) |
| `+0x0C` | Balloon Touch Challenge scene (`0x29`-`0x3C`, overlay 0) |
| `+0x10` | reverse Balloon Touch Challenge scene (`0x65`-`0x78`; the cut mode, see `unused.md`) |
| `+0x14` | Silver Coin challenge (`0x3D`-`0x50`, ARM9, `RaceScene`) |
| `+0x18` | Token Tussle (`0x51`-`0x64`, overlay 0, `TokenTussleScene`) |

Queries: `Track_GetScene(track, column)`, `Track_GetHub`,
`Track_HasScene`, `Hub_GetBossScene` (Dino Domain -> Tricky `0x84`,
Sherbet Island -> Bubbler `0x86`, Snowflake Mountain -> `boss_wally`
`0x85`, i.e. Bluey, Dragon Forest -> Smokey `0x87`), and a family of
scene-ID predicates (`Scene_IsRace`, `Scene_IsTokenTussle`,
`Scene_IsBalloonChallenge`, `Scene_IsBattle`, `Scene_IsBoss`,
`Scene_IsHub`, `Scene_IsMenu`, ...). Hubs only ever pick column 0 (race)
or 1 (balloon challenge) when the player enters a track door.

All three race modes (race, Silver Coin, Token Tussle) load the same
`forward_*.lev`. The cut reverse
challenges are wired into this table like every live mode.
