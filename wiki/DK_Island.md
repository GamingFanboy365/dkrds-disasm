# DK Island

DK Island is the set of four brand-new tracks that the DS version adds: [Thunder Cove](Thunder_Cove.md),
[Meandering Mount](Meandering_Mount.md), [Splashdown Pass](Splashdown_Pass.md) and
[Strangled Shrine](Strangled_Shrine.md). Unlike the other worlds it is not a place you drive around: there is no
hub, no boss and no part of [Adventure Mode](Adventure_Mode.md) set here. Instead, you buy each track from
[Taj](Taj.md) and then race it from the menus, alone or with friends.

| | |
|---|---|
| Type | Track group (no hub) |
| First appearance | New in DS |
| How to unlock | Buy each track in [Taj's Wishes Menu](Taj_Wishes_Menu.md) for 80 [Rare Coins](Rare_Coin.md) (320 for all four) |
| Tracks | [Thunder Cove](Thunder_Cove.md), [Meandering Mount](Meandering_Mount.md), [Splashdown Pass](Splashdown_Pass.md), [Strangled Shrine](Strangled_Shrine.md) |
| Modes | Single race, [Time Trial](Time_Trial.md), [Multiplayer](Multiplayer.md) races and Token Tussle, the DK Island cup, [Silver Coin Challenge](Silver_Coin_Challenge.md) |
| Music | Four new jungle themes |
| Asset IDs | scenes `0xC0`-`0xCB`, worlds `0x0E0A` / `0x0E1E` / `0x0E35` / `0x0E56` |

## In the game

### Unlocking the tracks

Open [Taj's Wishes Menu](Taj_Wishes_Menu.md) and look under Unlockables. All four tracks are on sale from the
start, at 80 coins each. The shop describes each one as "a new track available to play in single player and
multiplayer". There is nothing else to do: no balloons, races or keys are needed.

### Where you can race them

| Mode | What you need |
|---|---|
| Single race and [Time Trial](Time_Trial.md) | The track bought. It then appears on the single-player track select, where you can pick any allowed vehicle. |
| [Multiplayer](Multiplayer.md) races | The track bought. |
| Token Tussle (multiplayer) | The track bought, plus the MP Token Tussle mode from Taj (50 coins). Each DK Island track has its own token layout. |
| DK Island cup ([Trophy Race](Trophy_Race.md)) | All four tracks bought. The cup appears as a sixth world, "DK Island", after the five Adventure worlds. |
| [Silver Coin Challenge](Silver_Coin_Challenge.md) | The track bought, the Coin Challenge mode bought, and **gold on all 20** [Balloon Touch Challenges](Balloon_Touch_Challenge.md). Here you always use the track's default vehicle. |

The DK Island tracks have no [Balloon Touch Challenges](Balloon_Touch_Challenge.md) and no
[Rare Coins](Rare_Coin.md) lying on the track, since those belong to Adventure.

### The four tracks

All races are three laps.

| Track | Vehicles | Default | Music | T.T.'s best ghost | Default records (car / hover / plane) |
|---|---|---|---|---|---|
| [Thunder Cove](Thunder_Cove.md) | Car, Hovercraft, Plane | Car | DK Jungle | Plane 2:24.37 | 2:20 / 3:00 / 2:20 |
| [Meandering Mount](Meandering_Mount.md) | Car, Hovercraft, Plane | Car | DK Jungle 2 | Plane 1:57.47 | 3:00 / 3:00 / 2:10 |
| [Splashdown Pass](Splashdown_Pass.md) | Car, Hovercraft, Plane | Plane | DK Jungle 3 | Car 2:11.10 | 2:30 / 3:00 / 2:10 |
| [Strangled Shrine](Strangled_Shrine.md) | Hovercraft, Plane | Hovercraft | Jungle theme | Plane 1:36.40 | - / 2:30 / 1:45 |

### Tips and trivia

- **Save up early.** The four tracks cost 320 coins in total. They are the most expensive items in the
  Unlockables list after the vehicle upgrades.
- [T.T.](TT.md) has ghosts on all four tracks, but beating them is optional: only the 20 original tracks count
  toward unlocking him.
- The computer racers get no special speed tuning on these tracks; they use the same standard values as most of
  the game.
- The three "DK Jungle" tracks share one finish jingle and one replay tune between them; Strangled Shrine has its
  own.
- The shop's name texts and save flags list Meandering Mount before Thunder Cove, while everything else (scenes,
  worlds, cup order) puts Thunder Cove first.
- European names: *Ile Donkey Kong* (French), *DK-Insel* (German), *Isola di Donkey Kong* (Italian), *Isla Donkey
  Kong* (Spanish). The leftover Japanese text never got real names for DK Island or its tracks, only filler.

## Differences from the N64 version

- Everything here is new. The N64 game had 20 race tracks; the DS has 24.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** races `0xC0`-`0xC3` and Silver Coin `0xC8`-`0xCB` (ARM9 `RaceScene` defs), Token Tussle `0xC4`-`0xC7`
  (ov00). Track table `0x0209873C` rows 33-36 (track indices 20-23): race / BTC 0 / reverse 0 / coin / tussle.
  `Track_FromScene` loops over all `0x25` rows.

  | Track | Level | World | Sky | Placements | Tunes | Ghosts car / hover / plane |
  |---|---|---|---|---|---|---|
  | Thunder Cove | `forward_thunder_cove.lev` | `0x0E0A` | `0x0465` | `0x0E0C` | 72-74 | `0x13F8` / `0x13F9` / `0x13FA` |
  | Meandering Mount | `forward_meandering_mount.lev` | `0x0E1E` | `0x0465` | `0x0E0E` | 75-77 | `0x13FB` / `0x13FD` / `0x13FC` |
  | Splashdown Pass | `forward_splashdown_pass.lev` | `0x0E35` | `0x0465` | `0x0E10` | 80-82 | `0x13FE` / `0x13FF` / `0x1400` |
  | Strangled Shrine | `forward_strangled_shrine.lev` | `0x0E56` | `0x0465` | `0x0E12` | 123-125 | `0x1401` (copy) / `0x1402` / `0x1403` |

- **Vehicles** (`0x0208CF7C`, default/mask): entries 20-23 = 0/7, 0/7, 2/7, 1/6.
- **Shop:** table `0x0209A270` items 0-3, price 80 each, misc flags (Progress `+0x508`): Thunder Cove `0x4000`,
  Meandering Mount `0x2000`, Splashdown Pass `0x8000`, Strangled Shrine `0x10000`. `ShopItem_IsAvailable` always
  lists them; descriptions `0x126A`-`0x126D` (Meandering first). Older uppercase labels `0x0B4D` "MEANDERING
  MOUNT" and `0x0B50` "STRANGLED SHRINE" sit among the shop's other uppercase labels, most of which the shop table
  still uses; these two are not in it.
- **Track select:** `TrackPicker_BuildList` (ov02 `0x020E5878`) lists a DK track when its misc flag is set. In
  Coin Challenge mode (`0x020D0C05`) the DK tracks also need gold on all 20 BTCs; N64 tracks need a BTC rank of
  bronze or better (text `0x14FD`). The forced vehicle comes from `Track_GetDefaultVehicle` in
  `TrackSelectScene_OnTrackChosen`.
- **Cup:** cup 5 in `0x02099878` (tracks `0x020998D8`): `0xC0`-`0xC3`. The ov02 world table `0x020FF5DC` has it
  as the sixth entry (name `0x1043` "DK Island", voice `SE_dk_island` 283, scene 0), used by the multiplayer
  track page (`MpTrackPage_Update` with mode `0x020D1A00` == 2 calls `TrophyRace_Start(0)`).
  `Progress_IsWorldUnlocked(5)` needs all four shop bits in the word at `0x020D19BC + 8`.
- **Quirk:** `TrophyRace_GetCupTrackMask` has no case for cup 5 and falls back to `0xF` (Dino Domain's nibble), so
  `ResultsScene_UpdateTrophyProgress` would compare and save an offline DK Island cup result into Dino Domain's
  trophy nibble of Progress `+0x00`. Whether an offline DK Island cup can be started at all is not confirmed.
- **Ghost unlock:** `Progress_HasBit2CForAllTracks` checks tracks 0-19 only.
- **Default records** (`0x0208CDE4`, car / hover / plane): 2:20/3:00/2:20, 3:00/3:00/2:10, 2:30/3:00/2:10,
  9:58 (placeholder) / 2:30 / 1:45.
- **CPU speed scale:** `Racer_GetTrackSpeedScale` has explicit cases for `0xC0`-`0xC3`, all with the default
  values (1.005 normal; 1.05 car/hovercraft, 1.15 plane hard).
- **Music:** `TUNE_DK_JUNGLE*` (72-74, bank 43), `TUNE_DK_JUNGLE2*` (75-77, bank 44), `TUNE_DK_JUNGLE3*` (80-82,
  bank 46), `TUNE_JUNG_04` / `_FINISH` / `_REPLAY` (123-125, bank 65). The REPLAY tunes 73/76/81 share one file,
  as do the FINISH tunes 74/77/82. Voice clips `SE_Thunder_Cove` 231, `SE_Meandering_Mount` 232,
  `SE_Splash_Down_Pass` 233, `SE_Strangled_Shrine` 234.
- **EUR:** Thunder Cove's world is a different build (232,762 bytes unpacked vs 231,922).

## See also

- [Taj's Wishes Menu](Taj_Wishes_Menu.md) - [Trophy Race](Trophy_Race.md) - [Silver Coin Challenge](Silver_Coin_Challenge.md)
  - [Multiplayer](Multiplayer.md) - [Music](Music.md) - [Differences from N64](Differences_from_N64.md)
