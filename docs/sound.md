# Sound (`game/sound_data.sdat`)

Standard NitroSDK sound archive, identical in structure in USA and EUR
(same names in the same order). It keeps its symbol block, so every item
has its original name. List it with `tools/sdat.py <ver> [seq|seqarc|bank|wavearc|player]`.

| block | count | notes |
|---|---|---|
| sequences (music) | 126 | `TUNE_*` |
| sequence archives | 1 | `SEQ_SE`: 291 sound effects / voice lines (`SE_*`) |
| banks | 66 | `BANK_SE`, `BANK_BGM`, `BANK_LOBBY`, ... |
| wave archives | 2 | `WAVE_SE` (279 samples), `WAVE_BGM` (1004 samples) |
| players | 2 | `PLAYER_BGM`, `PLAYER_SE` |
| groups | 1 | `GROUP_STATIC` (empty) |
| streams | 0 | |

The archive is byte-identical in USA and EUR, and so are the `.lev`
sound-effect lists, so everything below holds for both (USA addresses).
Unused entries are summarised in [`unused.md`](unused.md#unused-sound-data).

## How a scene picks its sound data

Everything is loaded once per scene, in `RootScene_Update` (`0x02046D20`),
which calls `Sound_LoadScene(levPath, tunes, nTunes, seqArc=0, bank=0, deps)`
(`0x0201C3F0`) right before the level's assets are loaded. Nothing else
loads sound data (`NNS_SndArcLoadSeq`/`LoadSeqArc` are only called from
`Sound_Init` `0x0201C570`; there is no group, bank-only or stream load).

**Music.** `RootScene_Update` builds a list of up to 3 sequence numbers
from the scene's `SceneDef` (see [`scenes.md`](scenes.md)):

| `SceneDef` field | type | taken for | played by |
|---|---|---|---|
| `+0x08` | s16 | every scene, unless -1 | the scene ctor's `Music_Start` (menus, hubs, cutscenes, races, BTC, Token Tussle) / `BossIntro_Update` / `TajChallenge_StateWon/4` |
| `+0x0C` | s16 | races (`Scene_IsRace`), Token Tussle, battles, if > 0 | `RaceFinish_Update`, `TokenTussleScene_StateResults` (`Music_Request`): FINISH tune / `TUNE_BATTLE_END` |
| `+0x0E` | s16 | same, if > 0 | second `Music_Request` of the same functions: the REPLAY tune |
| `+0x1C` | s16 | Balloon Touch Challenges and bosses, if > 0 | `BalloonResults_Update`; `BossScene_Ctor` (Wizpig: `TUNE_WIZPIG_START` instead of `+0x08`) |
| `+0x1E` | s16 | same, if > 0 | `BalloonResults_Update`, `BossFinish_Update` |
| constant `0x44` | -- | scene `0x7E` (`central_hub`) only | `TajChallenge_StateCountdown` (`Music_Request(68)`, `TUNE_TAJ_LITE`) |

`Sound_Init` loads each listed sequence (with its bank and waves) and
records its number in a list at `0x020D045C` (count `0x020D0466`).
`Bgm_Play` (`0x0201B300`, the only caller of `NNS_SndArcPlayerStartSeq`,
reached from `Music_Start`) **returns without playing unless the number is
in that list**. So a sequence that no `SceneDef` field (or the hub constant)
names can never be heard. All BGM plays on player 0 (`PLAYER_BGM`); all 126
sequences have player 0 in their INFO record.

**Sound effects.** `Sound_LoadScene` reloads the scene's own `.lev` file
(`File_LoadAlloc`), skips the asset list and takes the second list (the
sound-effect IDs, see the `.lev` section). An ID is kept unless the scene's
*deps* object lists it in its list 1. `Sound_LoadSeArcReducedBank`
(`0x0201CA00`) then sets bit `se` of the 512-bit set `0x020D0474`
(`SeLoaded_Set`) for each kept ID, walks each kept sequence with
`Seq_ScanPrograms` (`0x0201CCDC`, follows `0x93` open-track, `0x94` jump
and `0x95` call, collects `0x81` program changes), and builds a copy of
`BANK_SE` holding only those instruments, renumbering the program changes
in the loaded `SEQ_SE` data. `Sound_PlaySEEx` (`0x0201D9D8`) and
`Sound_PlaySE3DEx` (`0x0201DB3C`) return 0 at once when
`SeLoaded_IsSet(se)` is false. So **an effect that is in no reachable
`.lev` list is never playable**, whatever the code passes. Effects play
through `SeSlot_Play` (`0x0201B404`) on players `0x10 + slot` (16 slots),
not on the player number stored in the `SEQ_SE` records (1 for all 291).

**The `.lev` second list and the deps lists.** The second
list of a `.lev` file is not ignored: `Sound_LoadScene` is its reader. And
the deps lists are *exclusion* lists: `AssetDeps_Lacks` (`0x0200D8E4`)
returns **nonzero when the ID is absent** (`BSearch32` gives a negative
index), and both `AssetSet_ReadAll` and `Sound_LoadScene` keep an ID only
in that case. The deps builders confirm it: `RaceDeps_Collect` calls
`Vehicle_DeclareAssets` with the mask of vehicles *not* in use
(`~(1 << vehicle) & 7`) and declares mask 7 for characters not in the
race; `Character_DeclareVoiceSounds` adds the hit/laugh effects of those
absent characters, and the only constant list-1 IDs (12-22, 221, 222, 224,
in `Vehicle_DeclareAssets`) are the engine sounds of unused vehicles.
Scenes without a deps object (front end, ESRB; `LEVEL_RESULTS` has
`ResultsDeps`) load their whole list; races, battles, Wish Races, hubs,
bosses and cutscenes have `RaceDeps`/`HubDeps`/`BossDeps`/`CutsceneDeps`.

The `.lev` lists are also not empty for menus and cutscenes: the front-end
manifests list 7-41 effects (only `ESRB_SCREEN` has none); of the 52
cutscene scenes, 27 list exactly one effect, `SE_egg_pickup` (207, the
text-box sound of `MessageBox_StateShowPage`), 5 none, and the 20 boss / Wizpig /
balloon-win / player-lose cutscenes list a full race set (82-137 effects).

## Counts

| kind | entries | used | unused |
|---|---|---|---|
| sequences | 126 | 116 (preloaded by some scene and played) | **10** |
| `SEQ_SE` effects | 291 | 234 (loaded and played) | **57**: 40 never loaded (one of them, `SE_pillow_hit`, is still called by code), 17 loaded but never played |
| banks | 66 | 55 | **11** (4 referenced by nothing, 7 only by unused tunes) |
| `WAVE_SE` samples | 279 | 220 | **59** (3 in no effect's instrument, 39 only in never-loaded effects, 17 only in loaded-but-never-played effects) |
| `WAVE_BGM` samples | 1004 | 981 | **23** (below; the unused tunes add none) |
| players | 2 | -- (BGM plays on player 0, effects on players 16-31, all with SDK defaults) | **both records** (`PLAYER_BGM`, `PLAYER_SE`): `NNS_SndArcPlayerSetup` is never run on this archive |
| groups | 1 | -- | **`GROUP_STATIC`** (empty; no group load in the code) |
| streams | 0 | -- | -- |

How it was checked: `RootScene_Update`'s field selection was replayed on
all 198 `SceneDef`s (read from the module images; `config/usa/scenes.json`)
-- 116 distinct sequences come out, and every `Music_Start` /
`Music_Request` call site was traced to one of those fields (no call passes
any other constant except -1 and 68). Effect use: the second lists of the
129 `.lev` files named by the scene table (all of them exist except the 20
`reverse_btc_*` ones) give 251 distinct effects; their union was compared
with (a) constants passed to `Sound_PlaySE`/`PlaySE3D`/`PlaySEEx`/`PlaySE3DEx`
(278 call sites, plus `SeSlot_Play`'s single caller `Sound_PlaySEEx`; a
forward register evaluation resolves 233, and the other 42 game call sites
were traced by hand to tables, placement fields or `RNG`-indexed constant
sets -- see "Loaded but never played" in the effect notes), (b) the
tables those calls index (listed below), (c) placement records of type
`0x59` (`AmbientSoundEmitter`, effect at `+0x14`). Samples: each effect's
program set (as `Seq_ScanPrograms` computes it) mapped through the
`BANK_SE` instrument records (single, drum set and key split) to `WAVE_SE`
indices; BGM banks as in `tools/sdat.py unused`.

Tables of effect IDs found in the code (beyond plain constants):

| table | contents | read by |
|---|---|---|
| `0x020981E8` (ARM9) | 13 characters x 6 `u32`: hit 1-3, laugh 1-3 (Taj: one laugh three times) | `Character_GetRandomVoiceSound` (from `Racer_ProcessHitFlags`, `Racer_OnWallCrash`, `RaceScene_UpdateRace`), `Character_DeclareVoiceSounds` |
| `0x02098D04 +0x18` (ARM9) | per character (0x34 bytes): the "Hi, I'm ..." line (`SE_HiImDiddy` ... `SE_ImTT`, `SE_Taj_HelloThereImTaj`, `SE_I_Am_Wizpig`) | `CharacterSelectScene_Update`, `MpCharacterPage_Update` |
| `0x020FF4B0` (ov02) | 3 track tables (count, pointer); 0x2C-byte entries, `+0x0E` the name line: 24 tracks, 4 arenas, 6 worlds | `TrackSelectScene_OnTrackChosen`, `MpTrackPage_Update` |
| switch in `HubVoice_PlaySceneName` (ov01) | 5 worlds and 20 N64 tracks | `HubVoice_PlaySceneName` (`0x020E4F08`, hub) |
| `0x02096D20` (ARM9) | 3 x 12 bytes: car engine `SE_eng_01`, `SE_chevy_eng_02`, `SE_chevy_eng_03` | `CarRacer_UpdateEngineSound` (via racer `+0x104C`) |
| `0x02097604` (ARM9) | plane engine `SE_by_plane_02`-`04` | `PlaneRacer_UpdateEngineSound` |
| `0x020F8414` (ov00) | `SE_bat_pickup1`-`5` | `BattleEgg_AttachToRacer`, `TussleToken_AttachToRacer` |
| `CustomSound_GetDefaultSE` (`0x02040AB8`) | 7, 8, 205, 10, 11: the five effects a recorded voice can replace (`SeOverride_Register`) | `RaceScene_Ctor`, `TokenTussleScene_Ctor`, `RaceFinish_Update`, `SoundRecorder_StatePlay` |
| ov03 `0x020EF9C8` ... `0x020EFDDC` | boss hit lines `_02`/`_03` (the `_01` line and the boss laugh are constants in each `*Boss_Vfunc3C`); Wizpig laughs `0x020EFD70`/`0x020EFE84` | `*Boss_PlayRandomHitVoice`, `*Boss_Vfunc3C` |

## Sequences

116 of the 126 sequences are preloaded by some scene and every field that
preloads them is played by the code named above. An earlier version of
this page listed 14 "not selected" tunes; four of them are in fact used: `TUNE_TAJ_LITE` (hub
constant), `TUNE_BATTLE_END` (battle scenes `+0x0C`), `TUNE_WIZPIG_START`
(Wizpig `+0x1C`) and `TUNE_BOSS_FINISH` (boss `+0x1E`). Scene columns are
scene IDs; `0x65`-`0x78` (reverse BTC) have no level file and never run,
but every tune they name is also named by a reachable scene.

| # | name | bank | bytes | preloaded by scenes | status |
|---|---|---|---|---|---|
| 0 | `TUNE_BLANK` | 38 | 36 | -- | **unused** |
| 1 | `TUNE_LOBBY` | 2 | 2912 | `0x11`, `0x79`-`0x7D` | used |
| 2 | `TUNE_PLAYER_SELECT_LITE` | 3 | 9728 | `0x0A`-`0x0D`, `0x14` | used |
| 3 | `TUNE_TICK_TOCK` | 4 | 3124 | `0x8A` | used |
| 4 | `TUNE_DKR_INTRO` | 5 | 15992 | `0x09` | used |
| 5 | `TUNE_BOSS` | 6 | 9096 | `0x84`-`0x87` | used |
| 6 | `TUNE_INDI_TENT` | 24 | 9260 | `0x7F` | used |
| 7 | `TUNE_BALOON_FANFARE` | 8 | 3252 | `0x92` | used |
| 8 | `TUNE_BIG_DOOR` | 9 | 2728 | -- | **unused** |
| 9 | `TUNE_BOSS_TALK` | 10 | 2164 | -- | **unused** |
| 10 | `TUNE_JUNGLE_ONE` | 11 | 8316 | `0xB7` | used |
| 11 | `TUNE_WIZPIG_RACE` | 12 | 8488 | `0x88`-`0x89` | used |
| 12 | `TUNE_BOSS_INFO` | 14 | 2552 | `0x9F`, `0xA2`, `0xA5`, `0xA7` | used |
| 13 | `TUNE_BOSS_LOSE` | 15 | 2072 | `0x9E`, `0xA1`, `0xA4`, `0xBB` | used |
| 14 | `TUNE_CONGA_PARTY2` | 17 | 5944 | -- | **unused** |
| 15 | `TUNE_CONGA_1` | 18 | 9808 | -- | **unused** |
| 16 | `TUNE_END_SEQUENCE` | 19 | 5480 | -- | **unused** |
| 17 | `TUNE_DINO_CLOUDS` | 20 | 7452 | `0x8B` | used |
| 18 | `TUNE_ANCIENT_LAKE_LITE` | 21 | 4632 | `0x15`, `0x29`, `0x3D`, `0x51`, `0x65` | used |
| 19 | `TUNE_ANCIENT_LAKE_FINISH` | 21 | 772 | `0x15`, `0x29`, `0x3D`, `0x51` | used |
| 20 | `TUNE_ANCIENT_LAKE_REPLAY` | 21 | 4720 | `0x15`, `0x29`, `0x3D`, `0x51` | used |
| 21 | `TUNE_FOSSIL_CANYON_LITE` | 22 | 9172 | `0x16`, `0x2A`, `0x3E`, `0x52`, `0x66` | used |
| 22 | `TUNE_FOSSIL_CANYON_FINISH` | 22 | 900 | `0x16`, `0x2A`, `0x3E`, `0x52` | used |
| 23 | `TUNE_FOSSIL_CANYON_REPLAY` | 22 | 4936 | `0x16`, `0x2A`, `0x3E`, `0x52` | used |
| 24 | `TUNE_JUNGLE_FALLS_LITE` | 23 | 9292 | `0x17`, `0x2B`, `0x3F`, `0x53`, `0x67` | used |
| 25 | `TUNE_JUNGLE_FALLS_FINISH` | 23 | 780 | `0x17`, `0x2B`, `0x3F`, `0x53` | used |
| 26 | `TUNE_JUNGLE_FALLS_REPLAY` | 23 | 5548 | `0x17`, `0x2B`, `0x3F`, `0x53` | used |
| 27 | `TUNE_HOT_TOP_LITE` | 24 | 7532 | `0x18`, `0x2C`, `0x40`, `0x54`, `0x68` | used |
| 28 | `TUNE_HOT_TOP_FINISH` | 24 | 1028 | `0x18`, `0x2C`, `0x40`, `0x54` | used |
| 29 | `TUNE_HOT_TOP_REPLAY` | 24 | 4720 | `0x18`, `0x2C`, `0x40`, `0x54` | used |
| 30 | `TUNE_EVERFROST_LITE` | 25 | 9668 | `0x19`, `0x2D`, `0x41`, `0x55`, `0x69`, `0x6B` | used |
| 31 | `TUNE_EVERFROST_FINISH` | 25 | 852 | `0x19`, `0x2D`, `0x41`, `0x55` | used |
| 32 | `TUNE_EVERFROST_REPLAY` | 25 | 4720 | `0x19`, `0x2D`, `0x41`, `0x55` | used |
| 33 | `TUNE_WALRUS_COVE_LITE` | 26 | 8580 | `0x1A`, `0x2E`, `0x42`, `0x56`, `0x6A` | used |
| 34 | `TUNE_WALRUS_COVE_FINISH` | 26 | 744 | `0x1A`, `0x2E`, `0x42`, `0x56` | used |
| 35 | `TUNE_WALRUS_COVE_REPLAY` | 26 | 4724 | `0x1A`, `0x2E`, `0x42`, `0x56` | used |
| 36 | `TUNE_FROSTY_VILLAGE_LITE` | 27 | 11068 | `0x1C`, `0x30`, `0x44`, `0x58`, `0x6C` | used |
| 37 | `TUNE_FROSTY_VILLAGE_FINISH` | 27 | 1208 | `0x1C`, `0x30`, `0x44`, `0x58` | used |
| 38 | `TUNE_FROSTY_VILLAGE_REPLAY` | 27 | 4724 | `0x1C`, `0x30`, `0x44`, `0x58` | used |
| 39 | `TUNE_CRESENT_ISLE_LITE` | 28 | 8736 | `0x1F`, `0x33`, `0x47`, `0x5B`, `0x6F` | used |
| 40 | `TUNE_CRESENT_ISLE_FINISH` | 28 | 1212 | `0x1F`, `0x33`, `0x47`, `0x5B` | used |
| 41 | `TUNE_CRESENT_ISLE_REPLAY` | 28 | 4724 | `0x1F`, `0x33`, `0x47`, `0x5B` | used |
| 42 | `TUNE_GREENWOOD_LITE` | 29 | 7216 | `0x22`, `0x36`, `0x4A`, `0x5E`, `0x72`-`0x73` | used |
| 43 | `TUNE_GREENWOOD_FINISH` | 29 | 1208 | `0x22`, `0x36`, `0x4A`, `0x5E` | used |
| 44 | `TUNE_GREENWOOD_REPLAY` | 29 | 4724 | `0x22`, `0x36`, `0x4A`, `0x5E` | used |
| 45 | `TUNE_HAUNTED_WOODS_LITE` | 30 | 12328 | `0x24`, `0x38`, `0x4C`, `0x60`, `0x74` | used |
| 46 | `TUNE_HAUNTED_WOODS_FINISH` | 30 | 1212 | `0x24`, `0x38`, `0x4C`, `0x60` | used |
| 47 | `TUNE_HAUNTED_WOODS_REPLAY` | 30 | 4724 | `0x24`, `0x38`, `0x4C`, `0x60` | used |
| 48 | `TUNE_DARK_MOON_LITE` | 31 | 8936 | `0x26`, `0x3A`, `0x4E`, `0x62`, `0x76` | used |
| 49 | `TUNE_DARK_MOON_FINISH` | 31 | 1212 | `0x26`, `0x3A`, `0x4E`, `0x62` | used |
| 50 | `TUNE_DARK_MOON_REPLAY` | 31 | 4724 | `0x26`, `0x3A`, `0x4E`, `0x62` | used |
| 51 | `TUNE_SPACE_PORT_LITE` | 32 | 9768 | `0x25`, `0x39`, `0x4D`, `0x61`, `0x77` | used |
| 52 | `TUNE_SPACE_PORT_FINISH` | 32 | 1208 | `0x25`, `0x39`, `0x4D`, `0x61` | used |
| 53 | `TUNE_SPACE_PORT_REPLAY` | 32 | 4728 | `0x25`, `0x39`, `0x4D`, `0x61` | used |
| 54 | `TUNE_BOULDER_LITE` | 33 | 4276 | `0x21`, `0x35`, `0x49`, `0x5D`, `0x71` | used |
| 55 | `TUNE_BOULDER_FINISH` | 33 | 1208 | `0x21`, `0x35`, `0x49`, `0x5D` | used |
| 56 | `TUNE_BOULDER_REPLAY` | 33 | 4724 | `0x21`, `0x35`, `0x49`, `0x5D` | used |
| 57 | `TUNE_STAR_CITY_LITE` | 34 | 10312 | `0x28`, `0x3C`, `0x50`, `0x64`, `0x78` | used |
| 58 | `TUNE_STAR_CITY_FINISH` | 34 | 1208 | `0x28`, `0x3C`, `0x50`, `0x64` | used |
| 59 | `TUNE_STAR_CITY_REPLAY` | 34 | 4724 | `0x28`, `0x3C`, `0x50`, `0x64` | used |
| 60 | `TUNE_WHALE_BAY_LITE` | 35 | 16220 | `0x1D`, `0x31`, `0x45`, `0x59`, `0x6D` | used |
| 61 | `TUNE_WHALE_BAY_FINISH` | 35 | 1208 | `0x1D`, `0x31`, `0x45`, `0x59` | used |
| 62 | `TUNE_WHALE_BAY_REPLAY` | 35 | 4824 | `0x1D`, `0x31`, `0x45`, `0x59` | used |
| 63 | `TUNE_BATTLE_LITE` | 36 | 16836 | `0x80`-`0x83` | used |
| 64 | `TUNE_NEW_SPACE` | 37 | 8032 | `0x27`, `0x3B`, `0x4F`, `0x63`, `0x75` | used |
| 65 | `TUNE_NEW_SPACE_FINISH` | 37 | 1208 | `0x27`, `0x3B`, `0x4F`, `0x63` | used |
| 66 | `TUNE_NEW_SPACE_REPLAY` | 37 | 4824 | `0x27`, `0x3B`, `0x4F`, `0x63` | used |
| 67 | `TUNE_CENTRAL_LITE` | 39 | 4952 | `0x7E` | used |
| 68 | `TUNE_TAJ_LITE` | 39 | 5220 | `0x7E` | used |
| 69 | `TUNE_BEACH_CLOUDS` | 40 | 8588 | `0x8C` | used |
| 70 | `TUNE_ICE_CLOUDS` | 41 | 8148 | `0x8D` | used |
| 71 | `TUNE_FOREST_CLOUDS` | 42 | 7936 | `0x8E` | used |
| 72 | `TUNE_DK_JUNGLE_LITE` | 43 | 6720 | `0xC0`, `0xC4`, `0xC8` | used |
| 73 | `TUNE_DK_JUNGLE_REPLAY` | 43 | 4692 | `0xC0`, `0xC4`, `0xC8` | used |
| 74 | `TUNE_DK_JUNGLE_FINISH` | 43 | 884 | `0xC0`, `0xC4`, `0xC8` | used |
| 75 | `TUNE_DK_JUNGLE2_LITE` | 44 | 6184 | `0xC1`, `0xC5`, `0xC9` | used |
| 76 | `TUNE_DK_JUNGLE2_REPLAY` | 44 | 4692 | `0xC1`, `0xC5`, `0xC9` | used |
| 77 | `TUNE_DK_JUNGLE2_FINISH` | 44 | 884 | `0xC1`, `0xC5`, `0xC9` | used |
| 78 | `TUNE_RESULTS` | 45 | 4488 | `0x13` | used |
| 79 | `TUNE_PLAYER_SELECT_EX` | 47 | 10560 | `0x0E`, `0x12` | used |
| 80 | `TUNE_DK_JUNGLE3_LITE` | 46 | 7204 | `0xC2`, `0xC6`, `0xCA` | used |
| 81 | `TUNE_DK_JUNGLE3_REPLAY` | 46 | 4692 | `0xC2`, `0xC6`, `0xCA` | used |
| 82 | `TUNE_DK_JUNGLE3_FINISH` | 46 | 884 | `0xC2`, `0xC6`, `0xCA` | used |
| 83 | `TUNE_DOOR_CLSD` | 2 | 464 | -- | **unused** |
| 84 | `TUNE_BOSS_RHM` | 48 | 3228 | `0x93`, `0x95`, `0x9D`, `0xA0`, `0xA3`, `0xA6`, `0xA8`, `0xB1`-`0xB4` | used |
| 85 | `TUNE_FMV01_STORY` | 49 | 15968 | `0x91` | used |
| 86 | `TUNE_BATTLE_END` | 36 | 1304 | `0x80`-`0x83` | used |
| 87 | `TUNE_FMV02_TAJ_ENTR` | 50 | 5124 | `0x96` | used |
| 88 | `TUNE_FMV03_TAJ_TALK` | 51 | 7168 | -- | **unused** |
| 89 | `TUNE_FMV04_START_SEQ` | 52 | 5308 | `0x90` | used |
| 90 | `TUNE_FMV05_KEY` | 53 | 1088 | `0x97`-`0x9A`, `0xBC`-`0xBF` | used |
| 91 | `TUNE_FMV06_AMULET` | 54 | 1312 | `0x9B`, `0xA9`-`0xB0`, `0xCD`-`0xD0` | used |
| 92 | `TUNE_FMV07_WIZ_YAWN` | 55 | 72 | `0xB5` | used |
| 93 | `TUNE_WIZPIG_ULOSE` | 56 | 488 | `0xB6` | used |
| 94 | `TUNE_LIGHT_HOUSE` | 57 | 1768 | `0x9C` | used |
| 95 | `TUNE_FMV10_PARTY_SCENE` | 58 | 5832 | `0x94` | used |
| 96 | `TUNE_BEACH_02a` | 59 | 8340 | -- | **unused** |
| 97 | `TUNE_BEACH02_REPLAY` | 59 | 5372 | `0x1E`, `0x32`, `0x46`, `0x5A` | used |
| 98 | `TUNE_BEACH02_FINISH` | 59 | 788 | `0x1E`, `0x32`, `0x46`, `0x5A` | used |
| 99 | `TUNE_BEACH_02` | 59 | 8340 | `0x1E`, `0x32`, `0x46`, `0x5A` | used |
| 100 | `TUNE_WIZPIGCRASH` | 60 | 2404 | `0xB8` | used |
| 101 | `TUNE_FINAL_PARTY` | 61 | 8576 | `0xB9`-`0xBA` | used |
| 102 | `TUNE_BEACH_03` | 62 | 9536 | `0x20`, `0x34`, `0x48`, `0x5C` | used |
| 103 | `TUNE_BEACH03_REPLAY` | 62 | 5372 | `0x20`, `0x34`, `0x48`, `0x5C` | used |
| 104 | `TUNE_BEACH03_FINISH` | 62 | 788 | `0x20`, `0x34`, `0x48`, `0x5C` | used |
| 105 | `TUNE_WIZPIG_START` | 12 | 904 | `0x88`-`0x89` | used |
| 106 | `TUNE_WIZPIG_FINISH` | 12 | 1180 | `0x88`-`0x89` | used |
| 107 | `TUNE_BOSS_FINISH` | 6 | 1180 | `0x84`-`0x87` | used |
| 108 | `TUNE_DINO_CLOUDS_FINSH` | 20 | 1220 | `0x8B` | used |
| 109 | `TUNE_BEACH_CLOUDS_FINSH` | 40 | 1220 | `0x8C` | used |
| 110 | `TUNE_ICE_CLOUDS_FINSH` | 41 | 1220 | `0x8D` | used |
| 111 | `TUNE_FOREST_CLOUDS_FINSH` | 42 | 1220 | `0x8E` | used |
| 112 | `TUNE_WIZPIG_START2` | 12 | 904 | -- | **unused** |
| 113 | `TUNE_DINO_CLOUDS_REPLAY` | 20 | 4836 | `0x8B` | used |
| 114 | `TUNE_BEACH_CLOUDS_REPLAY` | 40 | 4836 | `0x8C` | used |
| 115 | `TUNE_ICE_CLOUDS_REPLAY` | 41 | 4836 | `0x8D` | used |
| 116 | `TUNE_FOREST_CLOUDS_REPLAY` | 42 | 4836 | `0x8E` | used |
| 117 | `TUNE_WINDMILL` | 63 | 12476 | `0x23`, `0x37`, `0x4B`, `0x5F` | used |
| 118 | `TUNE_WINDMILL_FINISH` | 63 | 1168 | `0x23`, `0x37`, `0x4B`, `0x5F` | used |
| 119 | `TUNE_WINDMILL_REPLAY` | 63 | 5300 | `0x23`, `0x37`, `0x4B`, `0x5F` | used |
| 120 | `TUNE_ICE_04` | 64 | 7700 | `0x1B`, `0x2F`, `0x43`, `0x57` | used |
| 121 | `TUNE_ICE_FINISH` | 64 | 1108 | `0x1B`, `0x2F`, `0x43`, `0x57` | used |
| 122 | `TUNE_ICE_REPLAY` | 64 | 5628 | `0x1B`, `0x2F`, `0x43`, `0x57` | used |
| 123 | `TUNE_JUNG_04` | 65 | 7144 | `0xC3`, `0xC7`, `0xCB` | used |
| 124 | `TUNE_JUNG_FINISH` | 65 | 1220 | `0xC3`, `0xC7`, `0xCB` | used |
| 125 | `TUNE_JUNG_REPLAY` | 65 | 4864 | `0xC3`, `0xC7`, `0xCB` | used |

Notable names: the DS-only courses use `TUNE_DK_JUNGLE*`, `TUNE_DK_JUNGLE2*`,
`TUNE_DK_JUNGLE3*`, `TUNE_BEACH_02*`, `TUNE_BEACH_03*`, `TUNE_WINDMILL*`,
`TUNE_ICE_*`, `TUNE_JUNG_*`; cutscene music is `TUNE_FMV01_STORY` ..
`TUNE_FMV10_PARTY_SCENE` (FMV numbers 08 and 09 are missing from the
list); `TUNE_BLANK` is a 36-byte empty sequence.

Of the 10 unused entries, two carry no data of their own:
`TUNE_BEACH_02a` (96) points to the same file as `TUNE_BEACH_02` (99, FAT
file 92; volume 90 instead of 100) and `TUNE_WIZPIG_START2` (112) to the
same file as `TUNE_WIZPIG_START` (105, file 98, identical record). The
other eight have their own sequence data: `TUNE_BLANK`, `TUNE_BIG_DOOR`,
`TUNE_BOSS_TALK`, `TUNE_CONGA_PARTY2`, `TUNE_CONGA_1`,
`TUNE_END_SEQUENCE`, `TUNE_DOOR_CLSD`, `TUNE_FMV03_TAJ_TALK`. (Other
shared files: the three DK Island REPLAY tunes 73/76/81 are one file, so
are the FINISH tunes 74/77/82, and `TUNE_BEACH02_*`/`TUNE_BEACH03_*`
REPLAY and FINISH pairs.)

Unused code with it: `MusicChangeAction` (`Execute` `0x0201D240` =
`Music_Request(+0x10 seq, ...)`) is a zone action that would switch the
music on entering a trigger zone, but its vtable `0x02095FA8` is
referenced by nothing, so no such action is ever built; music zones from
placements (`MusicZone_CreateFromPlacements`, type `0x64`) only create
`TrackVolumeAction`s. So there is no path by which a zone could start one
of the unused tunes either.

## Banks

`BANK_SE` is used through the per-scene reduced copy. A sequence's bank is
loaded with it, so a bank is used iff a used sequence names it. The
samples of the seven banks reached only through unused tunes are all
shared with live banks: the dead tunes add no unreachable sample to the
23 unused `WAVE_BGM` samples listed under "Wave archive samples".

| # | name | sequences | status |
|---|---|---|---|
| 0 | `BANK_SE` | `SEQ_SE` (all 291) | used (SE: reduced per scene) |
| 1 | `BANK_BGM` | -- | **unused** (nothing) |
| 2 | `BANK_LOBBY` | 1, 83 | used |
| 3 | `BANK_PLAYER_SELECT_LITE` | 2 | used |
| 4 | `BANK_TICK_TOCK` | 3 | used |
| 5 | `BANK_DKR_INTRO` | 4 | used |
| 6 | `BANK_BOSS` | 5, 107 | used |
| 7 | `BANK_GENERIC` | -- | **unused** (nothing) |
| 8 | `BANK_BALOON_FANFARE` | 7 | used |
| 9 | `BANK_BIG_DOOR` | 8 | **unused** (only unused tunes) |
| 10 | `BANK_BOSS_TALK` | 9 | **unused** (only unused tunes) |
| 11 | `BANK_JUNGLE_ONE` | 10 | used |
| 12 | `BANK_WIZPIG_RACE` | 11, 105, 106, 112 | used |
| 13 | `BANK_BOSS_DEFEAT` | -- | **unused** (nothing) |
| 14 | `BANK_BOSS_INFO` | 12 | used |
| 15 | `BANK_BOSS_LOSE` | 13 | used |
| 16 | `BANK_BOSS_WIN` | -- | **unused** (nothing) |
| 17 | `BANK_CONGA_PARTY2` | 14 | **unused** (only unused tunes) |
| 18 | `BANK_CONGA_1` | 15 | **unused** (only unused tunes) |
| 19 | `BANK_END_SEQUENCE` | 16 | **unused** (only unused tunes) |
| 20 | `BANK_DINO_CLOUDS` | 17, 108, 113 | used |
| 21 | `BANK_ANCIENT_LAKE_LITE` | 18, 19, 20 | used |
| 22 | `BANK_FOSSIL_CANYON_LITE` | 21, 22, 23 | used |
| 23 | `BANK_JUNGLE_FALLS_LITE` | 24, 25, 26 | used |
| 24 | `BANK_HOT_TOP_LITE` | 6, 27, 28, 29 | used |
| 25 | `BANK_EVERFROST_LITE` | 30, 31, 32 | used |
| 26 | `BANK_WALRUS_COVE_LITE` | 33, 34, 35 | used |
| 27 | `BANK_FROSTY_VILLAGE_LITE` | 36, 37, 38 | used |
| 28 | `BANK_CRESENT_ISLE_LITE` | 39, 40, 41 | used |
| 29 | `BANK_GREENWOOD_LITE` | 42, 43, 44 | used |
| 30 | `BANK_HAUNTED_WOODS_LITE` | 45, 46, 47 | used |
| 31 | `BANK_DARK_MOON_LITE` | 48, 49, 50 | used |
| 32 | `BANK_SPACE_PORT_LITE` | 51, 52, 53 | used |
| 33 | `BANK_BOULDER_LITE` | 54, 55, 56 | used |
| 34 | `BANK_STAR_CITY_LITE` | 57, 58, 59 | used |
| 35 | `BANK_WHALE_BAY_LITE` | 60, 61, 62 | used |
| 36 | `BANK_BATTLE_LITE` | 63, 86 | used |
| 37 | `BANK_NEW_SPACE` | 64, 65, 66 | used |
| 38 | `BANK_BLANK` | 0 | **unused** (only unused tunes) |
| 39 | `BANK_CENTRAL_LITE` | 67, 68 | used |
| 40 | `BANK_BEACH_CLOUDS` | 69, 109, 114 | used |
| 41 | `BANK_ICE_CLOUDS` | 70, 110, 115 | used |
| 42 | `BANK_FOREST_CLOUDS` | 71, 111, 116 | used |
| 43 | `BANK_JUNGLE_LITE` | 72, 73, 74 | used |
| 44 | `BANK_JUNGLE2_LITE` | 75, 76, 77 | used |
| 45 | `BANK_RESULTS` | 78 | used |
| 46 | `BANK_JUNGLE3_LITE` | 80, 81, 82 | used |
| 47 | `BANK_PLAYER_SELECT_EX` | 79 | used |
| 48 | `BANK_BOSS_RHM` | 84 | used |
| 49 | `BANK_FMV01_STORY` | 85 | used |
| 50 | `BANK_FMV02_TAJ_ENTR` | 87 | used |
| 51 | `BANK_FMV03_TAJ_TALK` | 88 | **unused** (only unused tunes) |
| 52 | `BANK_FMV04_START_SEQ` | 89 | used |
| 53 | `BANK_FMV05_KEY` | 90 | used |
| 54 | `BANK_FMV06_AMULET` | 91 | used |
| 55 | `BANK_FMV07_WIZ_YAWN` | 92 | used |
| 56 | `BANK_WIZPIG_ULOSE` | 93 | used |
| 57 | `BANK_LIGHT_HOUSE` | 94 | used |
| 58 | `BANK_FMV10_PARTY_SCENE` | 95 | used |
| 59 | `BANK_BEACH_02` | 96, 97, 98, 99 | used |
| 60 | `BANK_WIZPIGCRASH` | 100 | used |
| 61 | `BANK_FINAL_PARTY` | 101 | used |
| 62 | `BANK_BEACH_03` | 102, 103, 104 | used |
| 63 | `BANK_WINDMILL` | 117, 118, 119 | used |
| 64 | `BANK_ICE_04` | 120, 121, 122 | used |
| 65 | `BANK_JUNG_04` | 123, 124, 125 | used |

## Sound effects (`SEQ_SE`)

All 291 records use bank 0 (`BANK_SE`), player 1, channel priority 96,
player priority 64; no two share data. Only the bank is taken from the
record: `SeSlot_Play` passes the player (`0x10 + slot`) and the player
priority explicitly. "Loaded by" counts the reachable
`.lev` lists that contain the ID (names given when 3 or fewer); "played
by" is the code that passes the ID (constant or table, see above; a `+n`
means more callers). Both kinds of **unused** are proven: "never loaded"
effects cannot sound because `Sound_PlaySEEx`/`PlaySE3DEx` refuse them;
"loaded, never played" effects are loaded but no path that reaches
`SeSlot_Play` can produce their ID (see the notes below the table).

| # | name | loaded by (reachable `.lev`) | played by | status |
|---|---|---|---|---|
| 0 | `SE_accept_choice` | 87 levels (but race, battle, Wish Race, boss and cutscene scenes drop it again: only 29 keep it, see notes) | -- | **unused** (loaded, never played) |
| 1 | `SE_go_back` | level_fe_track_editor | -- | **unused** (loaded, never played) |
| 2 | `SE_start_record` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 3 | `SE_end_record` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 4 | `SE_text_click` | level_fe_track_editor | `TrackEditorScene_DrawToPoint` | used |
| 5 | `SE_gen_but_01` | central_hub, taj_tent | -- | **unused** (loaded, never played) |
| 6 | `SE_gen_but_03` | 96 levels | `MagicLamp_StateRub`, `Racer_DiscardWeapon`, `Sound_PlayButton3`, +1 | used |
| 7 | `SE_fire_weapon` | 67 levels | `CustomSound_GetDefaultSE`, `Racer_UseWeapon` | used |
| 8 | `SE_hit_by_weapon` | 57 levels | `CustomSound_GetDefaultSE`, `Racer_ProcessHitFlags` | used |
| 9 | `SE_win_race` | 8 levels | -- | **unused** (loaded, never played) |
| 10 | `SE_lose_race` | 33 levels | `CustomSound_GetDefaultSE` | used |
| 11 | `SE_overtake` | 33 levels | `CustomSound_GetDefaultSE`, `RaceScene_UpdateRace` | used |
| 12 | `SE_eng_01` | 66 levels | engine table 0x02096D20 | used |
| 13 | `SE_idle_01` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 14 | `SE_skid_01` | 67 levels | `CarRacer_UpdateEngineSound` | used |
| 15 | `SE_skid_02` | front_end_car | -- | **unused** (loaded, never played) |
| 16 | `SE_chevy_eng_01` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 17 | `SE_chevy_eng_02` | 66 levels | engine table 0x02096D20 | used |
| 18 | `SE_chevy_eng_03` | 67 levels | `CarStartBoost_Update`, `FrontEndScene_OptionsUpdate`, `RaceIntro_UpdateEngineSound`, +1 | used |
| 19 | `SE_chevy_acl_lp` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 20 | `SE_ferr_rev_01` | 67 levels | `FrontEndScene_OptionsUpdate`, `RaceIntro_UpdateEngineSound` | used |
| 21 | `SE_ferr_idle` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 22 | `SE_ferr_eng_01` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 23 | `SE_carve_01` | 18 levels | `CarveRock_UpdateCarveSound`, `IconEditor_UpdateDrawSound`, `RocketExhaust_Start`, +6 | used |
| 24 | `SE_rock_rumble` | 63 levels | `CarveRock_StateRumble`, `HubDoor_Close`, `HubDoor_Open`, +2 | used |
| 25 | `SE_rock_explode` | 5 levels | `BubblerMine_ExplodeWithSound`, `CarveRock_StateExplode` | used |
| 26 | `SE_success` | 64 levels | `AutopilotEffect_StateTiming`, `CarveRock_StateCarving`, `MagnaMissileEffect_StateWaitTouch`, +7 | used |
| 27 | `SE_fail` | 96 levels | `AutopilotEffect_StateTiming`, `CarveRock_StateCarving`, `CharacterSelectScene_Update`, +11 | used |
| 28 | `SE_creak` | 7 levels | `PalmCatapult_Aim`, `ShakeProp_StateRub` | used |
| 29 | `SE_boing` | central_hub | `PalmCatapult_Aim` | used |
| 30 | `SE_nut_hit` | central_hub | `Coconut_Fly` | used |
| 31 | `SE_wall_debris` | 58 levels | `BlueySnowball_RollAlongPath`, `BreakableWall_PlayBreakSound`, `HubCrackedWall_StateBreak`, +4 | used |
| 32 | `SE_bell` | 4 levels | `HangingBell_OnHit` | used |
| 33 | `SE_db_wind_up` | 4 levels | `Drawbridge_Update` | used |
| 34 | `SE_chain_hit` | 59 levels | `HangingBell_OnHit`, `Racer_PlayChainHitSE` | used |
| 35 | `SE_key_01` | 84 levels | `BalloonChallengeScene_StatePlay`, `BalloonChallengeScene_StateResults`, `BattleKey_OnRacerHit`, +4 | used |
| 36 | `SE_wood_wobble` | 66 levels | `ShakeProp_StateWobble`, `ShakeTree_StateWobble` | used |
| 37 | `SE_flame_out` | 12 levels | `BlowOutTorch_FlameOut`, `SmokeyFireball_Init`, `SmokeyFireball_OnCollide` | used |
| 38 | `SE_pillow_hit` | none (only sfxtestlevel) | `Cushion_OnCollide` | **silent** (played, never loaded) |
| 39 | `SE_vase_smash` | taj_tent | `TentVase_OnHit` | used |
| 40 | `SE_rub_01` | taj_tent | `MagicLamp_UpdateRubSound` | used |
| 41 | `SE_collect_bal01` | 54 levels | `Racer_CollectBalloon` | used |
| 42 | `SE_collect_bal02` | 54 levels | `Racer_CollectBalloon` | used |
| 43 | `SE_collect_bal03` | 54 levels | `Racer_CollectBalloon` | used |
| 44 | `SE_select` | 95 levels | `Sound_PlaySelect`, `WishesScene_SoundRecorderUpdate` | used |
| 45 | `SE_banana` | 53 levels | `Banana_Collected`, `TouchBanana_Collect` | used |
| 46 | `SE_zipper_01` | 66 levels | `AutopilotEffect_Start`, `AutopilotEffect_StateSuccess`, `RaceStartBoost_PlaySound`, +1 | used |
| 47 | `SE_fire_missile` | 54 levels | `MagnaMissile_Init`, `Missile_Init`, `SalvoRocket_LaunchAtTarget` | used |
| 48 | `SE_laser_shot_02` | 8 levels | `LaserEmitter_Update`, `LaserSpaceship_FireLasers` | used |
| 49 | `SE_homing_missile_02` | 54 levels | `HomingMissile_Update`, `SeekerMissile_StartLoopSound` | used |
| 50 | `SE_oil_spill` | 59 levels | `IconEditor_StateEdit`, `OilSlick_Init`, `Racer_ProcessHitFlags` | used |
| 51 | `SE_oil_spill_02` | 32 levels | `OilSlickB_Init` | used |
| 52 | `SE_lay_mine` | 58 levels | `BubblerMine_Init`, `MineB_Init`, `Mine_Init` | used |
| 53 | `SE_bal_pop` | 75 levels | `BubbleTrap_Pop`, `BubblerBubbleTrap_Pop`, `BubblerBubbleTrap_StatePop`, +2 | used |
| 54 | `SE_force_field_01` | 56 levels | `RacerAura_Setup` | used |
| 55 | `SE_force_field_02` | 56 levels | `AutopilotPickup_Init`, `RacerAura_Setup` | used |
| 56 | `SE_zipper_big` | 66 levels | `RaceStartBoost_PlaySound`, `Racer_UpdateTrackLaunchers` | used |
| 57 | `SE_bubbles` | 56 levels | `BubblePopSplash_Init`, `BubbleTrap_Init`, `BubblerBoss_StateRun` | used |
| 58 | `SE_splash` | 15 levels | `JumpingFish_Leap` | used |
| 59 | `SE_waterfall` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 60 | `SE_dino_roar` | 6 levels | AmbientSoundEmitter (placements) | used |
| 61 | `SE_dino_step` | 64 levels | `Brontosaurus_Update`, `HubDoor_Update`, `MagnaMissile_Blast`, +2 | used |
| 62 | `SE_ptero_cry` | 9 levels | -- | **unused** (loaded, never played) |
| 63 | `SE_whale` | 4 levels | AmbientSoundEmitter (placements) | used |
| 64 | `SE_ghost` | 4 levels | AmbientSoundEmitter (placements) | used |
| 65 | `SE_scifi_ambi` | forward_star_city, level_balloon_win, level_playerlose | `Monorail_Activate` | used |
| 66 | `SE_monorail` | forward_star_city, level_balloon_win, level_playerlose | -- | **unused** (loaded, never played) |
| 67 | `SE_stone_rumble` | 8 levels | -- | **unused** (loaded, never played) |
| 68 | `SE_aval_01` | 8 levels | `BlueySnowball_UpdateRollSound`, `RollingSnowball_UpdateLoopSound` | used |
| 69 | `SE_lava_flare` | 8 levels | `BillboardProp_Update`, `EliminationFlare_Init` | used |
| 70 | `SE_elec_arc` | 6 levels | AmbientSoundEmitter (placements), `ElectricHazard_UpdateSound`, `ElectricZone_UpdateSound`, +1 | used |
| 71 | `SE_straw_hit` | 4 levels | `Haystack_OnCollide` | used |
| 72 | `SE_croak` | central_hub | `HubFrog_StateHop` | used |
| 73 | `SE_WhaleBay` | level_fe_mp_track_select, level_track_select, sherbet_island | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 74 | `SE_WalrusCove` | level_fe_mp_track_select, level_track_select, snowflake_mountain | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 75 | `SE_Unlucky` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 76 | `SE_TreasureCaves` | level_fe_mp_track_select, level_track_select, sherbet_island | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 77 | `SE_TimeTrailOn` | level_track_select | `TrackSelectScene_InfoPageUpdate` | used |
| 78 | `SE_TimeTrailOff` | level_track_select | `TrackSelectScene_InfoPageUpdate` | used |
| 79 | `SE_StarCity` | future_fun_land, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 80 | `SE_SpacePortAlpha` | future_fun_land, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 81 | `SE_SpaceDustAlley` | future_fun_land, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 82 | `SE_SnowballValley` | level_fe_mp_track_select, level_track_select, snowflake_mountain | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 83 | `SE_SmokeyCastle` | level_fe_mp_track_select | track tables 0x020FF4B0 | used |
| 84 | `SE_PowerUp` | 54 levels | `Racer_CollectBalloon`, `Racer_UpgradeWeaponToMax` | used |
| 85 | `SE_PirateLagoon` | level_fe_mp_track_select, level_track_select, sherbet_island | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 86 | `SE_OK` | none (only arturotestlevel, sfxtestlevel) | -- | **unused** (never loaded) |
| 87 | `SE_NoNoNoWrongWay` | 66 levels | `BossScene_UpdateHud`, `RaceScene_UpdateHud`, `TajRaceChallenge_UpdateChallenge` | used |
| 88 | `SE_WrongWay` | 66 levels | `BossScene_UpdateHud`, `RaceScene_UpdateHud`, `TajRaceChallenge_UpdateChallenge` | used |
| 89 | `SE_LapTwo` | 66 levels | `BossScene_UpdateHud`, `RaceScene_UpdateHud`, `TajRaceChallenge_UpdateChallenge` | used |
| 90 | `SE_KeepGoing` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 91 | `SE_JungleFalls` | dino_domain, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 92 | `SE_ImTT` | 7 levels | Character_GetInfo +0x18 | used |
| 93 | `SE_IciclePyramid` | level_fe_mp_track_select | track tables 0x020FF4B0 | used |
| 94 | `SE_HotTopVolcano` | dino_domain, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 95 | `SE_HiThereImTT` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 96 | `SE_HauntedWoods` | dragon_forest, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 97 | `SE_GreenWoodVillage` | dragon_forest, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 98 | `SE_GoForIt` | none (only arturotestlevel, level_dl_minigames, sfxtestlevel) | -- | **unused** (never loaded) |
| 99 | `SE_Go` | 85 levels | `BalloonIntro_Update`, `BossIntro_Update`, `RaceIntro_Update`, +2 | used |
| 100 | `SE_GetReady` | 85 levels | `BalloonIntro_Update`, `BossIntro_Update`, `RaceIntro_Update`, +2 | used |
| 101 | `SE_FrostyVillage` | level_fe_mp_track_select, level_track_select, snowflake_mountain | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 102 | `SE_FossilCanyon` | dino_domain, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 103 | `SE_FireMountain` | level_fe_mp_track_select | track tables 0x020FF4B0 | used |
| 104 | `SE_Finish` | 85 levels | `BalloonResults_Update`, `BossFinish_Update`, `RaceScene_UpdateHud`, +1 | used |
| 105 | `SE_FinalLap` | 66 levels | `BossScene_UpdateHud`, `RaceScene_UpdateHud`, `TajRaceChallenge_UpdateChallenge` | used |
| 106 | `SE_EverfrostPeak` | level_fe_mp_track_select, level_track_select, snowflake_mountain | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 107 | `SE_DiddyKongRacing` | none (only bentestlevel, sfxtestlevel) | -- | **unused** (never loaded) |
| 108 | `SE_DoubleSpeed` | none (only bentestlevel, sfxtestlevel) | -- | **unused** (never loaded) |
| 109 | `SE_DarkWaterBeech` | level_fe_mp_track_select | track tables 0x020FF4B0 | used |
| 110 | `SE_DarkMoonCaverns` | future_fun_land, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 111 | `SE_CresentIsland` | level_fe_mp_track_select, level_track_select, sherbet_island | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 112 | `SE_BoulderCanyon` | dragon_forest, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 113 | `SE_AncientLake` | dino_domain, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 114 | `SE_YouCanDoThis` | none (only bentestlevel, sfxtestlevel) | -- | **unused** (never loaded) |
| 115 | `SE_WindMillPlains` | dragon_forest, level_fe_mp_track_select, level_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 116 | `SE_TT_OT_01` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 117 | `SE_TT_OT_02` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 118 | `SE_TT_OT_03` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 119 | `SE_TT_Laugh01` | 59 levels | voice table 0x020981E8 | used |
| 120 | `SE_TT_Laugh02` | 59 levels | voice table 0x020981E8 | used |
| 121 | `SE_TT_Laugh03` | 59 levels | voice table 0x020981E8 | used |
| 122 | `SE_TT_Hit01` | 59 levels | voice table 0x020981E8 | used |
| 123 | `SE_TT_Hit02` | 59 levels | voice table 0x020981E8 | used |
| 124 | `SE_TT_Hit03` | 61 levels | voice table 0x020981E8 | used |
| 125 | `SE_TT_Scream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 126 | `SE_HiMyNamesBumper` | character_select, level_fe_1cart_wish, level_fe_mplobby | Character_GetInfo +0x18 | used |
| 127 | `SE_BumperScream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 128 | `SE_BumperHit01` | 59 levels | voice table 0x020981E8 | used |
| 129 | `SE_BumperHit02` | 59 levels | voice table 0x020981E8 | used |
| 130 | `SE_BumperHit03` | 59 levels | voice table 0x020981E8 | used |
| 131 | `SE_BumperLaugh01` | 59 levels | voice table 0x020981E8 | used |
| 132 | `SE_BumperLaugh02` | 59 levels | voice table 0x020981E8 | used |
| 133 | `SE_BumperLaugh03` | 59 levels | voice table 0x020981E8 | used |
| 134 | `SE_HiImDiddy` | 62 levels | Character_GetInfo +0x18 | used |
| 135 | `SE_DiddyScream` | level_fe_wishes | -- | **unused** (loaded, never played) |
| 136 | `SE_DiddyHit01` | 66 levels | voice table 0x020981E8 | used |
| 137 | `SE_DiddyHit02` | 66 levels | voice table 0x020981E8 | used |
| 138 | `SE_DiddyHit03` | 66 levels | voice table 0x020981E8 | used |
| 139 | `SE_DiddyLaugh01` | 66 levels | voice table 0x020981E8 | used |
| 140 | `SE_DiddyLaugh02` | 66 levels | voice table 0x020981E8 | used |
| 141 | `SE_DiddyLaugh03` | 66 levels | voice table 0x020981E8 | used |
| 142 | `SE_HiImDixie` | character_select, level_fe_1cart_wish, level_fe_mplobby | Character_GetInfo +0x18 | used |
| 143 | `SE_DixieScream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 144 | `SE_DixieHit01` | 59 levels | voice table 0x020981E8 | used |
| 145 | `SE_DixieHit02` | 59 levels | voice table 0x020981E8 | used |
| 146 | `SE_DixieHit03` | 59 levels | voice table 0x020981E8 | used |
| 147 | `SE_DixieLaugh01` | 59 levels | voice table 0x020981E8 | used |
| 148 | `SE_DixieLaugh02` | 59 levels | voice table 0x020981E8 | used |
| 149 | `SE_DixieLaugh03` | 59 levels | voice table 0x020981E8 | used |
| 150 | `SE_ImDrumStick` | character_select, level_fe_1cart_wish, level_fe_mplobby | Character_GetInfo +0x18 | used |
| 151 | `SE_DrumScream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 152 | `SE_DrumHit01` | 59 levels | `HubFrog_StateTransformed`, voice table 0x020981E8 | used |
| 153 | `SE_DrumHit02` | 59 levels | voice table 0x020981E8 | used |
| 154 | `SE_DrumHit03` | 59 levels | voice table 0x020981E8 | used |
| 155 | `SE_DrumLaugh01` | 59 levels | voice table 0x020981E8 | used |
| 156 | `SE_DrumLaugh02` | 59 levels | voice table 0x020981E8 | used |
| 157 | `SE_DrumLaugh03` | 59 levels | voice table 0x020981E8 | used |
| 158 | `SE_HiImKrunch` | character_select, level_fe_1cart_wish, level_fe_mplobby | Character_GetInfo +0x18 | used |
| 159 | `SE_KrunchScream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 160 | `SE_KrunchHit01` | 59 levels | voice table 0x020981E8 | used |
| 161 | `SE_KrunchHit02` | 59 levels | voice table 0x020981E8 | used |
| 162 | `SE_KrunchHit03` | 59 levels | voice table 0x020981E8 | used |
| 163 | `SE_KrunchLaugh01` | 59 levels | voice table 0x020981E8 | used |
| 164 | `SE_KrunchLaugh02` | 59 levels | voice table 0x020981E8 | used |
| 165 | `SE_KrunchLaugh03` | 59 levels | voice table 0x020981E8 | used |
| 166 | `SE_HiImPipsi` | character_select, level_fe_1cart_wish, level_fe_mplobby | Character_GetInfo +0x18 | used |
| 167 | `SE_PipsiScream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 168 | `SE_PipsiHit01` | 59 levels | voice table 0x020981E8 | used |
| 169 | `SE_PipsiHit02` | 59 levels | voice table 0x020981E8 | used |
| 170 | `SE_PipsiHit03` | 59 levels | voice table 0x020981E8 | used |
| 171 | `SE_PipsiLaugh01` | 59 levels | voice table 0x020981E8 | used |
| 172 | `SE_PipsiLaugh02` | 59 levels | voice table 0x020981E8 | used |
| 173 | `SE_PipsiLaugh03` | 59 levels | voice table 0x020981E8 | used |
| 174 | `SE_HiImTimber` | character_select, level_fe_1cart_wish, level_fe_mplobby | Character_GetInfo +0x18 | used |
| 175 | `SE_TimberScream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 176 | `SE_TimberHit01` | 59 levels | voice table 0x020981E8 | used |
| 177 | `SE_TimberHit02` | 59 levels | voice table 0x020981E8 | used |
| 178 | `SE_TimberHit03` | 59 levels | voice table 0x020981E8 | used |
| 179 | `SE_TimberLaugh01` | 59 levels | voice table 0x020981E8 | used |
| 180 | `SE_TimberLaugh02` | 59 levels | voice table 0x020981E8 | used |
| 181 | `SE_TimberLaugh03` | 59 levels | voice table 0x020981E8 | used |
| 182 | `SE_HiImTiny` | character_select, level_fe_1cart_wish, level_fe_mplobby | Character_GetInfo +0x18 | used |
| 183 | `SE_TinyScream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 184 | `SE_TinyHit01` | 59 levels | voice table 0x020981E8 | used |
| 185 | `SE_TinyHit02` | 59 levels | voice table 0x020981E8 | used |
| 186 | `SE_TinyHit03` | 59 levels | voice table 0x020981E8 | used |
| 187 | `SE_TinyLaugh01` | 59 levels | voice table 0x020981E8 | used |
| 188 | `SE_TinyLaugh02` | 59 levels | voice table 0x020981E8 | used |
| 189 | `SE_TinyLaugh03` | 59 levels | voice table 0x020981E8 | used |
| 190 | `SE_HelloImTipTop` | 62 levels | Character_GetInfo +0x18 | used |
| 191 | `SE_TipTopScream` | none (only sfxtestlevel) | -- | **unused** (never loaded) |
| 192 | `SE_TipTopHit01` | 59 levels | voice table 0x020981E8 | used |
| 193 | `SE_TipTopHit02` | 59 levels | voice table 0x020981E8 | used |
| 194 | `SE_TipTopHit03` | 59 levels | voice table 0x020981E8 | used |
| 195 | `SE_TipTopLaugh01` | 59 levels | voice table 0x020981E8 | used |
| 196 | `SE_TipTopLaugh02` | 59 levels | voice table 0x020981E8 | used |
| 197 | `SE_TipTopLaugh03` | 59 levels | voice table 0x020981E8 | used |
| 198 | `SE_card_spin` | central_hub | `ScratchCardGame_StateCollect` | used |
| 199 | `SE_un_squash` | 66 levels | `HubFrog_StateFlung`, `HubFrog_UpdateSquash`, `Racer_UpdateSquash` | used |
| 200 | `SE_squash` | 66 levels | `HubFrog_Squash`, `HubFrog_StatePullBack`, `Racer_Squash` | used |
| 201 | `SE_banana_loop` | central_hub | `ScratchCardGame_StatePayout` | used |
| 202 | `SE_cash_register` | central_hub | `ScratchCardGame_StatePayout`, `ScratchCardGame_UpdateBananas` | used |
| 203 | `SE_car_scrape` | 66 levels | `Racer_ToggleScrapeSound`, `TouchPathControl_PlayScrapeSound` | used |
| 204 | `SE_magnet_weapon` | 56 levels | `RacerAura_Setup` | used |
| 205 | `SE_crowd` | 87 levels | `BalloonChallengeScene_StatePlay`, `BalloonResults_Update`, `CustomSound_GetDefaultSE`, +5 | used |
| 206 | `SE_ding_01` | 95 levels | `MagnaMissile_StateFly`, `TajPickupChallenge_UpdateChallenge`, `TajRaceChallenge_UpdateChallenge` | used |
| 207 | `SE_egg_pickup` | 122 levels | `MagnaMissile_UpdateHud`, `MessageBox_StateShowPage` | used |
| 208 | `SE_egg_hatch` | battle_fire_mountain | `BattleEgg_StateHatch` | used |
| 209 | `SE_teleport` | central_hub | `FutureFunLandWarp_Update`, `TajPickupChallenge_UpdateEnding`, `TajRaceChallenge_UpdateEnding`, +4 | used |
| 210 | `SE_egg_fall` | battle_fire_mountain | `BattleEgg_StateFall` | used |
| 211 | `SE_Taj_HelloFriend` | central_hub | `Taj_StateTalk` | used |
| 212 | `SE_Taj_Abracadabra` | central_hub | `Taj_PlayMagicWord` | used |
| 213 | `SE_Taj_AllaKazoo` | central_hub | `Taj_PlayMagicWord` | used |
| 214 | `SE_Taj_AllaKazaam` | central_hub | `Taj_PlayMagicWord` | used |
| 215 | `SE_Taj_HelloThereImTaj` | 4 levels | Character_GetInfo +0x18 | used |
| 216 | `SE_Taj_ComeWithMe` | central_hub | -- | **unused** (loaded, never played) |
| 217 | `SE_Taj_SelectAVehicle` | central_hub | `Taj_StateMenu` | used |
| 218 | `SE_Taj_SelectAChallenge` | central_hub | -- | **unused** (loaded, never played) |
| 219 | `SE_Taj_HowCanIHelpYou` | central_hub, taj_tent | `MagicLamp_StateRub`, `Taj_StateTalk` | used |
| 220 | `SE_Taj_WelcomeIWill` | central_hub | -- | **unused** (loaded, never played) |
| 221 | `SE_hoverc_idle` | 66 levels | `HovercraftRacer_UpdateEngineSound` | used |
| 222 | `SE_hoverc_blades` | 66 levels | `HovercraftRacer_UpdateEngineSound` | used |
| 223 | `SE_horn_01` | 66 levels | `Racer_UseWeapon` | used |
| 224 | `SE_by_plane_01` | 66 levels | -- | **unused** (loaded, never played) |
| 225 | `SE_bat_pickup1` | 28 levels | pickup table 0x020F8414 | used |
| 226 | `SE_bat_pickup2` | 28 levels | pickup table 0x020F8414 | used |
| 227 | `SE_bat_pickup3` | 28 levels | pickup table 0x020F8414 | used |
| 228 | `SE_bat_pickup4` | 28 levels | pickup table 0x020F8414 | used |
| 229 | `SE_bat_pickup5` | 28 levels | pickup table 0x020F8414 | used |
| 230 | `SE_bat_dropoff` | battle_smokeys_castle | `TokenTussleScene_DepositTokens` | used |
| 231 | `SE_Thunder_Cove` | level_fe_mp_track_select, level_track_select | track tables 0x020FF4B0 | used |
| 232 | `SE_Meandering_Mount` | level_fe_mp_track_select, level_track_select | track tables 0x020FF4B0 | used |
| 233 | `SE_Splash_Down_Pass` | level_fe_mp_track_select, level_track_select | track tables 0x020FF4B0 | used |
| 234 | `SE_Strangled_Shrine` | level_fe_mp_track_select, level_track_select | track tables 0x020FF4B0 | used |
| 235 | `SE_Magna_Missile` | 24 levels | -- | **unused** (loaded, never played) |
| 236 | `SE_Boost_Vortex` | 48 levels | -- | **unused** (loaded, never played) |
| 237 | `SE_Trickster_Mine` | 31 levels | -- | **unused** (loaded, never played) |
| 238 | `SE_Rocket_Patrol` | none | -- | **unused** (never loaded) |
| 239 | `SE_Stealth_Shield` | 26 levels | -- | **unused** (loaded, never played) |
| 240 | `SE_Sorry_2_Break_The_Party_Worms` | none | -- | **unused** (never loaded) |
| 241 | `SE_But_I_Had_2_Say_Goodbye` | none | -- | **unused** (never loaded) |
| 242 | `SE_CU_Later_Worms` | none | -- | **unused** (never loaded) |
| 243 | `SE_You_Cant_Beat_Me` | none | -- | **unused** (never loaded) |
| 244 | `SE_Well_Lookie_Here` | none | -- | **unused** (never loaded) |
| 245 | `SE_Its_The_Little_Worm` | none | -- | **unused** (never loaded) |
| 246 | `SE_I_Am_Wizpig` | character_select, level_fe_1cart_wish, level_fe_mplobby | Character_GetInfo +0x18 | used |
| 247 | `SE_Wizpig_Laugh_01` | 59 levels | `WizpigBoss_PlayOvertakeVoice`, voice table 0x020981E8 | used |
| 248 | `SE_Wizpig_Laugh_02` | 59 levels | `WizpigBoss_PlayOvertakeVoice`, voice table 0x020981E8 | used |
| 249 | `SE_Wizpig_Laugh_03` | 59 levels | `WizpigBoss_PlayOvertakeVoice`, voice table 0x020981E8 | used |
| 250 | `SE_Wizpig_Hit_01` | 59 levels | `WizpigBoss_PlayOvertakeVoice`, voice table 0x020981E8 | used |
| 251 | `SE_Wizpig_Hit_02` | 59 levels | `WizpigBoss_PlayRandomHitVoice`, voice table 0x020981E8 | used |
| 252 | `SE_Wizpig_Hit_03` | 59 levels | `WizpigBoss_PlayRandomHitVoice`, voice table 0x020981E8 | used |
| 253 | `SE_Taj_Laugh` | 59 levels | voice table 0x020981E8 | used |
| 254 | `SE_Taj_Hit_01` | 59 levels | voice table 0x020981E8 | used |
| 255 | `SE_Taj_Hit_02` | 59 levels | voice table 0x020981E8 | used |
| 256 | `SE_Taj_Hit_03` | 59 levels | voice table 0x020981E8 | used |
| 257 | `SE_Tricky_Hit_01` | 4 levels | `TrickyBoss_PlayOvertakeVoice` | used |
| 258 | `SE_Tricky_Hit_02` | 4 levels | `TrickyBoss_PlayRandomHitVoice` | used |
| 259 | `SE_Tricky_Hit_03` | 4 levels | `TrickyBoss_PlayRandomHitVoice` | used |
| 260 | `SE_Wally_Hit_01` | 4 levels | `BlueyBoss_PlayOvertakeVoice` | used |
| 261 | `SE_Wally_Hit_02` | 4 levels | `BlueyBoss_PlayRandomHitVoice` | used |
| 262 | `SE_Wally_Hit_03` | 4 levels | `BlueyBoss_PlayRandomHitVoice` | used |
| 263 | `SE_Smokey_Hit_01` | 4 levels | `SmokeyBoss_PlayOvertakeVoice` | used |
| 264 | `SE_Smokey_Hit_02` | 4 levels | `SmokeyBoss_PlayRandomHitVoice` | used |
| 265 | `SE_Smokey_Hit_03` | 4 levels | `SmokeyBoss_PlayRandomHitVoice` | used |
| 266 | `SE_Blubber_Hit_01` | 4 levels | `BubblerBoss_PlayOvertakeVoice` | used |
| 267 | `SE_Blubber_Hit_02` | 4 levels | `BubblerBoss_PlayRandomHitVoice` | used |
| 268 | `SE_Blubber_Hit_03` | 4 levels | `BubblerBoss_PlayRandomHitVoice` | used |
| 269 | `SE_hoover_01` | 66 levels | `HovercraftRacer_UpdateEngineSound`, `HovercraftStartBoost_Update` | used |
| 270 | `SE_by_plane_02` | 66 levels | `PlaneStartBoost_Update`, plane table 0x02097604 | used |
| 271 | `SE_by_plane_03` | 66 levels | plane table 0x02097604 | used |
| 272 | `SE_by_plane_04` | 66 levels | plane table 0x02097604 | used |
| 273 | `SE_crash_01` | none | -- | **unused** (never loaded) |
| 274 | `SE_crash_02` | none | -- | **unused** (never loaded) |
| 275 | `SE_ice_smash` | 4 levels | `IceBlock_PlaySmashSound` | used |
| 276 | `SE_metal_lathe` | none | -- | **unused** (never loaded) |
| 277 | `SE_crash_03` | none (only arturotestlevel) | -- | **unused** (never loaded) |
| 278 | `SE_hover_jump` | 66 levels | `HovercraftRacer_UpdateJump` | used |
| 279 | `SE_snowflake_mountain` | central_hub, level_fe_mp_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 280 | `SE_sherbert_island` | central_hub, level_fe_mp_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 281 | `SE_future_funland` | central_hub, level_fe_mp_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 282 | `SE_dragon_forest` | central_hub, level_fe_mp_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 283 | `SE_dk_island` | level_fe_mp_track_select | track tables 0x020FF4B0 | used |
| 284 | `SE_dino_domain` | central_hub, level_fe_mp_track_select | `HubVoice_PlaySceneName`, track tables 0x020FF4B0 | used |
| 285 | `SE_press1` | 96 levels | `FrontEndScene_DataShareUpdate`, `ResultsScene_StateSlideIn`, `Sound_PlayPress`, +1 | used |
| 286 | `SE_select1` | 95 levels | `PauseMenu_Open`, `Sound_PlaySelect1` | used |
| 287 | `SE_evil_laugh_01` | 4 levels | `TrickyBoss_PlayOvertakeVoice` | used |
| 288 | `SE_evil_laugh_02` | 4 levels | `BlueyBoss_StateTaunt`, `BlueyBoss_PlayOvertakeVoice` | used |
| 289 | `SE_evil_laugh_03` | 4 levels | `BubblerBoss_PlayOvertakeVoice` | used |
| 290 | `SE_evil_laugh_04` | 4 levels | `SmokeyBoss_PlayOvertakeVoice` | used |

Notes on the effects:

- **`SE_pillow_hit` (38)** is passed by `Cushion_OnCollide`
  (`0x020F0BBC`), but no reachable `.lev` loads it, and no placement list
  places a cushion (object types `0x4B`-`0x4D`, `Cushion_Ctor`; checked in
  all placement assets and the constant `Object_Spawn` arguments) -- the
  Taj tent places only the vases (`0x4E`-`0x50`). The pillow/cushion prop
  was cut together with its sound.
- **`SE_dk_island` (283)** is not dead after all (an earlier version of this page
  called it dead): it is the name line of the 6th entry of the third track
  table (`0x020FF5DC`, the multiplayer world list used when the mode at
  `0x020D1A00` is 2), and `LEVEL_FE_MP_TRACK_SELECT.lev` loads it.
  `MpTrackPage_Update` plays the `+0x0E` line of the highlighted entry.
  This list is the trophy-race (cup) list: the other five entries carry
  the hub scenes `0x79`-`0x7D`, and the sixth carries scene 0, which
  `TrophyRace_CupFromHub` (`0x02046B4C`) maps to **cup 5**, whose tracks
  (`0x02099878`) are the DK Island scenes `0xC0`-`0xC3`. The entry is
  selectable: `TrackPicker_BuildList` (mode 2) unlocks it through its
  `+0x28` value `0x14` with `Progress_IsWorldUnlocked(5)`. So the line
  names the DK Island trophy cup; the hub announcer switch never says it
  only because DK Island has no hub.
- Character **screams** are loadable only for Diddy (`SE_DiddyScream`,
  only in `LEVEL_FE_WISHES.lev`) and even that one is never played: no
  table or constant passes it (the voice table `0x020981E8` holds only the
  hit and laugh lines); the other eight
  screams and `SE_TT_Scream` are only in `SFXTESTLEVEL.lev`.
- **Six Wizpig taunts** (240-245: "Sorry to break the party, worms", "But I
  had to say goodbye", "See you later, worms", "You can't beat me", "Well
  lookie here", "It's the little worm") are in no `.lev` list at all, not
  even `SFXTESTLEVEL` -- cut boss/cutscene dialogue.
- Weapon names: `SE_Magna_Missile`, `SE_Boost_Vortex`, `SE_Trickster_Mine`
  and `SE_Stealth_Shield` (235-237, 239) are loaded by 24-48 track lists
  but never played: there is no weapon-name table (none of 235-239 occurs
  as a data word in any module) and no call site produces them; the weapon
  code plays only effect sounds (`SE_fire_weapon`, `SE_horn_01`, missile,
  mine and shield sounds). **`SE_Rocket_Patrol`
  (238)** is in no list.
- Engines: only `SE_eng_01`, `SE_chevy_eng_02`, `SE_chevy_eng_03` (car
  table), `SE_ferr_rev_01` (race intro, options), `SE_skid_01`, the
  hovercraft (221, 222, 269, 278) and plane (270-272) sounds are used;
  `SE_idle_01`, `SE_chevy_eng_01`, `SE_chevy_acl_lp`, `SE_ferr_idle`,
  `SE_ferr_eng_01` are only in `SFXTESTLEVEL`. `SE_by_plane_01` (224) is
  loaded everywhere planes may appear (`Vehicle_DeclareAssets` still
  declares it as a plane sound) but never played: the plane engine table
  `0x02097604` holds 270-272 (index `+0xD04` is 0-2) and the plane start
  boost plays 270. `SE_skid_02` (15, only in `front_end_car`) is never
  played either; the car code uses `SE_skid_01`.
- `SE_crash_01`-`03` and `SE_metal_lathe` are in no reachable list
  (`SE_crash_03` only in `ARTUROTESTLEVEL`).
- Announcer lines only in test manifests: `SE_Unlucky`, `SE_OK`,
  `SE_KeepGoing`, `SE_GoForIt`, `SE_DiddyKongRacing`, `SE_DoubleSpeed`,
  `SE_YouCanDoThis`, `SE_HiThereImTT`, `SE_TT_OT_01`-`03`.
- **Loaded but never played (17)**: 0 `SE_accept_choice`, 1 `SE_go_back`,
  5 `SE_gen_but_01`, 9 `SE_win_race`, 15 `SE_skid_02`, 62 `SE_ptero_cry`,
  66 `SE_monorail`, 67 `SE_stone_rumble`, 135 `SE_DiddyScream`, 216
  `SE_Taj_ComeWithMe`, 218 `SE_Taj_SelectAChallenge`, 220
  `SE_Taj_WelcomeIWill`, 224 `SE_by_plane_01`, 235-237 and 239 (weapon
  names). Proof: an effect can only start through `SeSlot_Play`
  (`NNS_SndArcPlayerStartSeqArcEx` is called only by it and by
  `SeSlot_UpdateAll`, which restarts a slot with its stored ID), whose only
  caller is `Sound_PlaySEEx`; all 279 calls to `Sound_PlaySE`/`PlaySE3D`/
  `PlaySEEx`/`PlaySE3DEx`/`SeSlot_Play` were followed. 233 pass a constant;
  the other 42 game call sites take the ID from the tables listed above,
  `AmbientSoundEmitter` placements (60, 63, 64, 70 in all placement
  assets), `StartBoostMeter_UpdateSound` (18, 269, 270), the car/plane
  engine tables, `CustomSound_GetDefaultSE` (7, 8, 205, 10, 11; a win plays
  `SE_crowd`, a loss `SE_lose_race`, never `SE_win_race`), the Taj RNG
  choices (211/219, 212-214), `ShapePuzzle_SetupReward` (26/27) and the
  boss voice tables -- none of these sources yields any of the 17. Menu
  sounds are 6, 27, 44, 285 and 286; 0 occurs only as a "no sound" default
  that no path reaches (`CustomSound_GetDefaultSE` index > 4,
  `Taj_PlayMagicWord` default, row 0 of the voice and character tables:
  character 0 is no character). The same holds for EUR (same call sites,
  same resolved IDs).
- `SE_accept_choice` (0) is even dropped again in most scenes that list
  it: `RaceDeps_Collect`, `BossDeps_Collect` and `CutsceneDeps_Collect`
  loop over characters 0-12, character 0 is in no race, so its six voice
  IDs -- all 0 -- go into the exclusion list. It stays loaded only in the
  20 `btc_*` scenes (no deps object), the 7 hub scenes (`HubDeps_Collect`
  loops 1-12) and `level_fe_track_editor` / `level_fe_wishes`: 29 of its
  87 lists (tentative: assumes no player slot holds character 0).
- `SFXTESTLEVEL.lev`'s list holds 229 entries, the last being `0xFFFF`.

## Wave archive samples

`WAVE_SE` (279 samples): every sample is in some `BANK_SE` instrument (as
the archive's own references show), but because the game builds the bank from the programs
of the loaded effects only, a sample is reachable only through a loaded
effect:

- samples **`102`, `263`, `274`** belong to `BANK_SE` instruments 11, 1 and
  0, which no effect selects with a program change (instruments 3 and 4,
  a PSG and a noise instrument, are also never selected), and a static
  walk of all 291 effect sequences finds no note played before the first
  program change (which would use program 0). 263 (44,100 Hz) and 274
  (32,000 Hz) are voice-like clips, unlike every other voice sample
  (11,025 Hz); 102 sits between `SE_gen_but_01`'s and `SE_gen_but_03`'s
  samples and is evidently the removed `SE_gen_but_02` (see `unused.md`).
- **39 samples are used only by never-loaded effects**: `23`, `24`, `32`,
  `33`, `37`, `38`, `39`, `44`, `51`, `66`, `68`, `76`, `80`, `88`, `89`,
  `107`, `119`, `130`, `133`, `135`, `143`, `152`, `158`, `160`, `167`,
  `174`, `188`, `194`, `223`, `232`, `239`, `249`-`253`, `260`, `275`,
  `276` (one per effect, `SE_DiddyKongRacing` two; `SE_waterfall`'s sample
  29 is shared with loaded effects). Sample -> effect: 194
  `SE_start_record`, 80 `SE_end_record`, 130 `SE_idle_01`, 33
  `SE_chevy_eng_01`, 32 `SE_chevy_acl_lp`, 89 `SE_ferr_idle`, 88
  `SE_ferr_eng_01`, 160 `SE_pillow_hit`, 253 `SE_Unlucky`, 158 `SE_OK`, 135
  `SE_KeepGoing`, 119 `SE_HiThereImTT`, 107 `SE_GoForIt`, 51 + 68
  `SE_DiddyKongRacing` (68 also `SE_DoubleSpeed`), 276 `SE_YouCanDoThis`,
  249-252 `SE_TT_OT_01`-`03` / `SE_TT_Scream`, 23 / 66 / 76 / 143 / 167 /
  223 / 232 / 239 the Bumper / Dixie / Drumstick / Krunch / Pipsy /
  Timber / Tiny / Tiptup screams, 174 `SE_Rocket_Patrol`, 188 / 24 / 44 /
  275 / 260 / 133 the six Wizpig taunts (240-245 in order), 37 / 38 / 39
  `SE_crash_01`-`03`, 152 `SE_metal_lathe`.
- **17 more are loaded but never heard**: each of the 17 loaded but never
  played effects has one sample that no played effect uses -- 0
  `SE_accept_choice`, 106 `SE_go_back`, 101 `SE_gen_but_01`, 264
  `SE_win_race`, 181 `SE_skid_02`, 171 `SE_ptero_cry`, 153 `SE_monorail`,
  196 `SE_stone_rumble`, 55 `SE_DiddyScream`, 203 `SE_Taj_ComeWithMe`, 211
  `SE_Taj_SelectAChallenge`, 213 `SE_Taj_WelcomeIWill`, 25 `SE_by_plane_01`,
  148 `SE_Magna_Missile`, 14 `SE_Boost_Vortex`, 241 `SE_Trickster_Mine`, 195
  `SE_Stealth_Shield`. They do go into the reduced bank of the scenes that
  load the effect, but nothing triggers them.

`WAVE_BGM` (1004 samples), checked by following the archive's own
references (`tools/sdat.py <ver> unused` reproduces it):

- **14 samples belong to no instrument of any bank**: `37`-`42` (~0.15 s
  each, ~22 kHz), `140`, `141` (~22 kHz), `371`-`373` (32 kHz) and
  `576`-`578` (11 kHz, 1.8-2.7 s).
- **9 more are only reachable through the never-referenced banks**:
  `221`, `260`, `293`, `315`, `721`-`725` (6 via `BANK_BGM`, 2 via
  `BANK_GENERIC`, 1 via `BANK_BOSS_WIN` / `BANK_GENERIC`).
- Banks are numbered in step with the tunes (`TUNE_BOSS_INFO` uses bank 14,
  `TUNE_BOSS_LOSE` bank 15), but there is no `TUNE_BOSS_DEFEAT` or
  `TUNE_BOSS_WIN` sequence: those two tunes were removed and their banks
  `BANK_BOSS_DEFEAT` (32 samples) and `BANK_BOSS_WIN` (41) left behind.

## Players, groups, streams

| # | name | INFO record | use |
|---|---|---|---|
| player 0 | `PLAYER_BGM` | max 8 sequences, channel mask 0, heap 0 | **record unused**: all 126 sequences name it, but `Bgm_Play` passes player 0 explicitly and the record is never applied (see below) |
| player 1 | `PLAYER_SE` | max 16 sequences, channel mask 0, heap 0 | **record unused**: named by all 291 `SEQ_SE` records, but `SeSlot_Play` passes player `0x10 + slot` explicitly, nothing ever plays on player 1, and the record is never applied (see below) |
| group 0 | `GROUP_STATIC` | **0 entries** | **unused** -- empty, and the code has no group load |

The SDAT player block is read only by `NNS_SndArcGetPlayerInfo`, whose
only caller is `NNS_SndArcPlayerSetup` (`0x0206E490`); that is called once,
by `DWCi_SNDlInit` (ov05), for the Wi-Fi utility's own archive
(`sound/sound_data.sdat.l`, loaded with `NNS_SndArcInitOnMemory`).
`Sound_Init` opens `sound_data.sdat` with `NNS_SndArcInit` and never calls
`PlayerSetup`, so neither record is applied. All 32 players keep what
`NNSi_SndPlayerInit` (`0x0206CEEC`, via `NNS_SndInit` from
`Sound_InitDriver`) gives them: 1 playable sequence, no player heap, volume
127. Players 16-31 -- one per SE slot -- are never changed afterwards
(`NNS_SndPlayerSetAllocatableChannel` and `NNS_SndPlayerCreateHeap` are only
called by `PlayerSetup`). The only other setting is made by hand in
`SoundTransfer_OnReceived` (`0x0201C628`, stage 5, after a wireless
data-transfer client has received and relocated the host's sound heap):
`NNS_SndPlayerSetPlayableSeqCount(0, 1)` and `(1, 16)` -- `PLAYER_SE`'s 16
for player 1, which nothing plays on. The record fields player number and
player priority are also ignored: `NNS_SndArcPlayerStartSeqArcEx` falls
back to them only for negative arguments, and `SeSlot_Play` /
`SeSlot_UpdateAll` always pass them (`Bgm_Play` likewise passes player 0
and priority `0x7F` to `NNS_SndArcPlayerStartSeq`).

No streams: the STRM block is empty and the SDK stream code linked into
ARM9 (`NNSi_SndArcStrmMain` ...) is never started by game code.


The helpers `lev_sound_ids()` and `ssar_programs()` in `tools/sdat.py`
reproduce the effect analysis (`Seq_ScanPrograms`' quirk included: bytes
`0x00`-`0x0B` are not treated as notes).
