# Haunted Woods

Haunted Woods is the fourth and last track of [Dragon Forest](Dragon_Forest.md): a short, spooky lap through a
dark forest and a creepy village, with ghostly [Wizpig](Wizpig.md) heads drifting through the air. You race it in
the [Car](Car.md) in [Adventure Mode](Adventure_Mode.md), or in the [Hovercraft](Hovercraft.md). Its door needs 22
balloons.

| | |
|---|---|
| Type | Track |
| World | [Dragon Forest](Dragon_Forest.md) (track 4 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft |
| Adventure vehicle | Car |
| Balloons to enter | 22 (race), 35 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Haunted Woods theme |
| T.T.'s times | Car 1:18.60, Hovercraft 1:34.60 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x0221`, objects `0x0214`, Balloon Touch objects `0x02D9` |

## In the game

- **Getting there:** the last Dragon Forest track door, which needs 22 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car (default) or hovercraft. No plane.
- **Laps:** three.
- **What is on the track:**
  - 13 [weapon balloons](Weapon_balloons.md): 5 red, 6 green, 1 yellow, 1 rainbow, and no blue ones at all.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 5 ground [zippers](Zipper.md).
  - 18 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - Six see-through Wizpig heads floating along set paths, a water fountain, three hanging bells that swing and
    clang when you hit them, and spooky background sounds.
- **Balloon Touch Challenge:** opens after your first win against [Smokey](Smokey.md). 50 balloons and 7
  bananas, with the ghost heads floating around. Bronze 40, silver 45, gold 50. It has its own sky, used nowhere
  else.
- **Trophy race:** the final race of the Dragon Forest [Trophy Race](Trophy_Race.md).

### Tips and trivia

- This is the shortest course in its world: T.T.'s car ghost laps it in just 1:18.60 for all three laps.
- Oddly, the computer cars are a little *faster* here in normal races than in the harder modes
  ([Adventure 2](Adventure_2.md), online races and Adventure trophy races), the reverse of every other Dragon Forest, Future Fun Land
  and DK Island track.
- European names: *Bois Possédé* (French), *Spukwald* (German), *Boschi Stregati* (Italian), *Bosque Encantado*
  (Spanish). The leftover Japanese text calls it *Ghost Woods*.

## Unused and cut content

- **An unused camera spot:** one of the placed race-camera viewpoints can never be picked by the camera code.
  See [Unused content](Unused_content.md).
- **Ghost copy:** the plane slot of T.T.'s ghosts is a copy of the car ghost; the plane is not allowed.
- **Reverse Balloon Touch Challenge** (`reverse_btc_haunted_woods.lev`): set up in the code, level file missing.
  See [../unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x24` (`forward_haunted_woods.lev`), BTC `0x38` (`btc_haunted_woods.lev`), Silver Coin `0x4C`,
  Token Tussle `0x60`, cut reverse BTC `0x74`. Track index 15.
- **Vehicles:** table `0x0208CF7C` entry 15: default 0 (car), mask 3 (car + hovercraft).
- **Door:** track door in `dragon_forest`: `+0x1C` 22, `+0x20` 35.
- **Music:** `TUNE_HAUNTED_WOODS` set (45/46/47). Name text `0x77D`.
- **World `0x0221`:** 192,088 bytes unpacked. Race sky `0x0470`; the BTC uses sky `0x0462`, which only
  `btc_haunted_woods` loads among the live scenes. Fog on.
- **Placements `0x0214`** (259 records): group 103 `0x93` x5, `0xB6` x6, `0x9C` x1, `0x9B` x1 (no `0x9A`); group 7
  six tokens; group 5 18 `0x92`; group 6 8 `0x68`; 5 `0x88` zippers. Props: `WizpigGhostHead` `0xBB` x6,
  `WaterFountain` `0x3A`, `HangingBell` `0x52` x3, 2 ambient sound emitters.
- **T.T. ghosts:** car `0x13E9`, hovercraft `0x13EA`, plane slot `0x13EB` (copy of the car ghost).
- **Balloon Touch:** placements `0x02D9`, 7 `TouchBanana`, ghost heads; thresholds 40/45.
- **CPU speed scale** (`Racer_GetTrackSpeedScale`, normal/hard): car **1.12/1.05** (hard is lower; the only
  such case among scenes `0x21`-`0x28` and `0xC0`-`0xC3`), hovercraft 1.04/1.05.
- **Camera:** one spot in `0x0214` is ruled out by `TrackCamera_FindSpotForSegment` (see `../docs/unused.md`).
- **Trophy cup:** cup 3, race 4.
- **Cut reverse BTC `0x74`:** sky `0x0462`, placement asset `0x0261` (not in `assets.bin`).

## See also

- [Dragon Forest](Dragon_Forest.md) - [Boulder Canyon](Boulder_Canyon.md) - [Smokey](Smokey.md) -
  [Boss races](Boss_races.md) - [Wizpig](Wizpig.md)
