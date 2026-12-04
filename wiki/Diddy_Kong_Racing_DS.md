# Diddy Kong Racing DS

Diddy Kong Racing DS is a kart racing game for the Nintendo DS, developed by Rare and published by Nintendo in 2007.
It is a remake of Rare's 1997 Nintendo 64 hit *Diddy Kong Racing*: Diddy Kong and his friends race cars,
hovercraft and planes around Timber's Island to free it from the space pig Wizpig. The DS version keeps the original
adventure and its twenty tracks, swaps two racers for new Kongs, and builds a lot of new things around the touch
screen and the microphone: touch-screen challenges, a track you draw yourself, a coin shop run by Taj, four brand-new
tracks and online racing.

| | |
|---|---|
| Type | Game |
| First appearance | Remake of Diddy Kong Racing (N64, 1997) |
| Developer | Rare |
| Publisher | Nintendo |
| Platform | Nintendo DS |
| Release | USA 5 February 2007; Australia 19 April 2007; Europe 20 April 2007 |
| Product codes | NTR-AWDE-USA (North America), NTR-AWDP-EUR (Europe) |
| Languages | USA: English. Europe: English, French, German, Italian, Spanish |
| Players | 1; 2-8 locally (multi-card or [Download Play](Download_Play.md)); 2-6 online |
| Online | [Nintendo Wi-Fi Connection](Nintendo_Wi-Fi_Connection.md) (service ended 20 May 2014) |
| Racers | 12 (8 from the start, 4 secret) |
| Tracks | 24 race tracks and 4 battle arenas |
| Asset IDs | internal title `DKRACINGDS`, game codes `AWDE` / `AWDP` |

## In the game

### The story

Wizpig has taken over Timber's Island and hypnotised its four guardians. Timber the tiger sends Squawks with a letter
to Diddy Kong, who comes to help along with Tiny and Dixie. With the genie Taj on their side, the racers win back the
island one world at a time. See [Story](Story.md).

### The racers

Eight racers are there from the start: [Diddy Kong](Diddy_Kong.md), [Dixie Kong](Dixie_Kong.md),
[Tiny Kong](Tiny_Kong.md), [Timber](Timber.md), [Tiptup](Tiptup.md), [Pipsy](Pipsy.md), [Bumper](Bumper.md) and
[Krunch](Krunch.md). Four more can be unlocked: [Drumstick](Drumstick.md), [T.T.](TT.md), [Taj](Taj.md) and
[Wizpig](Wizpig.md). Each has their own weight, top speed, acceleration and handling. [Banjo and Conker](Banjo_and_Conker.md),
who raced in the N64 game, are not in the remake.

### Three vehicles

Every racer can drive a [Car](Car.md), skim over water and land in a [Hovercraft](Hovercraft.md), or fly a
[Plane](Plane.md). Many tracks allow more than one vehicle. Each vehicle has its own touch or microphone start boost:
rub the wheels in the car, blow into the microphone in the hovercraft, spin the propeller in the plane. Bodywork and
paint can be bought from Taj ([Vehicle upgrades](Vehicle_upgrades.md)).

### Racing

Coloured [weapon balloons](Weapon_balloons.md) give missiles, boosts, shields, oil slicks and other items. Pick up
the same colour again to power the item up, or grab a [Power-Up Token](Power-Up_Token.md) to jump straight to the new
level-4 version. [Zippers](Zipper.md) on the track give a burst of speed. Gold [Rare Coins](Rare_Coin.md) float
along the courses; they replaced the N64 bananas and are spent in Taj's shop instead of making you faster.

### Adventure

[Adventure Mode](Adventure_Mode.md) is the heart of the game. You drive around the hub island,
[Timber's Island](Timbers_Island.md), winning [Golden Balloons](Golden_Balloon.md) to open the doors of five worlds:
[Dino Domain](Dino_Domain.md), [Snowflake Mountain](Snowflake_Mountain.md), [Sherbet Island](Sherbet_Island.md),
[Dragon Forest](Dragon_Forest.md) and [Future Fun Land](Future_Fun_Land.md). Each world has four tracks, a
[Balloon Touch Challenge](Balloon_Touch_Challenge.md) on each of them, a guardian to beat in the
[boss races](Boss_races.md), a [Trophy Race](Trophy_Race.md) and a hidden [Wish Key](Wish_Key.md) that leads to a
[Wish Race](Wish_Race.md) against T.T. on a track you draw with the [Track Editor](Track_Editor.md). Collect both
[amulets](Amulets.md) and beat Wizpig twice to finish. Then a mirrored [Adventure 2](Adventure_2.md) opens.

On the island, [Taj](Taj.md) sets his own [challenges](Taj_Challenges.md), and stylus and microphone puzzles hide more
prizes ([Touch challenges](Touch_challenges.md)).

### Other modes

- [Trophy Race](Trophy_Race.md), [Time Trial](Time_Trial.md) against T.T.'s ghosts, and the
  [Silver Coin Challenge](Silver_Coin_Challenge.md).
- [DK Island](DK_Island.md): four new tracks bought from Taj.
- [Multiplayer](Multiplayer.md) races, [Battle Mode](Battle_Mode.md) in four arenas, Token Tussle (collect
  [Taj Tokens](Taj_Token.md)), and multiplayer Wish Races. Friends can join with their own cards, with
  [Download Play](Download_Play.md) from a single card, or online.
- [Taj's Wishes Menu](Taj_Wishes_Menu.md), the coin shop: upgrades, paint, tracks, modes, and creative tools such as
  the [Billboard Editor](Billboard_Editor.md) and the [Sound Recorder](Sound_Recorder.md). See also
  [Options and saving](Options_and_saving.md).

### Trivia

- It was Rare's first DS game.
- The European cartridge still contains a placeholder Japanese text table, though the game never came out in Japan
  (see [Unused content](Unused_content.md)).
- An early "TEST CAR" build from May 2004 survives, almost three years before release (see
  [Prerelease](Prerelease.md)).

## Differences from the N64 version

Too many to list here; see [Differences from the N64 version](Differences_from_N64.md).

## Technical details

For ROM hackers and the curious:

- **ROM header:** title `DKRACINGDS`, game code `AWDE` (USA) and `AWDP` (Europe). The banner title in every language
  is "DIDDY KONG RACING(TM) / NINTENDO/RARE".
- **Code:** an ARM9 program with eight overlays (0 races, 1 hubs, 2 front end, 3 bosses, 4 cutscenes, 5 Wi-Fi,
  6 an empty memory pool, 7 character select and wishes) and an ARM7 program, built with NitroSDK 3.2. See
  [Engine](Engine.md).
- **Data:** 151 files: the asset archive `game/assets.bin`, 146 level manifests (`game/*.lev`), the sound archive
  `game/sound_data.sdat`, a Download Play icon (`game/2264.bin` / `2265.bin`) and the Wi-Fi setup utility
  `dwc/utility.bin`. See [File formats](File_formats.md).
- **Online:** matchmaking filter `game_mtype = 'DKR'`; middleware `DWC 1.2.30006` and GameSpy.
- The version differences are in [Versions](Versions.md) and [`versions.md`](../docs/versions.md).

## See also

- [Story](Story.md), [Music](Music.md), [Versions](Versions.md)
- [Differences from the N64 version](Differences_from_N64.md)
- [Unused content](Unused_content.md), [Prerelease](Prerelease.md)
