# Rare Coin

Rare Coins are the money of Diddy Kong Racing DS. They are gold coins with an "R" on them, floating in bubbles on the
Adventure tracks and hidden around [Timber's Island](Timbers_Island.md). You spend them in
[Taj's Wishes Menu](Taj_Wishes_Menu.md) on [vehicle upgrades](Vehicle_upgrades.md), new tracks, modes and tools. They
take the place of the N64 game's bananas, which made you faster instead.

| | |
|---|---|
| Type | Collectible (currency) |
| First appearance | New in DS (replaces the N64 bananas) |
| On tracks | 357 over the 20 Adventure tracks, 12-30 per track |
| Maximum | 9,999 |
| Spent at | [Taj's Wishes Menu](Taj_Wishes_Menu.md) |
| Asset IDs | track coin object `0x92`, hub coin `0x10A`; model `0x618` |

## In the game

### Getting coins
- **On the tracks:** coins float along the 20 Adventure tracks in single player [Adventure](Adventure_Mode.md) and
  [Adventure 2](Adventure_2.md). Each one adds 1 to your total. There are none on the [DK Island](DK_Island.md)
  tracks.
- **You must win:** coins picked up in a race are only kept if you finish **1st**. Lose, and the race's coins are
  gone.
- **On the island:** rub trees with the stylus until a coin drops out, crack open the weak walls for a few coins each,
  and try the scratch cards.
- **[Balloon Touch Challenge](Balloon_Touch_Challenge.md):** drag the coins you pass into your pouch.
- **Boss touch challenges:** the third challenge against each boss pays 100 coins the first time you win it, and 1
  coin each time after that.
- The counter stops at 9,999.

### Coins per track

| Track | Coins | Track | Coins |
|---|---|---|---|
| [Ancient Lake](Ancient_Lake.md) | 19 | [Crescent Island](Crescent_Island.md) | 17 |
| [Fossil Canyon](Fossil_Canyon.md) | 19 | [Pirate Lagoon](Pirate_Lagoon.md) | 22 |
| [Jungle Falls](Jungle_Falls.md) | 14 | [Treasure Caves](Treasure_Caves.md) | 19 |
| [Hot Top Volcano](Hot_Top_Volcano.md) | 14 | [Windmill Plains](Windmill_Plains.md) | 23 |
| [Everfrost Peak](Everfrost_Peak.md) | 14 | [Greenwood Village](Greenwood_Village.md) | 14 |
| [Walrus Cove](Walrus_Cove.md) | 17 | [Boulder Canyon](Boulder_Canyon.md) | 15 |
| [Snowball Valley](Snowball_Valley.md) | 13 | [Haunted Woods](Haunted_Woods.md) | 18 |
| [Frosty Village](Frosty_Village.md) | 25 | [Spacedust Alley](Spacedust_Alley.md) | 15 |
| [Whale Bay](Whale_Bay.md) | 12 | [Darkmoon Caverns](Darkmoon_Caverns.md) | 20 |
| | | [Spaceport Alpha](Spaceport_Alpha.md) | 30 |
| | | [Star City](Star_City.md) | 17 |

### Spending coins
| Item | Price |
|---|---|
| Race Bodywork | 25 |
| Downforce, Air, Customized | 50 (Basic), 100 (A or B) |
| Sprint | 50 / 100; on the car 70 / 140 |
| Each [DK Island](DK_Island.md) track | 80 |
| Coin Challenge, Coin Challenge Mirror | 20 each |
| SP Wish Race, MP Wish Race, MP Token Tussle | 50 each |
| Each battle arena | 30 |
| [Billboard Editor](Billboard_Editor.md), [Sound Recorder](Sound_Recorder.md) | 50 each |

Paint is free. If you cannot afford something, the game tells you to go and pick up coins while racing.

### Tips
- [Spaceport Alpha](Spaceport_Alpha.md) has the most coins (30), then [Frosty Village](Frosty_Village.md) (25) and
  [Windmill Plains](Windmill_Plains.md) (23). Replaying a won race in Adventure is a quick way to earn more.
- Watch out for the green Trickster weapon: its five fake coins look exactly like real ones. See
  [Weapon balloons](Weapon_balloons.md).

## Differences from the N64 version
- The N64 bananas made you faster. DS coins have no effect on speed; they are saved as money instead.

## Technical details
For ROM hackers and the curious:

- **Track coins:** `Banana` class, type `0x92`, model `0x618`; 357 placed on the 20 Adventure tracks, in placement
  group 5, which is spawned only in single player Adventure or Adventure 2.
- **Pickup:** `Banana_OnRacerHit` adds 1 to racer `+0x234` (`SE_banana`, 45). `Racer_Init` starts the racer with the
  saved total. `RaceScene_SaveResults` writes it back with `Progress_SetCoins` only when the player finishes 1st.
- **Total:** Progress `+0x28`; `Progress_AddCoins` / `Progress_SubCoins` clamp it to 0-9999.
- **Hub coins:** `HubCoin` `0x10A`, +1 each, dropped by rubbed trees (after 10 rubs) and cracked walls (2-4).
  `ScratchCardGame` pays out with `SE_cash_register`.
- **Balloon Touch coins:** `TouchBanana` `0x58`, counted in `BalloonChallengeScene_StateResults`.
- **Boss:** `BossScene_StateFinish` adds 100 coins on the first win of the third (touch) challenge, 1 afterwards.
- **Shop:** item table `0x0209A270`; not-enough-coins text `0xB75`.

## See also
- [Taj's Wishes Menu](Taj_Wishes_Menu.md), [Vehicle upgrades](Vehicle_upgrades.md)
- [Silver Coin](Silver_Coin.md), [Golden Balloon](Golden_Balloon.md)
