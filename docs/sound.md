# Sound (`game/sound_data.sdat`)

Standard NitroSDK sound archive, identical in structure in USA and EUR
(same names in the same order). It keeps its symbol block, so every item
has its original name. List it with `tools/sdat.py <ver> [seq|seqarc|bank|wavearc|player]`.

| block | count | notes |
|---|---|---|
| sequences (music) | 126 | `TUNE_*` |
| sequence archives | 1 | `SEQ_SE`: 291 sound effects / voice lines (`SE_*`) |
| banks | 66 | `BANK_SE`, `BANK_BGM`, `BANK_LOBBY`, ... |
| wave archives | 2 | `WAVE_SE`, `WAVE_BGM` |
| players | 2 | `PLAYER_BGM`, `PLAYER_SE` |
| streams | 0 | |

## Code

- Sound effects are started through `func_0201D988(se, ...)` (default
  volume `0x40`, pitch `0x1000`) and `func_0201D9A4`, both ending in
  `func_0201D9D8`. Most calls compute the index (base + character, base +
  track, ...), so a sound never passed as a constant is **not** proof that
  it is unused.
- The hub-world announcer (`ov01`, switch at `0x020E4F08`) maps the five
  Adventure worlds to `SE_dino_domain` (284), `SE_sherbert_island` (280),
  `SE_snowflake_mountain` (279), `SE_dragon_forest` (282) and
  `SE_future_funland` (281). **`SE_dk_island` (283), the announcer line
  for the DS-only DK Island world, is not in that switch** -- consistent
  with DK Island never becoming an Adventure-mode hub. (The value 283 is
  passed once elsewhere, by `func_0202F060` to `func_0200EEEC` -- but that
  function turned out to be `Object_Spawn`, whose argument is an object
  type, not a sound; see `docs/objects.md`. So nothing plays the line.)
- No sound effect, sequence or bank name contains "Yoshi"; the reported
  Yoshi clips, if present, are unnamed waves inside `WAVE_SE`/`WAVE_BGM`
  (not checked yet).

## Unused sound data

Checked by following the archive's own references (`tools/sdat.py`;
banks parsed instrument by instrument: single samples, drum sets and
key splits):

- **Banks used by nothing** (no sequence and no sound effect names them):
  `BANK_BGM` (110 samples), `BANK_GENERIC` (289), **`BANK_BOSS_DEFEAT`**
  (32) and **`BANK_BOSS_WIN`** (41). Banks are numbered in step with the
  tunes (`TUNE_BOSS_INFO` uses bank 14, `TUNE_BOSS_LOSE` bank 15), but there
  is no `TUNE_BOSS_DEFEAT` or `TUNE_BOSS_WIN` sequence: those two tunes
  were removed and their instrument banks were left in the archive.
- **14 samples in `WAVE_BGM` belong to no instrument of any bank**:
  `37`-`42` (~0.15 s each, ~22 kHz), `140`, `141` (~22 kHz),
  `371`-`373` (32 kHz) and `576`-`578` (11 kHz, 1.8-2.7 s).
- **9 more `WAVE_BGM` samples are only reachable through the unused
  banks**: `221`, `260`, `293`, `315`, `721`-`725` (6 via `BANK_BGM`, 2 via
  `BANK_GENERIC`, 1 via `BANK_BOSS_WIN` / `BANK_GENERIC`).
  (`tools/sdat.py <ver> unused` reproduces all of this.)
- Every sample of `WAVE_SE` is used by some bank.

The same holds for EUR. Which of the unused samples are the Yoshi clips or
the jingle mentioned in the research leads still needs listening -- this
repository does not export audio.

## Which scene plays which tune

Scene definitions (`docs/scenes.md`) carry their music: cutscene and menu
scenes have the sequence number at `+0x08` (e.g. `LEVEL_STORY` -> 85
`TUNE_FMV01_STORY`, `LEVEL_RESULTS` -> 78 `TUNE_RESULTS`,
`Character_Select` -> 79 `TUNE_PLAYER_SELECT_EX`), and race scenes the
LITE / FINISH / REPLAY trio at `+0x08`, `+0x0C`, `+0x0E` (Ancient Lake:
18, 19, 20). The credits scene (`LEVEL_credits`) uses 10
`TUNE_JUNGLE_ONE`, the N64 Jungle Falls music.

112 of the 126 sequences are selected this way. The other 14 are
`TUNE_BIG_DOOR`, `TUNE_BOSS_TALK`, `TUNE_CONGA_PARTY2`, `TUNE_CONGA_1`,
`TUNE_END_SEQUENCE`, `TUNE_TAJ_LITE`, `TUNE_DOOR_CLSD`, `TUNE_BATTLE_END`,
`TUNE_FMV03_TAJ_TALK`, `TUNE_BEACH_02a`, `TUNE_WIZPIG_START`,
`TUNE_WIZPIG_FINISH`, `TUNE_BOSS_FINISH`, `TUNE_WIZPIG_START2` -- mostly
jingles that code probably starts directly; not yet proven used or unused.

## Sequences

| # | name | bank | bytes |
|---|---|---|---|
| 0 | `TUNE_BLANK` | 38 | 36 |
| 1 | `TUNE_LOBBY` | 2 | 2912 |
| 2 | `TUNE_PLAYER_SELECT_LITE` | 3 | 9728 |
| 3 | `TUNE_TICK_TOCK` | 4 | 3124 |
| 4 | `TUNE_DKR_INTRO` | 5 | 15992 |
| 5 | `TUNE_BOSS` | 6 | 9096 |
| 6 | `TUNE_INDI_TENT` | 24 | 9260 |
| 7 | `TUNE_BALOON_FANFARE` | 8 | 3252 |
| 8 | `TUNE_BIG_DOOR` | 9 | 2728 |
| 9 | `TUNE_BOSS_TALK` | 10 | 2164 |
| 10 | `TUNE_JUNGLE_ONE` | 11 | 8316 |
| 11 | `TUNE_WIZPIG_RACE` | 12 | 8488 |
| 12 | `TUNE_BOSS_INFO` | 14 | 2552 |
| 13 | `TUNE_BOSS_LOSE` | 15 | 2072 |
| 14 | `TUNE_CONGA_PARTY2` | 17 | 5944 |
| 15 | `TUNE_CONGA_1` | 18 | 9808 |
| 16 | `TUNE_END_SEQUENCE` | 19 | 5480 |
| 17 | `TUNE_DINO_CLOUDS` | 20 | 7452 |
| 18 | `TUNE_ANCIENT_LAKE_LITE` | 21 | 4632 |
| 19 | `TUNE_ANCIENT_LAKE_FINISH` | 21 | 772 |
| 20 | `TUNE_ANCIENT_LAKE_REPLAY` | 21 | 4720 |
| 21 | `TUNE_FOSSIL_CANYON_LITE` | 22 | 9172 |
| 22 | `TUNE_FOSSIL_CANYON_FINISH` | 22 | 900 |
| 23 | `TUNE_FOSSIL_CANYON_REPLAY` | 22 | 4936 |
| 24 | `TUNE_JUNGLE_FALLS_LITE` | 23 | 9292 |
| 25 | `TUNE_JUNGLE_FALLS_FINISH` | 23 | 780 |
| 26 | `TUNE_JUNGLE_FALLS_REPLAY` | 23 | 5548 |
| 27 | `TUNE_HOT_TOP_LITE` | 24 | 7532 |
| 28 | `TUNE_HOT_TOP_FINISH` | 24 | 1028 |
| 29 | `TUNE_HOT_TOP_REPLAY` | 24 | 4720 |
| 30 | `TUNE_EVERFROST_LITE` | 25 | 9668 |
| 31 | `TUNE_EVERFROST_FINISH` | 25 | 852 |
| 32 | `TUNE_EVERFROST_REPLAY` | 25 | 4720 |
| 33 | `TUNE_WALRUS_COVE_LITE` | 26 | 8580 |
| 34 | `TUNE_WALRUS_COVE_FINISH` | 26 | 744 |
| 35 | `TUNE_WALRUS_COVE_REPLAY` | 26 | 4724 |
| 36 | `TUNE_FROSTY_VILLAGE_LITE` | 27 | 11068 |
| 37 | `TUNE_FROSTY_VILLAGE_FINISH` | 27 | 1208 |
| 38 | `TUNE_FROSTY_VILLAGE_REPLAY` | 27 | 4724 |
| 39 | `TUNE_CRESENT_ISLE_LITE` | 28 | 8736 |
| 40 | `TUNE_CRESENT_ISLE_FINISH` | 28 | 1212 |
| 41 | `TUNE_CRESENT_ISLE_REPLAY` | 28 | 4724 |
| 42 | `TUNE_GREENWOOD_LITE` | 29 | 7216 |
| 43 | `TUNE_GREENWOOD_FINISH` | 29 | 1208 |
| 44 | `TUNE_GREENWOOD_REPLAY` | 29 | 4724 |
| 45 | `TUNE_HAUNTED_WOODS_LITE` | 30 | 12328 |
| 46 | `TUNE_HAUNTED_WOODS_FINISH` | 30 | 1212 |
| 47 | `TUNE_HAUNTED_WOODS_REPLAY` | 30 | 4724 |
| 48 | `TUNE_DARK_MOON_LITE` | 31 | 8936 |
| 49 | `TUNE_DARK_MOON_FINISH` | 31 | 1212 |
| 50 | `TUNE_DARK_MOON_REPLAY` | 31 | 4724 |
| 51 | `TUNE_SPACE_PORT_LITE` | 32 | 9768 |
| 52 | `TUNE_SPACE_PORT_FINISH` | 32 | 1208 |
| 53 | `TUNE_SPACE_PORT_REPLAY` | 32 | 4728 |
| 54 | `TUNE_BOULDER_LITE` | 33 | 4276 |
| 55 | `TUNE_BOULDER_FINISH` | 33 | 1208 |
| 56 | `TUNE_BOULDER_REPLAY` | 33 | 4724 |
| 57 | `TUNE_STAR_CITY_LITE` | 34 | 10312 |
| 58 | `TUNE_STAR_CITY_FINISH` | 34 | 1208 |
| 59 | `TUNE_STAR_CITY_REPLAY` | 34 | 4724 |
| 60 | `TUNE_WHALE_BAY_LITE` | 35 | 16220 |
| 61 | `TUNE_WHALE_BAY_FINISH` | 35 | 1208 |
| 62 | `TUNE_WHALE_BAY_REPLAY` | 35 | 4824 |
| 63 | `TUNE_BATTLE_LITE` | 36 | 16836 |
| 64 | `TUNE_NEW_SPACE` | 37 | 8032 |
| 65 | `TUNE_NEW_SPACE_FINISH` | 37 | 1208 |
| 66 | `TUNE_NEW_SPACE_REPLAY` | 37 | 4824 |
| 67 | `TUNE_CENTRAL_LITE` | 39 | 4952 |
| 68 | `TUNE_TAJ_LITE` | 39 | 5220 |
| 69 | `TUNE_BEACH_CLOUDS` | 40 | 8588 |
| 70 | `TUNE_ICE_CLOUDS` | 41 | 8148 |
| 71 | `TUNE_FOREST_CLOUDS` | 42 | 7936 |
| 72 | `TUNE_DK_JUNGLE_LITE` | 43 | 6720 |
| 73 | `TUNE_DK_JUNGLE_REPLAY` | 43 | 4692 |
| 74 | `TUNE_DK_JUNGLE_FINISH` | 43 | 884 |
| 75 | `TUNE_DK_JUNGLE2_LITE` | 44 | 6184 |
| 76 | `TUNE_DK_JUNGLE2_REPLAY` | 44 | 4692 |
| 77 | `TUNE_DK_JUNGLE2_FINISH` | 44 | 884 |
| 78 | `TUNE_RESULTS` | 45 | 4488 |
| 79 | `TUNE_PLAYER_SELECT_EX` | 47 | 10560 |
| 80 | `TUNE_DK_JUNGLE3_LITE` | 46 | 7204 |
| 81 | `TUNE_DK_JUNGLE3_REPLAY` | 46 | 4692 |
| 82 | `TUNE_DK_JUNGLE3_FINISH` | 46 | 884 |
| 83 | `TUNE_DOOR_CLSD` | 2 | 464 |
| 84 | `TUNE_BOSS_RHM` | 48 | 3228 |
| 85 | `TUNE_FMV01_STORY` | 49 | 15968 |
| 86 | `TUNE_BATTLE_END` | 36 | 1304 |
| 87 | `TUNE_FMV02_TAJ_ENTR` | 50 | 5124 |
| 88 | `TUNE_FMV03_TAJ_TALK` | 51 | 7168 |
| 89 | `TUNE_FMV04_START_SEQ` | 52 | 5308 |
| 90 | `TUNE_FMV05_KEY` | 53 | 1088 |
| 91 | `TUNE_FMV06_AMULET` | 54 | 1312 |
| 92 | `TUNE_FMV07_WIZ_YAWN` | 55 | 72 |
| 93 | `TUNE_WIZPIG_ULOSE` | 56 | 488 |
| 94 | `TUNE_LIGHT_HOUSE` | 57 | 1768 |
| 95 | `TUNE_FMV10_PARTY_SCENE` | 58 | 5832 |
| 96 | `TUNE_BEACH_02a` | 59 | 8340 |
| 97 | `TUNE_BEACH02_REPLAY` | 59 | 5372 |
| 98 | `TUNE_BEACH02_FINISH` | 59 | 788 |
| 99 | `TUNE_BEACH_02` | 59 | 8340 |
| 100 | `TUNE_WIZPIGCRASH` | 60 | 2404 |
| 101 | `TUNE_FINAL_PARTY` | 61 | 8576 |
| 102 | `TUNE_BEACH_03` | 62 | 9536 |
| 103 | `TUNE_BEACH03_REPLAY` | 62 | 5372 |
| 104 | `TUNE_BEACH03_FINISH` | 62 | 788 |
| 105 | `TUNE_WIZPIG_START` | 12 | 904 |
| 106 | `TUNE_WIZPIG_FINISH` | 12 | 1180 |
| 107 | `TUNE_BOSS_FINISH` | 6 | 1180 |
| 108 | `TUNE_DINO_CLOUDS_FINSH` | 20 | 1220 |
| 109 | `TUNE_BEACH_CLOUDS_FINSH` | 40 | 1220 |
| 110 | `TUNE_ICE_CLOUDS_FINSH` | 41 | 1220 |
| 111 | `TUNE_FOREST_CLOUDS_FINSH` | 42 | 1220 |
| 112 | `TUNE_WIZPIG_START2` | 12 | 904 |
| 113 | `TUNE_DINO_CLOUDS_REPLAY` | 20 | 4836 |
| 114 | `TUNE_BEACH_CLOUDS_REPLAY` | 40 | 4836 |
| 115 | `TUNE_ICE_CLOUDS_REPLAY` | 41 | 4836 |
| 116 | `TUNE_FOREST_CLOUDS_REPLAY` | 42 | 4836 |
| 117 | `TUNE_WINDMILL` | 63 | 12476 |
| 118 | `TUNE_WINDMILL_FINISH` | 63 | 1168 |
| 119 | `TUNE_WINDMILL_REPLAY` | 63 | 5300 |
| 120 | `TUNE_ICE_04` | 64 | 7700 |
| 121 | `TUNE_ICE_FINISH` | 64 | 1108 |
| 122 | `TUNE_ICE_REPLAY` | 64 | 5628 |
| 123 | `TUNE_JUNG_04` | 65 | 7144 |
| 124 | `TUNE_JUNG_FINISH` | 65 | 1220 |
| 125 | `TUNE_JUNG_REPLAY` | 65 | 4864 |

Notable names: the DS-only courses use `TUNE_DK_JUNGLE*`, `TUNE_DK_JUNGLE2*`,
`TUNE_DK_JUNGLE3*`, `TUNE_BEACH_02*`, `TUNE_BEACH_03*`, `TUNE_WINDMILL*`,
`TUNE_ICE_*`, `TUNE_JUNG_*`; cutscene music is `TUNE_FMV01_STORY` ..
`TUNE_FMV10_PARTY_SCENE` (FMV numbers 08 and 09 are missing from the
list); `TUNE_BLANK` is a 36-byte empty sequence.

## Sound effects (`SEQ_SE`)

0 `SE_accept_choice`, 1 `SE_go_back`, 2 `SE_start_record`, 3 `SE_end_record`, 4 `SE_text_click`, 5 `SE_gen_but_01`, 6 `SE_gen_but_03`, 7 `SE_fire_weapon`, 8 `SE_hit_by_weapon`, 9 `SE_win_race`, 10 `SE_lose_race`, 11 `SE_overtake`, 12 `SE_eng_01`, 13 `SE_idle_01`, 14 `SE_skid_01`, 15 `SE_skid_02`, 16 `SE_chevy_eng_01`, 17 `SE_chevy_eng_02`, 18 `SE_chevy_eng_03`, 19 `SE_chevy_acl_lp`, 20 `SE_ferr_rev_01`, 21 `SE_ferr_idle`, 22 `SE_ferr_eng_01`, 23 `SE_carve_01`, 24 `SE_rock_rumble`, 25 `SE_rock_explode`, 26 `SE_success`, 27 `SE_fail`, 28 `SE_creak`, 29 `SE_boing`, 30 `SE_nut_hit`, 31 `SE_wall_debris`, 32 `SE_bell`, 33 `SE_db_wind_up`, 34 `SE_chain_hit`, 35 `SE_key_01`, 36 `SE_wood_wobble`, 37 `SE_flame_out`, 38 `SE_pillow_hit`, 39 `SE_vase_smash`, 40 `SE_rub_01`, 41 `SE_collect_bal01`, 42 `SE_collect_bal02`, 43 `SE_collect_bal03`, 44 `SE_select`, 45 `SE_banana`, 46 `SE_zipper_01`, 47 `SE_fire_missile`, 48 `SE_laser_shot_02`, 49 `SE_homing_missile_02`, 50 `SE_oil_spill`, 51 `SE_oil_spill_02`, 52 `SE_lay_mine`, 53 `SE_bal_pop`, 54 `SE_force_field_01`, 55 `SE_force_field_02`, 56 `SE_zipper_big`, 57 `SE_bubbles`, 58 `SE_splash`, 59 `SE_waterfall`, 60 `SE_dino_roar`, 61 `SE_dino_step`, 62 `SE_ptero_cry`, 63 `SE_whale`, 64 `SE_ghost`, 65 `SE_scifi_ambi`, 66 `SE_monorail`, 67 `SE_stone_rumble`, 68 `SE_aval_01`, 69 `SE_lava_flare`, 70 `SE_elec_arc`, 71 `SE_straw_hit`, 72 `SE_croak`, 73 `SE_WhaleBay`, 74 `SE_WalrusCove`, 75 `SE_Unlucky`, 76 `SE_TreasureCaves`, 77 `SE_TimeTrailOn`, 78 `SE_TimeTrailOff`, 79 `SE_StarCity`, 80 `SE_SpacePortAlpha`, 81 `SE_SpaceDustAlley`, 82 `SE_SnowballValley`, 83 `SE_SmokeyCastle`, 84 `SE_PowerUp`, 85 `SE_PirateLagoon`, 86 `SE_OK`, 87 `SE_NoNoNoWrongWay`, 88 `SE_WrongWay`, 89 `SE_LapTwo`, 90 `SE_KeepGoing`, 91 `SE_JungleFalls`, 92 `SE_ImTT`, 93 `SE_IciclePyramid`, 94 `SE_HotTopVolcano`, 95 `SE_HiThereImTT`, 96 `SE_HauntedWoods`, 97 `SE_GreenWoodVillage`, 98 `SE_GoForIt`, 99 `SE_Go`, 100 `SE_GetReady`, 101 `SE_FrostyVillage`, 102 `SE_FossilCanyon`, 103 `SE_FireMountain`, 104 `SE_Finish`, 105 `SE_FinalLap`, 106 `SE_EverfrostPeak`, 107 `SE_DiddyKongRacing`, 108 `SE_DoubleSpeed`, 109 `SE_DarkWaterBeech`, 110 `SE_DarkMoonCaverns`, 111 `SE_CresentIsland`, 112 `SE_BoulderCanyon`, 113 `SE_AncientLake`, 114 `SE_YouCanDoThis`, 115 `SE_WindMillPlains`, 116 `SE_TT_OT_01`, 117 `SE_TT_OT_02`, 118 `SE_TT_OT_03`, 119 `SE_TT_Laugh01`, 120 `SE_TT_Laugh02`, 121 `SE_TT_Laugh03`, 122 `SE_TT_Hit01`, 123 `SE_TT_Hit02`, 124 `SE_TT_Hit03`, 125 `SE_TT_Scream`, 126 `SE_HiMyNamesBumper`, 127 `SE_BumperScream`, 128 `SE_BumperHit01`, 129 `SE_BumperHit02`, 130 `SE_BumperHit03`, 131 `SE_BumperLaugh01`, 132 `SE_BumperLaugh02`, 133 `SE_BumperLaugh03`, 134 `SE_HiImDiddy`, 135 `SE_DiddyScream`, 136 `SE_DiddyHit01`, 137 `SE_DiddyHit02`, 138 `SE_DiddyHit03`, 139 `SE_DiddyLaugh01`, 140 `SE_DiddyLaugh02`, 141 `SE_DiddyLaugh03`, 142 `SE_HiImDixie`, 143 `SE_DixieScream`, 144 `SE_DixieHit01`, 145 `SE_DixieHit02`, 146 `SE_DixieHit03`, 147 `SE_DixieLaugh01`, 148 `SE_DixieLaugh02`, 149 `SE_DixieLaugh03`, 150 `SE_ImDrumStick`, 151 `SE_DrumScream`, 152 `SE_DrumHit01`, 153 `SE_DrumHit02`, 154 `SE_DrumHit03`, 155 `SE_DrumLaugh01`, 156 `SE_DrumLaugh02`, 157 `SE_DrumLaugh03`, 158 `SE_HiImKrunch`, 159 `SE_KrunchScream`, 160 `SE_KrunchHit01`, 161 `SE_KrunchHit02`, 162 `SE_KrunchHit03`, 163 `SE_KrunchLaugh01`, 164 `SE_KrunchLaugh02`, 165 `SE_KrunchLaugh03`, 166 `SE_HiImPipsi`, 167 `SE_PipsiScream`, 168 `SE_PipsiHit01`, 169 `SE_PipsiHit02`, 170 `SE_PipsiHit03`, 171 `SE_PipsiLaugh01`, 172 `SE_PipsiLaugh02`, 173 `SE_PipsiLaugh03`, 174 `SE_HiImTimber`, 175 `SE_TimberScream`, 176 `SE_TimberHit01`, 177 `SE_TimberHit02`, 178 `SE_TimberHit03`, 179 `SE_TimberLaugh01`, 180 `SE_TimberLaugh02`, 181 `SE_TimberLaugh03`, 182 `SE_HiImTiny`, 183 `SE_TinyScream`, 184 `SE_TinyHit01`, 185 `SE_TinyHit02`, 186 `SE_TinyHit03`, 187 `SE_TinyLaugh01`, 188 `SE_TinyLaugh02`, 189 `SE_TinyLaugh03`, 190 `SE_HelloImTipTop`, 191 `SE_TipTopScream`, 192 `SE_TipTopHit01`, 193 `SE_TipTopHit02`, 194 `SE_TipTopHit03`, 195 `SE_TipTopLaugh01`, 196 `SE_TipTopLaugh02`, 197 `SE_TipTopLaugh03`, 198 `SE_card_spin`, 199 `SE_un_squash`, 200 `SE_squash`, 201 `SE_banana_loop`, 202 `SE_cash_register`, 203 `SE_car_scrape`, 204 `SE_magnet_weapon`, 205 `SE_crowd`, 206 `SE_ding_01`, 207 `SE_egg_pickup`, 208 `SE_egg_hatch`, 209 `SE_teleport`, 210 `SE_egg_fall`, 211 `SE_Taj_HelloFriend`, 212 `SE_Taj_Abracadabra`, 213 `SE_Taj_AllaKazoo`, 214 `SE_Taj_AllaKazaam`, 215 `SE_Taj_HelloThereImTaj`, 216 `SE_Taj_ComeWithMe`, 217 `SE_Taj_SelectAVehicle`, 218 `SE_Taj_SelectAChallenge`, 219 `SE_Taj_HowCanIHelpYou`, 220 `SE_Taj_WelcomeIWill`, 221 `SE_hoverc_idle`, 222 `SE_hoverc_blades`, 223 `SE_horn_01`, 224 `SE_by_plane_01`, 225 `SE_bat_pickup1`, 226 `SE_bat_pickup2`, 227 `SE_bat_pickup3`, 228 `SE_bat_pickup4`, 229 `SE_bat_pickup5`, 230 `SE_bat_dropoff`, 231 `SE_Thunder_Cove`, 232 `SE_Meandering_Mount`, 233 `SE_Splash_Down_Pass`, 234 `SE_Strangled_Shrine`, 235 `SE_Magna_Missile`, 236 `SE_Boost_Vortex`, 237 `SE_Trickster_Mine`, 238 `SE_Rocket_Patrol`, 239 `SE_Stealth_Shield`, 240 `SE_Sorry_2_Break_The_Party_Worms`, 241 `SE_But_I_Had_2_Say_Goodbye`, 242 `SE_CU_Later_Worms`, 243 `SE_You_Cant_Beat_Me`, 244 `SE_Well_Lookie_Here`, 245 `SE_Its_The_Little_Worm`, 246 `SE_I_Am_Wizpig`, 247 `SE_Wizpig_Laugh_01`, 248 `SE_Wizpig_Laugh_02`, 249 `SE_Wizpig_Laugh_03`, 250 `SE_Wizpig_Hit_01`, 251 `SE_Wizpig_Hit_02`, 252 `SE_Wizpig_Hit_03`, 253 `SE_Taj_Laugh`, 254 `SE_Taj_Hit_01`, 255 `SE_Taj_Hit_02`, 256 `SE_Taj_Hit_03`, 257 `SE_Tricky_Hit_01`, 258 `SE_Tricky_Hit_02`, 259 `SE_Tricky_Hit_03`, 260 `SE_Wally_Hit_01`, 261 `SE_Wally_Hit_02`, 262 `SE_Wally_Hit_03`, 263 `SE_Smokey_Hit_01`, 264 `SE_Smokey_Hit_02`, 265 `SE_Smokey_Hit_03`, 266 `SE_Blubber_Hit_01`, 267 `SE_Blubber_Hit_02`, 268 `SE_Blubber_Hit_03`, 269 `SE_hoover_01`, 270 `SE_by_plane_02`, 271 `SE_by_plane_03`, 272 `SE_by_plane_04`, 273 `SE_crash_01`, 274 `SE_crash_02`, 275 `SE_ice_smash`, 276 `SE_metal_lathe`, 277 `SE_crash_03`, 278 `SE_hover_jump`, 279 `SE_snowflake_mountain`, 280 `SE_sherbert_island`, 281 `SE_future_funland`, 282 `SE_dragon_forest`, 283 `SE_dk_island`, 284 `SE_dino_domain`, 285 `SE_press1`, 286 `SE_select1`, 287 `SE_evil_laugh_01`, 288 `SE_evil_laugh_02`, 289 `SE_evil_laugh_03`, 290 `SE_evil_laugh_04`
