# Time Trial

Time Trial is the race-alone-against-the-clock mode. You pick a track and vehicle and set the fastest time you can,
racing against a see-through "ghost" of your own best run and against T.T.'s built-in ghost. Beat T.T.'s time on
every track with every vehicle allowed there and T.T. joins the roster as a playable racer.

| | |
|---|---|
| Type | Game mode (single player race option) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Players | 1 |
| Ghosts | your best run, T.T.'s ghost, up to five received ghosts |
| T.T.'s ghosts | 57 different ones (72 slots) |
| Reward | [T.T.](TT.md) as a playable character |
| Asset IDs | T.T. ghosts `0x10C8`, `0x13BD`-`0x1403` |

## In the game
- **How to play:** turn on Time Trial in the race options for a single race, then pick a track. It is just you on the
  track, with ghosts.
- **Your ghost:** every time you finish with a time equal to or better than your record for that track and vehicle,
  the game saves your run as your new ghost. Next time it races alongside you.
- **T.T.'s ghost:** T.T. has his own recorded run for every track and every vehicle that track allows. The menu shows
  "T.T. beaten!" or "T.T. unbeaten." for each.
- **Unlocking T.T.:** T.T. himself is in the hub and tells you the deal: "Beat all my ghost times on every track, with
  every available vehicle, in single race mode!" You need to match or beat his time with every allowed vehicle on all
  20 original tracks. The four [DK Island](DK_Island.md) tracks have T.T. ghosts too, but they do not count toward
  the unlock. When the last one falls, T.T. says "Wow, you managed to beat me on every track?! Impressive!" and the
  T.T. unlock scene plays.
- **Shared ghosts:** you can also receive other players' ghosts; up to five per track and vehicle are kept, and the
  slowest is replaced when a sixth arrives.

### Tips
- A tie counts: your time only has to be *equal to* T.T.'s.
- Tracks that allow fewer vehicles have fewer ghosts to beat. The game only asks for the vehicles a track really
  allows.

## Differences from the N64 version
- T.T. is unlocked the same way as on N64, by beating his times. New on DS: ghosts can be swapped with other
  players, and the DK Island tracks have T.T. ghosts too (they are optional).

## Technical details
For ROM hackers and the curious:

- **Option flag:** Time Trial is byte `0x027E0B90`. `RaceScene_SpawnRacers` (ov00 `0x020E5074`) fills racer 0 with
  the player (recording), 1 with the player's ghost (cache `0x1118`, save type 3), 2 with T.T.'s ghost and 3-7 with
  received ghosts (`0x111B`-`0x111F`, save type 4).
- **Ghost format:** 1,276 bytes (`0x4FC`), a run-length coded stream of held buttons replayed through the normal
  input handler. Full layout in [File formats](../docs/formats.md) ("Ghost records").
- **T.T.'s ghosts** are named by the race scene definitions `0x15`-`0x28` and `0xC0`-`0xC3` (`+0x1A` car, `+0x1E`
  hovercraft, `+0x1C` plane): 72 assets, of which 15 are byte-identical copies in the slots of vehicles a course does
  not allow, so 57 are distinct.
- **Saving and T.T. check** (`RaceScene_SaveResults`, ov00 `0x020E35B8`): the ghost is saved when the new time is not
  slower than the stored one. If the player's time is less than or equal to T.T.'s (or there is no T.T. ghost),
  progress bit `+0x2C` (track, vehicle) is set. When every allowed vehicle of tracks 0-19 is set and the current track
  is one of them, misc flag `0x100` is set and scene `0xCD` (`LEVEL_TT_UNLOCKED`) is queued.
- **Texts:** `0x0BDB` (T.T.'s explanation), `0x1449`/`0x144A` (beaten / unbeaten), `0x144E` (all beaten),
  `0x1277` (T.T. unlocked). T.T. in the hub is object `0xE0`.

## Unused and cut content
- **Ten older ghost recordings** (`0x10C9`, `0x10CA`, `0x1110`-`0x1117`) use an earlier, larger format and are never
  loaded.
- A "Time trial ghost not good enough to save!" message exists for received ghosts, but nothing ever sets the flag that
  shows it.
- See [Unused content](Unused_content.md) and [docs/unused.md](../docs/unused.md).

## See also
- [T.T.](TT.md)
- [Options and saving](Options_and_saving.md), [Nintendo Wi-Fi Connection](Nintendo_Wi-Fi_Connection.md)
- [File formats](File_formats.md)
