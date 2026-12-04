# Fossil Canyon

Fossil Canyon is the second track of [Dino Domain](Dino_Domain.md): a long canyon course with a brontosaurus on the ground and pterodactyls overhead. It needs two balloons and accepts every vehicle; in
[Adventure Mode](Adventure_Mode.md) you race it in the [Car](Car.md).

| | |
|---|---|
| Type | Track |
| World | [Dino Domain](Dino_Domain.md) (track 2 of 4) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Car, Hovercraft, Plane |
| Adventure vehicle | Car |
| Balloons to enter | 2 (race), 7 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Fossil Canyon theme |
| T.T.'s times | Car 1:48.80, Hovercraft 2:06.93, Plane 1:43.03 |
| Balloon Touch ranks | Bronze 25, Silver 35, Gold 50 balloons |
| Asset IDs | world `0x0225`, objects `0x01DE`, Balloon Touch objects `0x029D` |

## In the game

- **Getting there:** a Dino Domain track door that opens once you hold 2 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** car, hovercraft or plane; Adventure and the [Trophy Race](Trophy_Race.md) use the car.
- **Laps:** three.
- **What is on the track:**
  - 15 [weapon balloons](Weapon_balloons.md) in a normal race: 4 red, 3 blue and 8 green (more green than on
    any other Dino Domain track).
  - 5 [Power-Up Tokens](Power-Up_Token.md).
  - 4 ground [zippers](Zipper.md), plus 5 air rings that only appear for the plane.
  - 19 [Rare Coins](Rare_Coin.md) (Adventure only) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md) only).
  - A **brontosaurus** and **two pterodactyls** flying set paths. Like the weapon balloons, they are absent in
    [Time Trial](Time_Trial.md).
  - 8 burning torch flames, 19 shakeable trees and a school of jumping fish, plus two spots where a dinosaur roar
    sounds now and then.
- **Token Tussle:** 4 extra red balloons appear when the track is used for Token Tussle.
- **Balloon Touch Challenge:** unlocked after the first win against [Tricky](Tricky.md). 50 balloons to pop, 15
  bananas to drag into the sack; the two pterodactyls fly here too. Bronze at 25, silver at 35, gold at 50.
- **Trophy race:** race 2 of the Dino Domain [Trophy Race](Trophy_Race.md).

### Tips and trivia

- The torches here are the same flame object Taj uses in his "blow out the torches" challenge, but on a race
  track the game swaps in a plain flame sprite, so you cannot blow them out.
- The plane is the fastest way round: T.T.'s plane time is almost six seconds better than his car time and
  about 24 seconds better than his hovercraft time.
- European names: *Canyon aux Fossiles* (French), *Fossilienschlucht* (German), *Canyon Roccioso* (Italian),
  *Cañón de Fósiles* (Spanish). The leftover Japanese text uses its N64 Japanese name, roughly
  *Sunset Canyon*.

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_fossil_canyon.lev`): defined, but its level file is not on
  the cartridge. See [Unused content](Unused_content.md).
- The world model is also listed by the unused test levels `ARTUROTESTLEVEL` and `TREVTESTLEVEL` and the unused
  `ALL_TRACKS` bundles.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x16` (`forward_fossil_canyon.lev`), BTC `0x2A` (`btc_fossil_canyon.lev`), Silver Coin
  `0x3E`, Token Tussle `0x52`, cut reverse BTC `0x66` (file missing; its def names placement asset `0x022B`, absent
  from `assets.bin`). Track index 1.
- **Vehicles:** `0x0208CF7C` entry 1 = default 0 (car), mask 7 (`Track_IsVehicleAllowed` `0x02041224`).
- **Door:** `0xD6` record in `dino_domain` (`0x00ED`): `+0x1C` 2, `+0x20` 7.
- **Music:** `TUNE_FOSSIL_CANYON_LITE` / `_FINISH` / `_REPLAY` (21/22/23). Announcer `SE_FossilCanyon` (102).
  Name text `0x76F`.
- **World `0x0225`:** 22 segments, 2,419 triangles, 1,573 vertices, 30 textures (139,010 bytes). Sky model
  `0x045B` (shared with Pirate Lagoon).
- **Placements `0x01DE`** (351 records): 42 checkpoints, 88 ground nodes (lanes 0-2), 65 air nodes (lanes
  100-101), 11 camera spots, paths 100-102 and 200. Group 103: `0x93` x4, `0x9A` x3, `0xB6` x8,
  `Brontosaurus` (path 102), 2 `Pterodactyl` (paths 100/101), one `ActivationZone`. Group 101: `0x93` x4.
  Group 7: `0x95`-`0x99`. Group 5: 19 `0x92`. Group 6: 8 `0x68`. Zippers: 4 `0x88`, 5 `0x8A` (group 202).
  Props: 8 type `0x5B` (outside a hub, `Object_CreateByType` builds type `0x5B` as a `BillboardProp`, flame
  `0x0475`, not a `BlowOutTorch`), 2 `AmbientSoundEmitter` (`SE_dino_roar`), 19 `ShakeTree`, `FishSchool`.
- **T.T. ghosts:** car `0x13BF`, hovercraft `0x13C0`, plane `0x13C1`.
- **Balloon Touch `0x029D`:** 50 `TouchBalloon`, 15 `TouchBanana`, 2 `Pterodactyl`, 8 torch flames; thresholds
  25/35 (def `+0x18`/`+0x1A`).
- **EUR:** identical world and placements.

## See also

- [Dino Domain](Dino_Domain.md) - [Ancient Lake](Ancient_Lake.md) - [Jungle Falls](Jungle_Falls.md) -
  [Taj Challenges](Taj_Challenges.md)
