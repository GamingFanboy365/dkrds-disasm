# Multiplayer

Diddy Kong Racing DS can be played with friends in three ways:

- **Multi-card play**: every player has their own Game Card. Up to 8 racers.
- **[Download Play](Download_Play.md)**: only one player needs a card. Up to 8 racers.
- **[Nintendo Wi-Fi Connection](Nintendo_Wi-Fi_Connection.md)**: online play. Up to 6 racers.

Local play offers single races, battles, trophy races, Wish Races and Token Tussle, and computer racers can fill the empty spots.

| | |
|---|---|
| Type | Mode |
| First appearance | Diddy Kong Racing (N64, 1997), which had 4-player split screen |
| Players | 2-8 locally (2-4 in battles), 2-6 online |
| Game types | Single Race, Battle Tracks, Trophy Race, T.T.'s Wish Race, Token Tussle |
| Options | Weapons on/off, AI players on/off, Mirror Mode (once unlocked) |
| Music | The lighter player-select theme in the lobby menus |
| Asset IDs | scenes `0x0A`-`0x0D`, `0x14` |

## In the game

Choose Multiplayer from the main menu. You can host a game, join one, start a single-card (Download Play) game, or go online. Once everyone is in the lobby, the host picks the game type and the course.

| Game type | What you play | Notes |
|---|---|---|
| Single Race | Any of the 24 tracks | |
| Battle Tracks | The four arenas: [Fire Mountain](Fire_Mountain.md), [Icicle Pyramid](Icicle_Pyramid.md), [Darkwater Beach](Darkwater_Beach.md), [Smokey Castle](Smokey_Castle.md) | At most 4 players. Each arena is bought from [Taj](Taj_Wishes_Menu.md) for 30 coins. |
| Trophy Race | A world's four tracks in a row, for points | Points per race: 9, 7, 5, 3, 1, then 0 |
| T.T.'s Wish Race | Custom tracks drawn in the [Track Editor](Track_Editor.md) | Bought from Taj for 50 coins |
| Token Tussle | Collect [Taj Tokens](Taj_Token.md) | Bought from Taj for 50 coins |

The **Multiplayer Options** page has these switches:

- **Weapons**: turns the [weapon balloons](Weapon_balloons.md) on or off.
- **AI Players**: turns the computer racers on or off.
- **Mirror Mode**: only appears once you have unlocked it.

Tips and trivia:

- Battles allow only four players, even in an 8-player lobby.
- Whatever you have bought from Taj is what your group can play. In Download Play, the guests get the host's unlocks.
- When you play a multi-card game with someone, they are added to your friend roster automatically. The roster holds up to 32 friends.
- You can also send saved items (icons, billboards, ghosts, Wish Race tracks, recorded sounds) to nearby friends from the data menu. See [Options and saving](Options_and_saving.md).

## Differences from the N64 version

- The N64 game had 2-4 player split screen on one console. DS gives each player their own screen and allows up to 8 locally.
- Online play, Download Play, Wish Races and Token Tussle as a separate multiplayer mode are new.
- In the N64 game the battle arenas were part of the adventure. On DS they are multiplayer arenas that you buy from Taj.

## Technical details

For ROM hackers and the curious:

- **Scenes:** all are handled by `MultiplayerMenuScene` (ov02).

  | scene | name | role |
  |---|---|---|
  | `0x0A` | `LEVEL_FE_MPLOBBY` | lobby |
  | `0x0B` | `LEVEL_FE_1CART` | single-card host |
  | `0x0C` | `LEVEL_FE_1CART_WISH` | single-card host, Wish Race variant (judging by the name) |
  | `0x0D` | `LEVEL_FE_WIFI` | Wi-Fi |
  | `0x14` | `LEVEL_FE_MP_TRACK_SELECT` | track select |
- **Game type:** global `0x020D1A00`, with names from the table at ov02 `0x020FEAFC`. The track tables are at `0x020FF4B4`: 24 tracks, 4 arenas, 6 worlds.
- **Player limits:** in `MpMenuPage_Update` (`0x020010BC`), a multi-card host (`NetSession_StartHostOnChannel`) advertises a maximum of 4 players for game type 1 (battle) and 8 otherwise. Download Play passes the same 4 or 8 to `DlPlaySession_Begin`.
- **Trophy race points:** the results table at ov02 `0x020FFC44` reads 9, 7, 5, 3, 1, 0, 0, 0 (`ResultsScene_Load`). No separate table for smaller groups was found.
- **Options:**
  - `FrontEndScene_MpOptionsEnter` (`0x020F2294`, page 4) uses one of two label layouts at ov02 `0x021002D0`: Weapons `0xDF7`, AI Players `0xDF8`, Mirror Mode `0x10CF`, or the same without the mirror row.
  - `FrontEndScene_MpOptionsToggleValue` flips the bytes `0x020D1250` `+0xC` / `+0xD` / `+0xF`.
  - The race options travel to the guests in link message `0x20` (`MpJoinPage_OnRaceOptionsMsg`, `RaceOptions_Copy` into `0x020D19EC`).
- **Session classes:**
  - `NetSession`: local wireless, WM, port 14.
  - `DlPlaySession`: type 2.
  - `DataTransfer`: type 3, port 10, `0x1E0`-byte chunks.
  - `WifiSession`: type 4.
- **Link manager:** `0x4540` bytes at `0x027E0BBC`. `LobbySync` (link message `0x22`) keeps an 8-entry player list.
- **Friend roster:** 32 entries at `0x020D1A90`. Text `0x1124` explains the automatic registration.
- **Overlays:**
  - Overlays 0-4 share one load address, so only one is in memory at a time: 0 races, Token Tussle and Balloon Touch; 1 hubs; 2 front end and multiplayer menus; 3 bosses; 4 cutscenes.
  - Overlays 5-7 share a second address: 5 is Wi-Fi (DWC), 6 is an empty pool, 7 is character select and wishes.
  - See [docs/engine.md](../docs/engine.md) and [docs/versions.md](../docs/versions.md).

## Unused and cut content

- **Unused option labels:** the text table has three multiplayer option labels that no menu shows: "Team Mode" (`0xDF6`), "Allow Cheats" (`0xDF9`) and "Mirror Tracks" (`0xDFA`). The options page only builds Weapons, AI Players and Mirror Mode. A team mode and a cheats switch seem to have been planned.
- **Unused test levels:** `LEVEL_MB_TEST` and `LEVEL_DL_MINIGAMES` are multiboot and Download Play test levels. See [docs/unused.md](../docs/unused.md).

## See also

- [Download Play](Download_Play.md), [Nintendo Wi-Fi Connection](Nintendo_Wi-Fi_Connection.md)
- [Battle Mode](Battle_Mode.md), [Trophy Race](Trophy_Race.md), [Wish Race](Wish_Race.md)
- [Taj's Wishes Menu](Taj_Wishes_Menu.md), [Options and saving](Options_and_saving.md)
