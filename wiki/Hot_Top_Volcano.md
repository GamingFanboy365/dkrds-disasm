# Hot Top Volcano

Hot Top Volcano is the fourth and last track of [Dino Domain](Dino_Domain.md): a course around and through a
steaming volcano. The car is not allowed here, so in [Adventure Mode](Adventure_Mode.md) you fly it in the
[Plane](Plane.md), with the [Hovercraft](Hovercraft.md) as the only other choice in the other modes. Its door needs
five balloons.

| | |
|---|---|
| Type | Track |
| World | [Dino Domain](Dino_Domain.md) (track 4 of 4) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Hovercraft, Plane |
| Adventure vehicle | Plane |
| Balloons to enter | 5 (race), 10 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Hot Top Volcano theme |
| T.T.'s times | Hovercraft 2:11.70, Plane 1:45.50 |
| Balloon Touch ranks | Bronze 25, Silver 35, Gold 50 balloons |
| Asset IDs | world `0x0219`, objects `0x01E4`, Balloon Touch objects `0x02A3` |

## In the game

- **Getting there:** a Dino Domain track door that needs 5 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** plane (the default, used in Adventure and the [Trophy Race](Trophy_Race.md)) or hovercraft.
- **Laps:** three.
- **What is on the track:**
  - 17 [weapon balloons](Weapon_balloons.md), all red (8) or blue (9): the most of any Dino Domain track.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - No ground [zippers](Zipper.md) at all, only 3 air rings for the plane.
  - 14 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - 20 volcanic **steam plumes** that hiss and flare, a **brontosaurus**, and **three pterodactyls** (one smaller
    than the others). The animals do not appear in [Time Trial](Time_Trial.md).
- **Balloon Touch Challenge:** after the first win against [Tricky](Tricky.md); 50 balloons, 11 bananas, three
  pterodactyls and the steam plumes. Bronze 25, silver 35, gold 50.
- **Trophy race:** the last race of the Dino Domain [Trophy Race](Trophy_Race.md), flown in the plane.

### Tips and trivia

- This is the busiest track in its world: its object list is the largest of all the Dino Domain, Snowflake
  Mountain and Sherbet Island tracks (485 entries, including 71 checkpoints), and its world is split into 33
  sections, one of only three worlds in the game with more than 32.
- The brontosaurus here is drawn at a smaller scale than its cousins on Ancient Lake and Fossil Canyon.
- The sky dome is the same one used in the Fire Mountain [battle arena](Fire_Mountain.md).
- European names: *Volcan Bouillant* (French), *Glutvulkan* (German), *Vulcano Ardente* (Italian),
  *Volcán Ardiente* (Spanish). The leftover Japanese text calls it *Magma Volcano*.

## Unused and cut content

- **Ghost copy:** the slot for a T.T. car ghost holds a byte-for-byte copy of his hovercraft ghost. Since the car
  is not allowed, it can never be raced.
- **Reverse Balloon Touch Challenge** (`reverse_btc_hot_top_volcano.lev`): defined, file missing. See
  [Unused content](Unused_content.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x18` (`forward_hot_top_volcano.lev`), BTC `0x2C`, Silver Coin `0x40`, Token Tussle `0x54`,
  cut reverse BTC `0x68` (placement asset `0x0231` absent). Track index 3.
- **Vehicles:** `0x0208CF7C` entry 3 = default 2 (plane), mask 6 (hovercraft + plane). Callers that pick the
  Adventure/Trophy vehicle: `RaceDoorMenu_StartSelected`, `TrophyRace_Start` (both `Track_GetDefaultVehicle`).
- **Door:** `0xD6` in `dino_domain`: `+0x1C` 5, `+0x20` 10.
- **Music:** `TUNE_HOT_TOP_LITE` / `_FINISH` / `_REPLAY` (27/28/29); bank `BANK_HOT_TOP_LITE` is also used by
  `TUNE_INDI_TENT` (Taj's tent). Announcer `SE_HotTopVolcano` (94); name text `0x771`.
- **World `0x0219`:** 33 segments (two visibility words per segment), 2,692 triangles, 1,886 vertices, 22 textures
  (125,460 bytes). Sky `0x045A` (also `battle_fire_mountain`).
- **Placements `0x01E4`** (485 records): 71 checkpoints, 148 ground nodes (lanes 0-2), 119 air nodes (lanes
  100-101), 13 camera spots, 29 spline paths (100-103 for animals, 200 intro, the rest ID 0). Group 103: `0x93`
  x8, `0x9A` x9, `Brontosaurus` (scale 1.0, path 102), 3 `Pterodactyl` (paths 100, 101, 103; the last at scale
  1.0 instead of 2.0), 2 `ActivationZone`. Group 7: all six `0x94`-`0x99`. Group 5: 14 `0x92`. Group 6: 8 `0x68`.
  Zippers: 3 `0x8A` (group 202) only. 20 `BillboardProp` `0x53` (steam plume, `SE_lava_flare`), 1 wave simulation.
- **T.T. ghosts:** car slot `0x13C5` (copy of hovercraft `0x13C6`), plane `0x13C7`.
- **Balloon Touch `0x02A3`:** 50 `TouchBalloon`, 11 `TouchBanana`, 3 `Pterodactyl`, 20 steam plumes; 25/35.
- **EUR:** identical world and placements.

## See also

- [Dino Domain](Dino_Domain.md) - [Jungle Falls](Jungle_Falls.md) - [Tricky](Tricky.md) - [Boss races](Boss_races.md)
- [Plane](Plane.md)
