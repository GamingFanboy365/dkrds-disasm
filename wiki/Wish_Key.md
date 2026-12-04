# Wish Key

Wish Keys are four hidden keys, one in each of the first four worlds of [Adventure Mode](Adventure_Mode.md). Each key
sits somewhere on one track of its world. Find it and the world's **Wish Door** opens. Behind
it, [T.T.](TT.md) is trapped by Wizpig, and freeing him leads to a [Wish Race](Wish_Race.md) and a piece of his amulet.

| | |
|---|---|
| Type | Collectible (Adventure progress) |
| First appearance | Diddy Kong Racing (N64, 1997), as the battle keys |
| Number | 4, one per world |
| Opens | the Wish Door in each world |
| Asset IDs | objects `0xA1`-`0xA4`; models `0x75A`-`0x75D` |

## In the game

### Where they are

| World | Track |
|---|---|
| [Dino Domain](Dino_Domain.md) | [Ancient Lake](Ancient_Lake.md) |
| [Snowflake Mountain](Snowflake_Mountain.md) | [Snowball Valley](Snowball_Valley.md) |
| [Sherbet Island](Sherbet_Island.md) | [Crescent Island](Crescent_Island.md) |
| [Dragon Forest](Dragon_Forest.md) | [Boulder Canyon](Boulder_Canyon.md) |

- Each world's key has its own design.
- Keys only appear in single player Adventure. Drive through one to grab it; you get a sparkle and a jingle.
- After the race a short scene shows the key, and the world's Wish Door is open from then on.

### The Wish Door
- Each of the four world hubs has a double door with T.T. stuck behind it. Before you have the key, he calls out:
  "Help me! WizPig has trapped me behind this door..."
- With the key, the door opens ("Well done! The Wish Door is now open.") and you can take on T.T. in a
  [Wish Race](Wish_Race.md).
- Winning a world's Wish Race gives a piece of T.T.'s amulet. See [Amulets](Amulets.md).

## Differences from the N64 version
- On N64 the four keys opened the battle arenas, which gave the T.T. amulet pieces. On DS the keys open Wish Doors, the
  amulet pieces come from [Wish Races](Wish_Race.md), and the arenas moved to [Battle Mode](Battle_Mode.md).

## Technical details
For ROM hackers and the curious:

- **Objects:** `BattleKey` class (the internal name keeps the N64 use).

  | Type | Track | Model | Progress `+0x24` bit | Cutscene |
  |---|---|---|---|---|
  | `0xA1` | Ancient Lake | `0x75B` | `0x1` | `0x97` DINOKEY |
  | `0xA2` | Boulder Canyon | `0x75A` | `0x2` | `0x98` DRAGONKEY |
  | `0xA3` | Snowball Valley | `0x75C` | `0x4` | `0x99` ICEKEY |
  | `0xA4` | Crescent Island | `0x75D` | `0x8` | `0x9A` BEACHKEY |

  Each type is placed once, in placement group 5 (single player Adventure only). Pickup spawns `SparkleBurst` (`0x38`)
  and plays `SE_key_01`.
- **Wish Door:** a `HubDoor` (`0xD2`) double door in each world hub. Texts `0x05A3` (locked) and `0x1295` (opened).

## See also
- [Wish Race](Wish_Race.md), [T.T.](TT.md), [Amulets](Amulets.md)
- [Adventure Mode](Adventure_Mode.md)
