# Taj Token

Taj tokens are red and gold medallions with [Taj](Taj.md)'s face on them. You meet them in Taj's last hub challenge on
[Timber's Island](Timbers_Island.md), where you and Taj race to grab them one at a time, and again in multiplayer,
where the same medallions are the prize in Token Tussle and in the [Smokey Castle](Smokey_Castle.md) battle.

| | |
|---|---|
| Type | Collectible (challenge item) |
| First appearance | Diddy Kong Racing (N64, 1997), in the Smokey Castle battle |
| Used in | Taj's token challenge, Token Tussle, Smokey Castle |
| Goal | first to 10 (Taj); 5 tokens (Token Tussle) |
| Asset IDs | model `0xE2F`; objects `0xA5` (hub), `0x75` (multiplayer) |

## In the game

### Taj's token challenge
- Taj offers it once you have 28 [Golden Balloons](Golden_Balloon.md). It is the last of his
  [challenges](Taj_Challenges.md).
- One token at a time appears somewhere on the island, at one of 15 spots, never twice in a row at the same spot.
  Taj flies straight for it on his carpet; you have to get there first.
- The first to collect **10** tokens wins. Beat Taj for a [Golden Balloon](Golden_Balloon.md).
- Tip: the next token appears as soon as one is taken, so turn towards it right away rather than finishing your line.

### Multiplayer
- **Token Tussle** (bought from Taj for 50 coins): collect 5 tokens to win.
- **[Smokey Castle](Smokey_Castle.md):** a [Battle Mode](Battle_Mode.md) arena where you carry tokens back to your
  own base.

## Differences from the N64 version
- On N64, Taj's tokens were only seen in the Smokey Castle battle. The token race against Taj in the hub and Token
  Tussle are new on DS.

## Technical details
For ROM hackers and the curious:

- **Hub:** `TajToken` (`0xA5`), model `0xE2F`, 15 placements in `central_hub`. `TajPickupChallenge` (`0x110`) spawns
  them one by one with `TajPickupChallenge_SpawnNextItem`, which avoids the last spot. First to 10 wins; the win sets
  Progress `+0x04` flag `0x2`. Texts `0x0595`, `0x0596`, `0x0BB1`.
- **Multiplayer:** `TussleToken` (`0x75`) uses the same model. `TokenTussleScene_SpawnNextToken` spawns at most 40.
  Token Tussle goal text `0x1272` / `0x0E16`; Smokey Castle texts `0x1276` / `0x0D06`.

## See also
- [Taj's challenges](Taj_Challenges.md), [Taj](Taj.md)
- [Battle Mode](Battle_Mode.md), [Smokey Castle](Smokey_Castle.md), [Multiplayer](Multiplayer.md)
