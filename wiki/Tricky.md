# Tricky

Tricky is the young triceratops who guards [Dino Domain](Dino_Domain.md), the first world of
[Timber's Island](Timbers_Island.md). Wizpig has put him under a spell, and he is the first guardian you race in
[Adventure Mode](Adventure_Mode.md). He calls you "kid", goes easy on you the first time, and on DS he has a third,
touch-screen race in which he pays out 100 coins if you beat him. You race him in a [car](Car.md) over a single
one-way lap.

| | |
|---|---|
| Type | Character (boss) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Species | Triceratops |
| World | [Dino Domain](Dino_Domain.md) |
| Your vehicle | [Car](Car.md) |
| Laps | 1 |
| Races | first race, rematch, Boss Touch Challenge |
| Rewards | Dino Domain [Balloon Touch Challenges](Balloon_Touch_Challenge.md), a Wizpig [amulet](Amulets.md) piece, 100 coins |
| Music | boss race theme |
| Playable | no |
| Asset IDs | model `0x0335`, scene `0x84` (`boss_tricky.lev`), object `0x0E3` |

## In the game

Win all four Dino Domain races ([Ancient Lake](Ancient_Lake.md), [Fossil Canyon](Fossil_Canyon.md),
[Jungle Falls](Jungle_Falls.md) and [Hot Top Volcano](Hot_Top_Volcano.md)) and the boss door opens.

- **First race.** "Hey, Kid, you are doing really well. Now it's time to race me!" Tricky promises to go easy on you,
  and he does: he runs noticeably slower than in his later races. He does not give you a head start, though; he sets
  off with you at the countdown. Beat him and he sends you to collect the Dino Domain Golden Balloons in the new
  [Balloon Touch Challenges](Balloon_Touch_Challenge.md).
- **Rematch.** "FANTASTIC! If you can beat me AGAIN, I'll give you a SPECIAL PRIZE!" Tricky is faster, and 28 extra
  trees now stand on the course. Win to get Dino Domain's piece of Wizpig's amulet, then Tricky suggests the
  [trophy race](Trophy_Race.md) and invites you back for "a special touch challenge".
- **Boss Touch Challenge.** "Back again? If you beat me this time, I will give you 100 coins." You steer by drawing
  your racing line on the map with the stylus, and you drive by spinning the steering wheel with flicks of the stylus.
  Holding the stylus still on the wheel brakes. Tap weapon balloons to grab them, and double-tap your car or Tricky to
  fire. Tricky is at his slowest here, but the extra trees are back. The first win pays 100 coins; later wins pay 1.

If Tricky wins any race, he shrugs it off: "Ah, never mind, kid! You can come back whenever you're ready!"

### Tips

- The course has six red and six blue [weapon balloons](Weapon_balloons.md). A missile knocks Tricky off his feet
  for a moment: he skids, then gets back up.
- Do not bump into Tricky while he is running at full speed. He is a lot heavier than your car and you will be the
  one spinning out.
- It is a single lap, so a boost early on matters more than in a three-lap race.

### Trivia

- His footsteps have their own dinosaur stomp sound, and he has three "ouch" voice clips and an evil laugh for when
  he overtakes you.
- Tricky never says his own name. In fact his name appears nowhere in the game's text.

## Differences from the N64 version

- The Boss Touch Challenge and its 100-coin prize are new.
- His first win sends you to the Balloon Touch Challenges instead of the N64 silver coin challenges.
- On DS he does not wait for you at the start; his "go easy" first race is just slower.
- The rematch adds trees to the course; nothing in Tricky's code makes things fall or drop.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene** `0x84`, `boss_tricky.lev`, SceneDef `0x0208CFC0` (ARM9): world `0x051B`, placements `0x02DD`, `+0x10`
  `0x046E`, minimap parameter `0x42`. Reached from hub `0x79` (`Hub_GetBossScene`). See [docs/scenes.md](../docs/scenes.md).
- **Object** `0x0E3` TrickyBoss (ov03, `TrickyBoss_Init` `0x020E51AC`, `TrickyBoss_Update` `0x020E59C8`). Model
  `0x0335`. Animations: run `0x04B8`, idle `0x04B9`, hit `0x04B7`, skid `0x0F1F`, recover `0x04BA`. Minimap icon
  `0x0D22`, hurt icon `0x0D24`.
- **Speed.** `TrickyBoss_SetRaceMode` (`0x020E5374`): `0x252` / `0x266` / `0x214` for race 1 / race 2 / touch, times
  0.8 and the placement scale. Animation speed 0.8.
- **Collisions.** `TrickyBoss_OnCollide` (`0x020E579C`): a racer (type 7) touching him while his speed is above 9.0
  gets the spin bit (`+0x284 |= 0x40`); a missile (`0x15`) starts `TrickyBoss_StateHit` (`0x020E5C00`). His three
  colliders follow his feet (`TrickyBoss_SetColliderStarts`/`Ends`).
- **Placements** `0x02DD`: group 0 has 6 red (`0x93`) and 6 blue (`0x9A`) balloons; group 104 (race 2 and touch) adds
  28 ShakeTrees (type `0x8D`).
- **Touch challenge.** `0x152` TouchPathControl; scene `0x84` enables the wheel ("spin the wheel") button mode:
  flicks accelerate, holding still for over 20 frames brakes.
- **Sounds.** `SE_Tricky_Hit_01`-`03`, overtake laugh `SE_evil_laugh_01`, steps `SE_dino_step`.
- **Cutscenes.** Before race `0x9D` (shot `0x1041`), boss wins `0x9E`, boss loses `0x9F` (shots `0x1072`/`0x1073`).
  Text: race 1 `0x05AB`, `0x10A9`, `0x12D1`; race 2 `0x05AE`, `0x1428`; touch `0x14BC`, `0x14BD`, `0x1365`, `0x1187`,
  `0x12D1`; boss wins `0x05AF`; first win `0x05AC` + `0x10A2`; second win `0x05AD` + `0x14E7`; touch win `0x14BE`.
- **Flags.** Beaten flags `0x20` (first) / `0x40` (second, amulet piece); touch intro seen: Flags20 `0x400`.
  `CutTrickybossBeforerace_Run` also steps Flags20 through `0x1` and `0x10`.

## See also

- [Boss races](Boss_races.md), [Dino Domain](Dino_Domain.md), [Amulets](Amulets.md)
- [Bluey](Bluey.md), [Bubbler](Bubbler.md), [Smokey](Smokey.md), [Wizpig](Wizpig.md)
- [Story](Story.md)
