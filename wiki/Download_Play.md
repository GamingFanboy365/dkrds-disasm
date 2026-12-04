# Download Play

Download Play (also called single-card play) lets friends join a race without owning the game. One player has the Game Card and hosts. Everyone else picks "DS Download Play" on their own system's menu, finds "Diddy Kong Racing DS", and receives the game wirelessly from the host. Up to eight players can race this way. Guests get a stripped-down experience, though: nothing is saved on their side and they race with a default profile.

| | |
|---|---|
| Type | Mode ([Multiplayer](Multiplayer.md)) |
| First appearance | New in DS |
| Players | 2-8 (2-4 in battles) |
| Shown to guests as | "Diddy Kong Racing DS" / "Diddy Kong Racing DS Multiplayer", with a Diddy Kong head icon |
| Needs | One Game Card |
| Asset IDs | host scene `0x0B` (`LEVEL_FE_1CART`); guests start in `0x0A` (`LEVEL_FE_MPLOBBY`); icon `game/2264.bin` + `2265.bin` |

## In the game

The host opens Multiplayer and chooses the single-card option. Guests then find the game in their DS Download Play list. It appears under its name and the multiplayer subtitle, with a little picture of Diddy Kong's head. After the download, the guests land straight in the multiplayer lobby and the host runs the session as usual. See [Multiplayer](Multiplayer.md) for the game types.

What guests lose compared with a player who owns the card:

- **No saving.** The guest's console never touches a save chip, so guests keep no records, ghosts, coins or settings.
- **No personal profile.** Each guest gets the default name, icon and vehicle look, not their own custom paint or icon.
- **No Wi-Fi.** The online part of the game is never loaded on a guest's system.
- **No soft reset.** The usual button combination for restarting is switched off while running as a guest.
- **The host's unlocks.** On the plus side, guests can use whatever the host has unlocked: tracks, arenas, characters and modes.

Every course loads a little more slowly, because the host must send the guests that course's data and music over the air first.

Trivia:

- The "Diddy Kong Racing DS" entry seen on Nintendo's in-store Download Station kiosks was a different program altogether: a 33-second video, not this mode. See [Versions](Versions.md).

## Technical details

For ROM hackers and the curious:

- **Registration:** the multiboot registration (`MBGameRegistry`) is at ARM9 `0x02093630`.

  | field | value |
  |---|---|
  | ROM path | NULL, so the host sends its own program and the guest runs the full game |
  | title | text `0x910`, filled at run time |
  | description | text `0x911`, filled at run time |
  | icon bitmap | `"/game/2264.bin"` |
  | icon palette | `"/game/2265.bin"` |
  | GGID | `0x00400274` |
  | player limit | byte `+0x18`, static value 8. `DlPlaySession_Begin` (`0x0200B0CC`) writes 4 or 8 here, as chosen in `MpMenuPage_Update`. |
- **Host session:** `DlPlaySession` (session type 2). `DlPlaySession_StartDownload` / `DlPlaySession_StartBoot` drive `MBP_StartDownloadAll` and `MBP_BootAllChildren`.
- **Guest boot:**
  - A guest is detected by the word `0x027FFC40` == 2.
  - `Game_Init` then calls `DownloadPlay_JoinParent` (`0x0205D928`) instead of setting up the file system, `ALWAYS_LOADED`, overlay 5 (DWC) and the `SaveFS` mount.
  - The guest therefore runs on the `Profile_SetDefaults` profile.
  - `Game_GetBootScene` returns `0x0A` for a guest.
- **Settings and unlocks:** `DownloadPlay_OnStartMessage` (link message `0x20`) copies the host's settings and applies its misc unlock flags (`Progress_PutMiscFlags`).
- **Streaming:** the host streams the code overlays (`DataTransfer` types 7/8, received in `RootScene_Update`), each level's asset set (`AssetShare_Send`) and the sound heap (`SoundTransfer`).

## Unused and cut content

- **The icon was misattributed:** the 32x32 icon in `game/2264.bin` / `2265.bin` (also assets `0x08D8`/`0x08D9`) had been thought to belong to the unused `LEVEL_DL_MINIGAMES` level. The registration above shows it is in fact the icon of this mode. The asset copies in the unused level's manifest are what go unused.
- **Unused test levels:** `LEVEL_MB_TEST` and `LEVEL_DL_MINIGAMES` are unreachable test levels from Download Play development. See [docs/unused.md](../docs/unused.md).

## See also

- [Multiplayer](Multiplayer.md), [Nintendo Wi-Fi Connection](Nintendo_Wi-Fi_Connection.md)
- [Versions](Versions.md), [docs/formats.md](../docs/formats.md) (`2264.bin` icon format)
