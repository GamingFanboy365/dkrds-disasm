# Darkwater Beach

Darkwater Beach is a last-player-standing battle arena on open water. Everyone rides a [Hovercraft](Hovercraft.md),
starts with four lives and blasts the others with [weapon balloons](Weapon_balloons.md) until one player is left. It has
the same rules as [Icicle Pyramid](Icicle_Pyramid.md) but a wide, open bay instead of a maze of floors. On DS it is one
of the four multiplayer [Battle Mode](Battle_Mode.md) arenas, sold by [Taj](Taj.md) as "Battle Track 3".

| | |
|---|---|
| Type | Battle arena |
| First appearance | Diddy Kong Racing (N64, 1997), as Sherbet Island's arena |
| Mode | [Battle Mode](Battle_Mode.md), multiplayer only |
| Vehicle | [Hovercraft](Hovercraft.md) |
| Goal | be the last player with lives left |
| Lives | 4 each |
| Unlock | "Battle Track 3", 30 coins in [Taj's Wishes Menu](Taj_Wishes_Menu.md) |
| Asset IDs | scene `0x81` (`battle_darkwater_beach.lev`); world `0x0107`; placements `0x0318` |

## In the game
The rules screen says: "Use your weapons to defeat your opponents and try to be the last one standing!"

- **Lives:** four red balloons trail behind each hovercraft; every hit pops one.
- **Breathing room:** after a hit you are safe from losing another life for about two seconds.
- **Out:** with no lives left you vanish in a flash and switch to a spectator camera.
- **Weapons** are always on here: 17 weapon balloons float around the bay, whatever the multiplayer weapons setting.
- **Scenery:** floating logs bob on the water and spin when you drive on them, and there are trees on the shore you can
  shake with the stylus.
- **End:** the battle stops as soon as one player (or nobody) has lives left.

### Tips
- Open water means long sight lines: keep moving so homing shots have to turn.
- The weapon balloons are spread over the whole bay, so do not camp in one corner once its balloons are popped.

## Differences from the N64 version
On N64, Darkwater Beach was Sherbet Island's battle stage in Adventure, reached with the world's key, and winning it
gave a piece of T.T.'s amulet. On DS it is multiplayer only and unlocked with coins.

## Technical details
For ROM hackers and the curious:

- **Scene** `0x81`, `TokenTussleScene` (ov00); tunes `TUNE_BATTLE_LITE` / `TUNE_BATTLE_END`.
- **Placements** `0x0318` (76 records): 4 start spots (`0xC1`), 17 weapon balloons in group 0 (always spawned),
  2 `FloatingLog` (`0xD8`), 11 `ShakeTree` (`0x8C` x4, `0x8D` x7) and a wave simulation (`0x43`).
- **Lives:** as in [Icicle Pyramid](Icicle_Pyramid.md): `BattleLifeToken` (`0x151`) x4 per racer,
  `Racer_LoseBattleLife` with a 60-frame cooldown, `EliminationFlare` (`0x5C`) and spectator camera at 0 lives.
- **Text** `0x0D05` (rules), `0x1275` (shop description), `0x0CEE` ("DARKWATER").

## See also
- [Battle Mode](Battle_Mode.md)
- [Icicle Pyramid](Icicle_Pyramid.md) (same rules), [Fire Mountain](Fire_Mountain.md), [Smokey Castle](Smokey_Castle.md)
- [Sherbet Island](Sherbet_Island.md), [Hovercraft](Hovercraft.md)
