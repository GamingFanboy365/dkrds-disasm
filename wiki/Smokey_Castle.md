# Smokey Castle

Smokey Castle is the token-grabbing battle arena, set in the grounds of the dragon [Smokey](Smokey.md)'s castle.
Everyone drives a [Car](Car.md), picks up the tokens scattered around the grounds and carries them back to their own
base. The first player to bank 10 tokens wins. On DS it is one of the four multiplayer [Battle Mode](Battle_Mode.md)
arenas, sold by [Taj](Taj.md) as "Battle Track 4".

| | |
|---|---|
| Type | Battle arena |
| First appearance | Diddy Kong Racing (N64, 1997), as Dragon Forest's arena |
| Mode | [Battle Mode](Battle_Mode.md), multiplayer only |
| Vehicle | [Car](Car.md) |
| Goal | bring 10 tokens back to your base |
| Unlock | "Battle Track 4", 30 coins in [Taj's Wishes Menu](Taj_Wishes_Menu.md) |
| Asset IDs | scene `0x83` (`battle_smokeys_castle.lev`); world `0x0326`; placements `0x031B` |

## In the game
The rules screen says: "Collect the tokens and bring them back to your base before the other players do!"

- **Tokens:** 10 tokens lie around the castle grounds. Drive into one to pick it up; the tokens you carry trail behind
  your car.
- **Bases:** each player has a base, marked by a framed portrait of their character. Drive into it with tokens and they
  fly into your base and count toward your score.
- **Getting hit:** a hit makes you scatter the tokens you are carrying, and anyone can grab them.
- **Tokens come back:** a banked or dropped token returns to its starting spot after a minute, so the supply never runs
  out.
- **Winning:** the first player to bank 10 tokens wins.
- **Weapons:** [weapon balloons](Weapon_balloons.md) only appear when weapons are switched on in the multiplayer
  options.
- **Scenery:** ten trees around the grounds can be shaken with the stylus.

### Tips
- Bank often. Carrying a long trail of tokens makes you a juicy target.
- Tokens waiting at their spots are marked on the minimap, so use it to plan your route.

## Differences from the N64 version
On N64, Smokey Castle was Dragon Forest's battle stage in Adventure, reached with the world's key, and winning it gave a
piece of T.T.'s amulet. On DS it is multiplayer only and unlocked with coins.

## Technical details
For ROM hackers and the curious:

- **Scene** `0x83`, `TokenTussleScene` (ov00); tunes `TUNE_BATTLE_LITE` / `TUNE_BATTLE_END`.
- **Placements** `0x031B` (82 records): 10 `TussleToken` (`0x75`), 4 bases (`0x69`, radius 3.5), 4 start spots
  (`0xC1`), 4 `PlayerPortraitBoard` (`0xD9`), 27 weapon balloons in spawn group 103 (only with the weapons option),
  10 `ShakeTree` (`0xAA`) and a wave simulation (`0x43`).
- **Token logic** (ov00): `TussleToken_OnCollide` picks a token up; carried tokens follow a `CarryTrailNode` chain and
  `TussleToken_ScatterDrop` throws them out on a hit. At a base, `DepositTokens` (link message `0x1E`) sends them
  flying in (`TussleToken_StateFlyToBase`, 47 frames) and adds to racer `+0x220`. Banked tokens
  (`TussleToken_StateDeposited`) and tokens left on the ground (`TussleToken_StateOnGround`) return to their placement
  after `0x708` frames (60 s). 10 banked tokens win.
- `Racer_FinishTokenTussle` uses a special control mode for scene `0x83` at the end.
- **Text** `0x0D06` (rules), `0x1276` (shop description), `0x0CF0` ("SMOKEY").

## See also
- [Battle Mode](Battle_Mode.md)
- [Fire Mountain](Fire_Mountain.md), [Icicle Pyramid](Icicle_Pyramid.md), [Darkwater Beach](Darkwater_Beach.md)
- [Smokey](Smokey.md), [Dragon Forest](Dragon_Forest.md)
