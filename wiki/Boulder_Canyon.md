# Boulder Canyon

Boulder Canyon is the third track of [Dragon Forest](Dragon_Forest.md): a river run through a rocky gorge,
past a castle whose drawbridge is worked by ringing a big bell. It is a
[Hovercraft](Hovercraft.md)-only course, and in [Adventure Mode](Adventure_Mode.md) it also hides Dragon Forest's
[Wish Key](Wish_Key.md). Its door needs 20 balloons.

| | |
|---|---|
| Type | Track |
| World | [Dragon Forest](Dragon_Forest.md) (track 3 of 4 in the Trophy Race) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Vehicles | Hovercraft only |
| Adventure vehicle | Hovercraft |
| Balloons to enter | 20 (race), 30 ([Balloon Touch Challenge](Balloon_Touch_Challenge.md)) |
| Laps | 3 |
| Music | Boulder Canyon theme |
| T.T.'s time | Hovercraft 2:11.40 |
| Balloon Touch ranks | Bronze 40, Silver 45, Gold 50 balloons |
| Asset IDs | world `0x021A`, objects `0x020E`, Balloon Touch objects `0x02D3` |

## In the game

- **Getting there:** a Dragon Forest track door that needs 20 [Golden Balloons](Golden_Balloon.md).
- **Vehicles:** hovercraft only, in every mode.
- **Laps:** three.
- **What is on the track:**
  - 17 [weapon balloons](Weapon_balloons.md): 5 red, 6 blue, 3 green, 1 yellow, 2 rainbow.
  - 6 [Power-Up Tokens](Power-Up_Token.md).
  - 2 ground [zippers](Zipper.md) and 3 water zippers.
  - 15 [Rare Coins](Rare_Coin.md) (Adventure) and 8 [Silver Coins](Silver_Coin.md)
    ([Silver Coin Challenge](Silver_Coin_Challenge.md)).
  - **The bell and the drawbridge:** hit the big hanging bell and it sets the castle drawbridge moving.
  - Seven floating logs that spin when you drive over them, and seven trees along the banks.
  - Nine spots along the canyon where the music shifts as you pass.
- **Wish Key:** Dragon Forest's [Wish Key](Wish_Key.md) is hidden on this track. It only appears in Adventure
  races. Grab it and it opens the [Wish Race](Wish_Race.md) door in the Dragon Forest hub.
- **Balloon Touch Challenge:** opens after your first win against [Smokey](Smokey.md). 50 balloons and 10
  bananas, with the bell but no drawbridge. Bronze 40, silver 45, gold 50.
- **Trophy race:** race 3 of the Dragon Forest [Trophy Race](Trophy_Race.md).

### Tips and trivia

- Since only one vehicle is allowed, all three of T.T.'s ghost slots hold the same 2:11.40 hovercraft run.
- The European release adjusted the computer racers' route and speed limits on one stretch of the river, likely
  to stop them getting stuck.
- European names: *Canyon aux Boulets* (French), *Geröllschlucht* (German), *Gola dei Macigni* (Italian),
  *Cañón de Piedra* (Spanish). The leftover Japanese text calls it *River Palace*.

## Unused and cut content

- **Reverse Balloon Touch Challenge** (`reverse_btc_boulder_canyon.lev`): set up in the code, level file missing.
  See [Unused content](Unused_content.md) and [../unused.md](../docs/unused.md).

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scenes:** race `0x21` (`forward_boulder_canyon.lev`), BTC `0x35` (`btc_boulder_canyon.lev`), Silver Coin
  `0x49`, Token Tussle `0x5D`, cut reverse BTC `0x71`. Track index 14.
- **Vehicles:** table `0x0208CF7C` entry 14: default 1 (hovercraft), mask 2 (hovercraft only).
- **Door:** track door in `dragon_forest`: `+0x1C` 20, `+0x20` 30.
- **Music:** `TUNE_BOULDER` set (54/55/56). Name text `0x77C`.
- **World `0x021A`:** 132,396 bytes unpacked. Sky `0x0465`; fog on.
- **Placements `0x020E`** (323 records): group 103 `0x93` x5, `0x9A` x6, `0xB6` x3, `0x9C` x1, `0x9B` x2; group 7
  six tokens; group 5 15 `0x92` and the Wish Key `0xA2` (`BattleKey`, key bit 2); group 6 8 `0x68`; zippers 2
  `0x88` + 3 `0x89`. Props: hanging bell `0x55` that drives `Drawbridge` `0xDA`, 7 floating logs `0xD8`, 7 `ShakeTree`s
  `0xA9`, 9 `MusicZone`s `0x64` (track-volume triggers), one wave simulation.
- **T.T. ghosts:** hovercraft `0x13E1`; car slot `0x13E0` and plane slot `0x13E2` are copies of it.
- **Balloon Touch:** placements `0x02D3`, 10 `TouchBanana`, bell `0x55` and music zones, no `Drawbridge`;
  thresholds 40/45.
- **CPU speed scale:** 1.005 normal / 1.05 hard for the hovercraft.
- **Trophy cup:** cup 3, race 3.
- **EUR:** the placement list is reordered; hovercraft AI speed caps (150/50/100) are added and some AI nodes moved
  near (-12, -70).
- **Cut reverse BTC `0x71`:** placement asset `0x025B`, not in `assets.bin`.

## See also

- [Dragon Forest](Dragon_Forest.md) - [Wish Key](Wish_Key.md) - [Wish Race](Wish_Race.md) -
  [Hovercraft](Hovercraft.md) - [Haunted Woods](Haunted_Woods.md)
