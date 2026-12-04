# Amulets

There are two amulets in [Adventure Mode](Adventure_Mode.md), each split into four pieces. **Wizpig's amulet** is won
piece by piece from the four world guardians, and completing it opens the giant Wizpig head on
[Timber's Island](Timbers_Island.md) for your first race against [Wizpig](Wizpig.md). **T.T.'s amulet** is won by
beating [T.T.](TT.md) in the four [Wish Races](Wish_Race.md), and its door stands in
[Future Fun Land](Future_Fun_Land.md).

| | |
|---|---|
| Type | Collectible (Adventure progress) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Number | 2 amulets, 4 pieces each |
| Wizpig's amulet | one piece for each guardian's second defeat |
| T.T.'s amulet | one piece for each [Wish Race](Wish_Race.md) won in Adventure |
| Asset IDs | cutscenes `0xAD`-`0xB0` (Wizpig), `0xA9`-`0xAC` (T.T.) |

## In the game

### Wizpig's amulet
- Each of the four guardians, [Tricky](Tricky.md), [Bluey](Bluey.md), [Bubbler](Bubbler.md) and
  [Smokey](Smokey.md), gives up one piece when you beat them for the **second** time (the rematch after the
  [Balloon Touch Challenges](Balloon_Touch_Challenge.md)). The guardian tells you: "You've earned a PIECE of the
  AMULET! Now try the TROPHY CHALLENGE!"
- A short scene counts the pieces down: "WIZPIG AMULET SECTION GAINED, THREE PARTS REMAIN!" ... "EXCELLENT!!! THE
  WIZPIG AMULET IS NOW COMPLETE!" Each piece also adds to the big Wizpig head statue on the island.
- With all four pieces, the stone head opens its mouth and you can race Wizpig for the first time. See
  [Boss races](Boss_races.md).

### T.T.'s amulet
- Find a world's [Wish Key](Wish_Key.md), open its Wish Door and beat T.T. in the [Wish Race](Wish_Race.md) behind
  it. Each win gives one piece: "Congratulations, you have won a piece of the T.T. amulet."
- Four worlds have a key, so there are four pieces. A scene counts them down, ending with "FANTASTIC!!! THE T.T.
  AMULET IS NOW COMPLETE!"
- In [Future Fun Land](Future_Fun_Land.md) a double door says "To enter this door, you must first collect all four
  pieces of T.T.'s amulet!" Its look changes as you collect pieces, and it opens once the amulet is complete.
- Your T.T. amulet count also decides whether the single player and multiplayer Wish Race items show up in
  [Taj's Wishes Menu](Taj_Wishes_Menu.md): free T.T. once and you can buy them.

### Adventure 2
[Adventure 2](Adventure_2.md) clears the amulet pieces so you win them again. Outside Adventure 2, the game treats
T.T.'s amulet as complete once Adventure 2 has started, so nothing you unlocked with it disappears.

## Differences from the N64 version
- On N64 the T.T. amulet pieces came from the battle arenas, opened by the four keys. On DS the keys open Wish Doors,
  and the pieces come from Wish Races.

## Technical details
For ROM hackers and the curious:

- **Wizpig's amulet:** no counter of its own. `Progress_CountAmuletPieces` (`0x020403D8`) counts the four
  second-defeat flags `0x40` / `0x100` / `0x400` / `0x1000` (`BossScene_GetBeatenFlags`). `Progress_GetAmuletCutscene`
  maps 1-4 pieces to cutscenes `0xAD`-`0xB0`; texts `0x10A3`-`0x10A6`. Guardian lines `0x05AD`, `0x05B1`, `0x05B4`,
  `0x05B7`. The head's mouth-opening scene is `0xB5`.
- **T.T.'s amulet:** Progress `+0x25`, one bit per world hub. `RaceScene_SaveResults` sets it with
  `Progress_SetFlags25` when `Scene_IsWishRace` is true. `Progress_CountFlags25` (`0x0203FBDC`) counts the bits and
  returns 4 in game mode 0 once Adventure 2 has started. Cutscenes `0xA9`-`0xAC`; texts `0x13B7`,
  `0x142E`-`0x1431`.
- **Users of the count:** `HubDoor_CreateZones` (Future Fun Land door, type `0xD1`, text `0x1372`, models
  `0x4DB`-`0x4DD`), `RaceScene_ChooseNextScene`, `TT_BeginEncounter`, `ShopItem_IsAvailable` (Wish Race items need
  more than 0) and `TrackEditorScene_Load`. The `0xD1` door has no warp trigger of its own; it is a door that opens
  in place.

## See also
- [Wish Key](Wish_Key.md), [Wish Race](Wish_Race.md), [T.T.](TT.md)
- [Boss races](Boss_races.md), [Wizpig](Wizpig.md)
- [Adventure Mode](Adventure_Mode.md), [Future Fun Land](Future_Fun_Land.md)
