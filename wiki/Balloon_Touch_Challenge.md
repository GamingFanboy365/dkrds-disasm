# Balloon Touch Challenge

The Balloon Touch Challenge (BTC) is the DS game's touch-screen twist on every track. Instead of driving, you sit on
[Taj](Taj.md)'s magic carpet as it flies one lap of the course, and you pop as many of the 50 balloons along the way as
you can by tapping them with the stylus. Coins float by too: drag them into your pouch. Reaching the bronze mark the
first time wins a [Golden Balloon](Golden_Balloon.md), so the 20 challenges are a big part of
[Adventure Mode](Adventure_Mode.md).

| | |
|---|---|
| Type | Game mode / touch-screen challenge |
| First appearance | new in DS |
| Players | 1 |
| Tracks | the 20 original tracks |
| Balloons per track | 50 |
| Ranks | bronze, silver, gold (gold = all 50) |
| Reward | 1 [Golden Balloon](Golden_Balloon.md) for the first bronze on each track |
| Asset IDs | scenes `0x29`-`0x3C`; balloon object `0x56`, coin object `0x58` |

## In the game
Taj explains it the first time: fly around one lap, pop as many balloons as you can with the stylus, drag coins into
your pouch if you have time, and pass the bronze mark to complete the challenge.

- **Opening them:** in Adventure, a world's track doors lead to the Balloon Touch Challenges once you have beaten that
  world's boss the first time. Each door has its own balloon requirement for the challenge (see
  [Adventure Mode](Adventure_Mode.md)). In [Future Fun Land](Future_Fun_Land.md) they open once all four races there
  are won.
- **Why they matter:** all four in a world at bronze or better are needed for the second boss race. Your best medal
  on each track also unlocks that track in the [Silver Coin Challenge](Silver_Coin_Challenge.md), and gold on all 20
  opens the DK Island coin challenges.
- **Coins:** the coins you drag into the pouch are real [Rare Coins](Rare_Coin.md) added to your purse.

### Rank thresholds

| World | Track | Bronze | Silver | Gold | Coins on the lap |
|---|---|---|---|---|---|
| [Dino Domain](Dino_Domain.md) | [Ancient Lake](Ancient_Lake.md) | 25 | 35 | 50 | 16 |
| | [Fossil Canyon](Fossil_Canyon.md) | 25 | 35 | 50 | 15 |
| | [Jungle Falls](Jungle_Falls.md) | 25 | 35 | 50 | 8 |
| | [Hot Top Volcano](Hot_Top_Volcano.md) | 25 | 35 | 50 | 11 |
| [Snowflake Mountain](Snowflake_Mountain.md) | [Everfrost Peak](Everfrost_Peak.md) | 35 | 40 | 50 | 12 |
| | [Walrus Cove](Walrus_Cove.md) | 35 | 40 | 50 | 14 |
| | [Snowball Valley](Snowball_Valley.md) | 35 | 40 | 50 | 9 |
| | [Frosty Village](Frosty_Village.md) | **28** | 40 | 50 | 13 |
| [Sherbet Island](Sherbet_Island.md) | [Whale Bay](Whale_Bay.md) | 40 | 45 | 50 | 10 |
| | [Crescent Island](Crescent_Island.md) | 40 | 45 | 50 | 13 |
| | [Pirate Lagoon](Pirate_Lagoon.md) | 40 | 45 | 50 | 10 |
| | [Treasure Caves](Treasure_Caves.md) | 40 | 45 | 50 | 7 |
| [Dragon Forest](Dragon_Forest.md) | [Windmill Plains](Windmill_Plains.md) | 40 | 45 | 50 | 12 |
| | [Greenwood Village](Greenwood_Village.md) | 40 | 45 | 50 | 12 |
| | [Boulder Canyon](Boulder_Canyon.md) | 40 | 45 | 50 | 10 |
| | [Haunted Woods](Haunted_Woods.md) | 40 | 45 | 50 | 7 |
| [Future Fun Land](Future_Fun_Land.md) | [Spacedust Alley](Spacedust_Alley.md) | 40 | 45 | 50 | 14 |
| | [Darkmoon Caverns](Darkmoon_Caverns.md) | 40 | 45 | 50 | 12 |
| | [Spaceport Alpha](Spaceport_Alpha.md) | 40 | 45 | 50 | 10 |
| | [Star City](Star_City.md) | 40 | 45 | 50 | 10 |

Frosty Village is the odd one out: its bronze mark is 28, while the rest of Snowflake Mountain asks for 35.
Across all 20 laps there are 225 coins to drag in.

### Tips
- Coins only pay if they reach the pouch, so drag them all the way in.
- Only the first bronze gives a balloon, but your best medal is always kept, so it is worth coming back for silver
  and gold (they matter for the coin challenges).

## Differences from the N64 version
This mode is new. On N64, the second visit to each track in Adventure was a silver coin challenge; on DS that slot
went to the Balloon Touch Challenge, and the coin hunt became the separate
[Silver Coin Challenge](Silver_Coin_Challenge.md).

## Technical details
For ROM hackers and the curious:

- **Scenes** `0x29`-`0x3C` (`btc_*.lev`), class `BalloonChallengeScene` (ov00). Each scene definition is `0x20`
  bytes: `+0x10` placement list, `+0x18` bronze, `+0x1A` silver, `+0x1C` music words. Gold is all 50.
- **Objects:** each list has 50 `TouchBalloon` (`0x56`), one start gate (`0xCE`) and the `TouchBanana` coins
  (`0x58`), dragged into the `BananaSack` and added to progress coins. Taj's carpet is `0x104`. Intro text `0x110F`
  (progress flag `0x20000` once seen).
- **Results** (`BalloonChallengeScene_StateResults`): saved only in game modes 0 and 2. The first bronze sets progress
  `+0x0C` bit (track), calls `Progress_AddBalloon` and plays `0x92` (`LEVEL_BALLOON_WIN`). The best rank is kept per
  mode with `SetRankF4` (`+0xF4 + mode*0xC + level*4`, levels 0 bronze, 1 silver, 2 gold).
- **Door link:** the track table at `0x0209873C` (37 rows of `0x1C` bytes) gives each track's race, BTC, reverse BTC,
  coin challenge and Token Tussle scenes.

## Unused and cut content
**Reverse Balloon Touch Challenges.** Scenes `0x65`-`0x78` define a backwards version of all 20 challenges
(`reverse_btc_*.lev`), and the track table links every challenge to its reverse version. None of the level files
exist in the retail game. Looking closer at the 20 leftover definitions:

- Their placement lists (`0x1D5`, `0x22B`, `0x22E`, `0x231`, `0x233`, `0x237`, `0x23A`, `0x23D`, `0x240`, `0x243`,
  `0x246`, `0x249`, `0x25B`, `0x25C`, `0x258`, `0x261`, `0x252`, `0x24F`, `0x252`, `0x255`) are not in `assets.bin`
  either, so even the balloon layouts are gone.
- List `0x252` is named twice, for both reverse Spacedust Alley and reverse Spaceport Alpha.
- All their bronze and silver marks are 0.
- Some carry another track's music: reverse Snowball Valley uses Everfrost Peak's, reverse Pirate Lagoon and Treasure
  Caves use Crescent Island's, reverse Windmill Plains uses Greenwood Village's, and reverse Spacedust Alley and
  Spaceport Alpha have each other's.

See [Unused content](Unused_content.md) and [docs/unused.md](../docs/unused.md).

## See also
- [Golden Balloon](Golden_Balloon.md), [Rare Coin](Rare_Coin.md)
- [Silver Coin Challenge](Silver_Coin_Challenge.md), [Touch challenges](Touch_challenges.md)
- [Boss races](Boss_races.md) (the Boss Touch Challenges)
