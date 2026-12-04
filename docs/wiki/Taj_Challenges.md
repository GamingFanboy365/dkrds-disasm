# Taj's Challenges

[Taj](Taj.md), the genie elephant, sets five challenges on the central island of [Timber's Island](Timbers_Island.md)
during [Adventure Mode](Adventure_Mode.md). Three are races against Taj on his magic carpet, one per vehicle; one has
you blowing out torches with the DS microphone; and the last is a token-collecting race. Each one is worth a
[Golden Balloon](Golden_Balloon.md), and the first is the race that starts your adventure.

| | |
|---|---|
| Type | Hub challenges (Adventure) |
| First appearance | Diddy Kong Racing (N64, 1997); torch and token challenges new in DS |
| Players | 1 |
| Challenges | car race, plane race, hovercraft race, torch challenge, token challenge |
| Reward | 1 [Golden Balloon](Golden_Balloon.md) each (5 in total) |
| Asset IDs | challenge objects `0x10E`/`0x10F`/`0x110`; texts `0x0588`-`0x0597`, `0x0BAC`-`0x0BB2` |

## In the game
Talk to Taj on the island (walk into him or tap him). When a new challenge is ready, he offers it; if you have already
done everything available, he opens his menu instead.

| Challenge | Offered when | What you do |
|---|---|---|
| **Car race** | right at the start | "Before I let you go exploring on your own, I think you need to prove your driving skills to me." Follow his trail of tokens around the island and beat him. Winning gives your first balloon, enough to open the door to [Dino Domain](Dino_Domain.md) and [Ancient Lake](Ancient_Lake.md). |
| **Plane race** | 4 balloons | "You must fly that plane of yours around the island." Same idea, in the air. |
| **Hovercraft race** | 6 balloons | A race around the island in the [Hovercraft](Hovercraft.md). |
| **Torch challenge** | 24 balloons | Eight torches, marked on your map, have to be blown out by blowing into the microphone, within 60 seconds. An arrow points to the nearest lit torch. |
| **Token challenge** | 28 balloons | Taj scatters his special tokens over the island one at a time; you and Taj race to each one. The first to 10 wins. |

If you lose, Taj sends you back to try again whenever you like. If both the plane and hovercraft races are ready at
once, Taj offers the plane race first.

### Tips
- Taj is chatty during the torch challenge, and the clock keeps running. He even teases you if time runs out: "If you
  had spent more time blowing out torches and less time talking to me, you might've won!"
- In the token challenge only one token is out at a time; Taj heads straight for it too, so take the shortest line.

## Differences from the N64 version
- On N64, Taj gave you vehicle races around the island (car, hovercraft and plane). The DS game keeps the three races
  and adds the microphone **torch challenge** and the **token challenge**.
- The torch challenge uses **eight** torches and a one-minute limit.

## Technical details
For ROM hackers and the curious:

- **Objects** (ov01): `TajRaceChallenge` `0x10E`, `TajTargetChallenge` `0x10F` (torches), `TajPickupChallenge` `0x110`
  (tokens), spawned by `Taj_StateFadeToChallenge`. The rival is `TajRival` (`0x5E`) on his carpet.
- **Offer order** (`Taj_StateTalk`, `Taj_HasNewOffer` ov01 `0x020F1F5C`): car race (flag `0x4`) first; then plane
  (course 2, flag `0x10`) at 4 balloons; hovercraft (course 1, flag `0x8`) at 6; torches (flag `0x1`) at 24; tokens
  (flag `0x2`) at 28. Flags are in progress `+0x04`.
- **Races:** 100 `TajRaceCheckpoint` gates (`0xC3`) are placed in `central_hub`; the courses use path IDs 50-52.
  `TajRaceChallenge_OnWin` sets flags `4`/`8`/`0x10`.
- **Torches:** 8 `BlowOutTorch` (`0x5B`) in `central_hub`. `TajTargetChallenge_UpdateChallenge` runs an 1,800-frame
  timer (60 s at the game's 30 updates per second). `BlowOutTorch_StateListenForBlow` needs 6 or more loud microphone
  frames (`Mic_GetLoudBinPeak`). Texts `0x0BAF`, `0x0C26`, `0x14D8`, `0x058D`.
- **Tokens:** `TajToken` (`0xA5`), 15 placements; `TajPickupChallenge_SpawnNextItem` picks a random spot other than
  the last one; first to 10 (text `0x0BB1`).
- **Balloon:** `Taj_StateTalk` spawns a `GoldenBalloon` (`0x60`) after a win.

## See also
- [Taj](Taj.md), [Taj Token](Taj_Token.md)
- [Touch challenges](Touch_challenges.md)
- [Adventure Mode](Adventure_Mode.md), [Golden Balloon](Golden_Balloon.md)
