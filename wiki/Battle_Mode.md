# Battle Mode

Battle Mode pits players against each other in four closed arenas instead of on a race track. Each arena has its own
rules: hatch dinosaur eggs on [Fire Mountain](Fire_Mountain.md), be the last one standing at
[Icicle Pyramid](Icicle_Pyramid.md) and [Darkwater Beach](Darkwater_Beach.md), and grab tokens at
[Smokey Castle](Smokey_Castle.md). The arenas come from the N64 game, where they were part of the adventure; on DS they
are a **multiplayer-only** mode, and each arena has to be bought from [Taj](Taj.md) first.

| | |
|---|---|
| Type | Game mode (multiplayer) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Players | multiplayer only, up to 4 |
| Arenas | [Fire Mountain](Fire_Mountain.md), [Icicle Pyramid](Icicle_Pyramid.md), [Darkwater Beach](Darkwater_Beach.md), [Smokey Castle](Smokey_Castle.md) |
| Unlock | 30 coins each in [Taj's Wishes Menu](Taj_Wishes_Menu.md) ("BATTLE TRACK 1"-"4") |
| Music | battle theme, with its own ending tune |
| Asset IDs | scenes `0x80`-`0x83` |

## In the game

### The arenas

| Arena | Shop name | Vehicle | Goal |
|---|---|---|---|
| [Fire Mountain](Fire_Mountain.md) | Battle Track 1 | [Plane](Plane.md) | carry eggs from the lava pit to your nest and hatch 3 |
| [Icicle Pyramid](Icicle_Pyramid.md) | Battle Track 2 | [Car](Car.md) | 4 lives each; last one standing wins |
| [Darkwater Beach](Darkwater_Beach.md) | Battle Track 3 | [Hovercraft](Hovercraft.md) | 4 lives each; last one standing wins |
| [Smokey Castle](Smokey_Castle.md) | Battle Track 4 | [Car](Car.md) | bring 10 tokens back to your base first |

The vehicle is fixed for each arena. Every arena has four start spots, one per player, and the egg and token arenas
mark each player's base with a framed portrait of their character.

### How to play
1. Buy the arenas from Taj for 30 [Rare Coins](Rare_Coin.md) each. Their descriptions all call them "multiplayer
   battle track", and none of them appears in single player.
2. Start a multiplayer game ([Download Play](Download_Play.md), local wireless or
   [Nintendo Wi-Fi Connection](Nintendo_Wi-Fi_Connection.md)) and pick a battle arena.
3. A short intro explains the rules, then the battle starts. At the end a "Battle results" screen ranks everyone.

### Weapons
[Weapon balloons](Weapon_balloons.md) are always out in Icicle Pyramid and Darkwater Beach, where they are the whole
point. In Fire Mountain and Smokey Castle they follow the multiplayer weapons setting, so you can play those two as pure
races for eggs or tokens.

### Token Tussle
The related **Token Tussle** mode (sold separately as "MP Token Tussle", 50 coins) uses the normal race tracks: the
first player to collect 5 tokens wins. It runs on the same game engine as the battles and has its own "Tussle results"
screen.

## Differences from the N64 version
- On N64 the arenas were part of the adventure: each world's key opened its arena, and beating the battle there won a
  piece of T.T.'s amulet. On DS the keys open [Wish Races](Wish_Race.md) instead, and the arenas became a multiplayer
  mode you unlock with coins.
- On DS there is no single player battle at all.

## Technical details
For ROM hackers and the curious:

- **Scenes:** `0x80` `battle_fire_mountain.lev`, `0x81` `battle_darkwater_beach.lev`, `0x82`
  `battle_icicle_pyramid.lev`, `0x83` `battle_smokeys_castle.lev`, all `TokenTussleScene` (ov00), the same class as the
  Token Tussle scenes `0x51`-`0x64` and `0xC4`-`0xC7`.
- **Scene defs:** `+0x08` tune 63 `TUNE_BATTLE_LITE`, `+0x0C` 86 `TUNE_BATTLE_END`, `+0x10` world (`0x0106` Fire
  Mountain, `0x0107` Darkwater, `0x0108` Icicle, `0x0326` Smokey Castle), `+0x18` placements (`0x0312`, `0x0318`,
  `0x0315`, `0x031B`).
- **Vehicles** are chosen by `TokenTussleScene_SpawnRacers`. Each placement list has four start spots (`0xC1`).
- **Weapons:** `TokenTussleScene_Ctor` asks for spawn group 103 when the race-options byte is set or the scene is
  `0x81`/`0x82`; the Fire Mountain and Smokey Castle balloons are in group 103, the Darkwater and Icicle balloons in
  group 0 (always).
- **Shop** (table `0x0209A270`): "BATTLE TRACK 1" Fire Mountain misc flag `0x8`, "2" Icicle Pyramid `0x10`, "3"
  Darkwater Beach `0x20`, "4" Smokey Castle `0x40`, 30 coins each; MP Token Tussle `0x4`, 50 coins.
- **Texts:** rules `0x0CF1` (eggs), `0x0D05` (last one standing), `0x0D06` (tokens), `0x0E16` (Token Tussle);
  descriptions `0x1272`-`0x1276`; arena names `0x0CED`-`0x0CF0`; results `0x0E9F` (battle) and `0x0F49` (tussle).
- **Network:** link messages `0x1A`-`0x1F` carry token states, egg spawns and hatches, lives lost and scores
  (`TokenTussleScene_On...Msg`).

## See also
- [Fire Mountain](Fire_Mountain.md), [Icicle Pyramid](Icicle_Pyramid.md), [Darkwater Beach](Darkwater_Beach.md),
  [Smokey Castle](Smokey_Castle.md)
- [Multiplayer](Multiplayer.md), [Weapon balloons](Weapon_balloons.md), [Taj's Wishes Menu](Taj_Wishes_Menu.md)
