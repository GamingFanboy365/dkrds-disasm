# Fire Mountain

Fire Mountain is the egg-collecting battle arena. Everyone flies a [Plane](Plane.md) around a volcano with a lava pit
in the middle, where dinosaur eggs sit waiting. Grab an egg, carry it back to your own nest and keep it there until it
hatches; the first player with three eggs at home wins. Other players can raid your nest, so attack is as important
as collecting. On DS it is one of the four multiplayer [Battle Mode](Battle_Mode.md) arenas, sold by [Taj](Taj.md) as
"Battle Track 1".

| | |
|---|---|
| Type | Battle arena |
| First appearance | Diddy Kong Racing (N64, 1997), as Dino Domain's arena |
| Mode | [Battle Mode](Battle_Mode.md), multiplayer only |
| Vehicle | [Plane](Plane.md) |
| Goal | have 3 eggs at your base (hatched or still in the nest) |
| Unlock | "Battle Track 1", 30 coins in [Taj's Wishes Menu](Taj_Wishes_Menu.md) |
| Music | battle theme |
| Asset IDs | scene `0x80` (`battle_fire_mountain.lev`); world `0x0106`; placements `0x0312` |

## In the game
The rules screen says: "Collect eggs from the lava pit and drop them at your base to hatch them. Don't let other players
steal your eggs!"

- **Eggs:** fly over an egg in the lava pit to pick it up; it dangles behind your plane. You can only carry one at a
  time.
- **Nests:** each player has a nest, marked by a framed portrait of their character. Drop the egg in your nest.
- **Hatching:** an egg that stays in your nest for **30 seconds** hatches. That counts as one point for good, and a
  fresh egg appears back in the pit.
- **Stealing:** you cannot take an egg back out of your own nest, but your rivals can fly off with it. An egg that
  slips from a carrier falls to the ground, and anyone can take it.
- **Winning:** the first player with three eggs, counting both hatched eggs and eggs sitting in the nest, wins.
- **Fewer players, fewer eggs:** four eggs are placed in the pit, and the game removes some depending on how many
  players there are, so there is always competition for them.
- **Weapons:** [weapon balloons](Weapon_balloons.md) only appear when weapons are switched on in the multiplayer
  options.
- **Scenery:** a brontosaurus walks the arena and two pterodactyls circle overhead.

### Tips
- An egg in your nest is safest when you hover nearby and shoot anyone who comes for it.
- A raid on a rival's nest both helps you and sets them back, so it is often worth more than a trip to the pit.

## Differences from the N64 version
On N64, Fire Mountain was Dino Domain's battle stage in Adventure, reached with the world's key, and winning it gave a
piece of T.T.'s amulet. On DS it is multiplayer only and unlocked with coins.

## Technical details
For ROM hackers and the curious:

- **Scene** `0x80`, `TokenTussleScene` (ov00); tunes `TUNE_BATTLE_LITE` / `TUNE_BATTLE_END`.
- **Placements** `0x0312` (74 records): 4 `BattleEgg` (`0x74`), 4 bases (`0x69`, radius 3.1), 4 start spots (`0xC1`),
  4 `PlayerPortraitBoard` (`0xD9`), 16 weapon balloons in spawn group 103 (only with the weapons option), a
  `Brontosaurus` (`0x9D`), 2 `Pterodactyl` (`0x9E`), a wave simulation (`0x43`), an `ActivationZone` (`0x47`) and a
  ceiling box (`0xB7`).
- **Egg logic** (ov00): `BattleEgg_CanBeTakenBy` refuses a carried or hatching egg, an egg in the taker's own nest, or
  a racer already holding one (racer `+0x208`). `BattleEgg_StateInNest` counts the nest (`+0x20C`) and hatches after
  900 frames (30 s at 30 per second); `BattleEgg_StateHatch` adds to the owner's `+0x220` and spawns a new egg (link
  message `0x1B`). The win check is hatched + in-nest >= 3. Spare eggs are removed by player count at the start.
- **Text** `0x0CF1` (rules), `0x1273` (shop description), `0x0CED` ("FIRE").
- The base-radius note in [docs/formats.md](../docs/formats.md) calls list `0x0312` Whale Bay's; it is this arena's list.

## See also
- [Battle Mode](Battle_Mode.md)
- [Icicle Pyramid](Icicle_Pyramid.md), [Darkwater Beach](Darkwater_Beach.md), [Smokey Castle](Smokey_Castle.md)
- [Dino Domain](Dino_Domain.md), [Plane](Plane.md)
