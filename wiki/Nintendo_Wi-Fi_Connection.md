# Nintendo Wi-Fi Connection

Diddy Kong Racing DS supported online play through the Nintendo Wi-Fi Connection (WFC) service. You could race strangers worldwide in groups of up to six, or swap friend codes and race people you know. Nintendo shut the service down on 20 May 2014, so these modes can no longer be played. The game itself still contains a message for that case: it tells players that the service for this software has been halted.

| | |
|---|---|
| Type | Mode (online [Multiplayer](Multiplayer.md)) |
| First appearance | New in DS |
| Players | 2, 4 or 6 in worldwide matches |
| Menus | Connect to Nintendo WFC, Friend Settings, Nintendo WFC Setup |
| Service | Ended 20 May 2014 |
| Asset IDs | scene `0x0D` (`LEVEL_FE_WIFI`); code in overlay 5 |

## In the game

The Wi-Fi menu ("Connect to Nintendo WFC to race the world!") has three entries:

- **Connect to Nintendo WFC**: go online. Once connected you can choose:
  - **Worldwide**: automatic matchmaking with other racers. You choose how many players (2, 4 or 6) and the game type.
  - **Invite Friends** / **Join Friends**: host or join a game with people on your roster.
  - **Friend Roster**: your friends, with your win and loss record against each one, and the option to remove a friend.
- **Friend Settings**: see your own friend code, enter a friend's code, or view the roster. Anyone you play a local multi-card game with is also added automatically.
- **Nintendo WFC Setup**: Nintendo's standard connection settings screen, built into the game.

There were also **Wi-Fi stats**, a scoreboard and a leaderboard screen.

Rules worth knowing:

- If you left the controls alone for 60 seconds while online, you were disconnected and sent back to the WFC menu.
- A game that was already full refused you with "Exceeded maximum players".

## Differences from the N64 version

The N64 game had no online play. This whole mode is new.

## Technical details

For ROM hackers and the curious:

- **Library:**
  - Overlay 5 holds Nintendo's DWC library, version 1.2.30006 (built 2006-10-19), with GameSpy underneath.
  - It is loaded at boot (not in [Download Play](Download_Play.md) guests).
  - Overlay 6 is an empty pool that takes its place in memory.
  - See [docs/versions.md](../docs/versions.md).
- **Matchmaking:**
  - `WifiSession_InitDWC` (`0x0200AB9C`) logs in with the game name `dkracingds`.
  - `WifiSession_StartMatching` (`0x0200A050`) publishes the keys `game_mtype` = `DKR`, `region` and `customValue`, then calls connect-to-anybody with the filter `game_mtype = 'DKR'`, or the friends variant.
  - The `region` value is set by `Game_SetRegionId` (`0x02040D48`) to 1 in USA and 2 in EUR.
- **User data:** `DWC_CreateUserData` is passed the game code `AWDE` (`0x41574445`) in both the USA and the EUR build.
- **Session:** `WifiSession` (session type 4). Its menus are state classes in ov02:
  - `WifiTopMenuState`
  - `WifiWorldwideSetupState`: the PLAYERS option table at ov02 `0x020FEAE0` holds 2, 4 and 6.
  - `WifiFriendSetupState`
  - the roster and stats states
  - `WifiSetupUtilityState`
- **Setup utility:**
  - `WifiSetupUtilityState_Update` (ov02 `0x020FC2B0`) maps the game language to the utility's and calls `DWC_StartUtility`.
  - The utility's data is `dwc/utility.bin`, a small file system of Nintendo's own. It is byte-identical in USA and EUR.
  - See [docs/formats.md](../docs/formats.md).
- **Texts:**

  | text | meaning |
  |---|---|
  | `0xC85` | service halted (mapped from a DWC error code) |
  | `0xC99` | 60-second idle disconnect |
  | `0x1123` | Wi-Fi menu blurb |
  | `0x1124` | friend roster help |
  | `0x11B6` | worldwide matching |
  | `0x14EE` | game full |
- **Points:** the only points table found is the trophy-race table at ov02 `0x020FFC44` (9, 7, 5, 3, 1, 0, 0, 0). No separate table for 2-, 3-, 4- or 5-player online races exists in the data.

## Unused and cut content

- **Online name entry:** `WifiNameEntryState` is a name-entry screen for the Wi-Fi menu that is never entered.
- **Japanese setup screens:** the setup utility carries Japanese screens that neither build can show.

See [docs/unused.md](../docs/unused.md) for both.

## See also

- [Multiplayer](Multiplayer.md), [Download Play](Download_Play.md)
- [Options and saving](Options_and_saving.md) (the friend list and WFC user data are saved with the system data)
