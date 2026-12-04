# Icicle Pyramid

Icicle Pyramid is a last-player-standing battle arena set inside a huge, many-levelled pyramid of ice. Everyone drives
a [Car](Car.md), starts with four lives and fights with [weapon balloons](Weapon_balloons.md) until only one player is
left. On DS it is one of the four multiplayer [Battle Mode](Battle_Mode.md) arenas, sold by [Taj](Taj.md) as
"Battle Track 2".

| | |
|---|---|
| Type | Battle arena |
| First appearance | Diddy Kong Racing (N64, 1997), as Snowflake Mountain's arena |
| Mode | [Battle Mode](Battle_Mode.md), multiplayer only |
| Vehicle | [Car](Car.md) |
| Goal | be the last player with lives left |
| Lives | 4 each |
| Unlock | "Battle Track 2", 30 coins in [Taj's Wishes Menu](Taj_Wishes_Menu.md) |
| Asset IDs | scene `0x82` (`battle_icicle_pyramid.lev`); world `0x0108`; placements `0x0315` |

## In the game
The rules screen says: "Use your weapons to defeat your opponents and try to be the last one standing!" The shop
description warns you to avoid missile fire, because you only have four lives.

- **Lives:** each player trails four red balloons, one per life. Every hit pops one.
- **Breathing room:** after losing a life you cannot lose another for about two seconds, so a volley of shots only
  costs one life.
- **Out:** with no lives left your car disappears in a flash, and you watch the rest of the battle from a spectator
  camera.
- **Weapons** are always on in this arena, whatever the multiplayer weapons setting: 13 weapon balloons spread over the
  pyramid's levels.
- **End:** the battle stops as soon as one player (or nobody) has lives left.

### Tips
- Use the different floors of the pyramid to break line of sight with rockets.
- The two-second safety window after a hit is a good moment to grab a balloon and strike back.

## Differences from the N64 version
On N64, Icicle Pyramid was Snowflake Mountain's battle stage in Adventure, reached with the world's key, and winning it
gave a piece of T.T.'s amulet. On DS it is multiplayer only and unlocked with coins.

## Technical details
For ROM hackers and the curious:

- **Scene** `0x82`, `TokenTussleScene` (ov00); tunes `TUNE_BATTLE_LITE` / `TUNE_BATTLE_END`.
- **Placements** `0x0315` (50 records): 4 start spots (`0xC1`) and 13 weapon balloons in group 0, so they spawn
  without the weapons option (`TokenTussleScene_Ctor` also asks for group 103 for scenes `0x81`/`0x82`).
- **Lives:** 4 `BattleLifeToken` (`0x151`, red balloon model `0x0DF0`) per racer. `Racer_LoseBattleLife`
  (`0x02039F7C`, scenes `0x81`/`0x82` only) has a 60-frame cooldown, decrements racer `+0x220` and sends link
  message `0x1E`. A racer at 0 lives gets an `EliminationFlare` (`0x5C`) after 60 frames and the spectator camera.
- **Text** `0x0D05` (rules), `0x1274` (shop description), `0x0CEF` ("ICICLE").

## See also
- [Battle Mode](Battle_Mode.md)
- [Darkwater Beach](Darkwater_Beach.md) (same rules), [Fire Mountain](Fire_Mountain.md), [Smokey Castle](Smokey_Castle.md)
- [Snowflake Mountain](Snowflake_Mountain.md), [Weapon balloons](Weapon_balloons.md)
