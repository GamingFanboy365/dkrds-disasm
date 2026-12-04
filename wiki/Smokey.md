# Smokey

Smokey is the dragon who guards [Dragon Forest](Dragon_Forest.md), the last of the four worlds on
[Timber's Island](Timbers_Island.md). Wizpig has him hypnotised too. You race him through the skies in a
[plane](Plane.md) over three laps. He begins each race running along the ground before he takes off, and from the
rematch on he spits fireballs at you. The battle arena [Smokey Castle](Smokey_Castle.md) is named after him.

| | |
|---|---|
| Type | Character (boss) |
| First appearance | Diddy Kong Racing (N64, 1997) |
| Species | Dragon |
| World | [Dragon Forest](Dragon_Forest.md) |
| Your vehicle | [Plane](Plane.md) |
| Laps | 3 |
| Races | first race, rematch, Boss Touch Challenge |
| Rewards | Dragon Forest [Balloon Touch Challenges](Balloon_Touch_Challenge.md), a Wizpig [amulet](Amulets.md) piece, 100 coins |
| Music | boss race theme |
| Playable | no |
| Asset IDs | model `0x0336`, scene `0x87` (`boss_Smokey.lev`), object `0x0E5` |

## In the game

Win the four Dragon Forest races ([Windmill Plains](Windmill_Plains.md), [Greenwood Village](Greenwood_Village.md),
[Boulder Canyon](Boulder_Canyon.md) and [Haunted Woods](Haunted_Woods.md)) to open his door.

- **First race.** "Hello there, Are you ready to race me? Let's do it!" Smokey runs along the ground, gets ready and
  launches into the air, then simply races you. No fireballs this time. The course has five red and three blue
  [weapon balloons](Weapon_balloons.md).
- **Rematch.** "Back so soon? This time I will beat you for sure!" He flies faster and every couple of seconds spits
  a fireball aimed straight at you. A hit sends your plane into a spin (and rumbles the DS if you have a Rumble
  Pak). Fireballs that miss stay burning on the ground for a while before they fizzle out. Win for Dragon Forest's
  piece of Wizpig's amulet.
- **Boss Touch Challenge.** "Try and beat me again! If you win, I will give you 100 gold pieces." You fly with the
  stylus as if it were the plane's control yoke ("Use your stylus to fly that plane of yours."), push up and down on
  the +Control Pad to speed up or slow down, and touch the centre of the yoke to fire a weapon. Smokey still throws
  fireballs, but he flies a bit slower than in the rematch. The first win pays 100 coins.

When he wins, Smokey tells you to come back whenever you are ready. When he loses the first time he can hardly
believe it: "No, No, No! I can't believe you beat me!"

### Tips

- His take-off run gives you a few seconds' lead at the start. Use them to grab the first balloons.
- Only missiles hurt him. When one hits, he slows down for a moment.
- Fireballs fly where you are, not where you will be: keep turning and they will miss.

### Trivia

- The only guardian name that shows up anywhere in the game's text is "SMOKEY", and only as part of the
  Smokey Castle arena name.
- The music in his two end cutscenes is swapped compared with the other three guardians: his "you won" scene plays
  the pre-race boss theme and his "you lost" scene plays the tune the others use when you win.

## Differences from the N64 version

- The touch challenge, with yoke-style stylus flying, is new.
- His first win sends you to the Balloon Touch Challenges instead of the N64 silver coin challenges.
- No fireballs in the first race; they start in the rematch.

## Technical details

For ROM hackers and the curious (USA addresses):

- **Scene** `0x87`, `boss_Smokey.lev`, SceneDef `0x0208CFE4` (ARM9): world `0x0354`, placements `0x02E6`, `+0x10`
  `0x0470`, minimap parameter `0x45`. Reached from hub `0x7C` (`Hub_GetBossScene`). See [`../scenes.md`](../docs/scenes.md).
- **Object** `0x0E5` SmokeyBoss (ov03, `SmokeyBoss_Init` `0x020E7100`, `SmokeyBoss_Update` `0x020E75FC`). Model
  `0x0336`. Start sequence: `SmokeyBoss_StateRaceStart` (`0x020E788C`, anim `0x0F66`) -> `StatePreTakeOff` (`0x0FA5`)
  -> `StateTakeOff` (`0x0FA3`) -> `StateRun` (`0x0FA2`). Idle `0x0FA4`, descend `0x0F64`, hit `0x0F65`. Minimap icons
  `0x0F18`/`0x0F1A`.
- **Speed.** `SmokeyBoss_SetRaceMode` (`0x020E7280`): `0x5C3` / `0x63D` / `0x571` (race 1 / race 2 / touch).
  Animation speed 0.7 (`SmokeyBoss_GetAnimSpeed`).
- **Fireballs.** In `SmokeyBoss_StateRun` (`0x020E7A20`), when the race mode is not 0 a counter at `+0x2A8` runs to 65
  frames and sets `+0x2AC`; `SmokeyBoss_SpawnObj158` (`0x020E7448`) then spawns `0x158` SmokeyFireball aimed at the
  player, speed 16.0 (12.0 on path node `0xBE` of kind 1, `SmokeyBoss_GetProjectileSpeed`). A hit spins the racer and
  rumbles; a grounded fireball lasts 500 frames and then shrinks away.
- **Hits.** `SmokeyBoss_OnCollide` (`0x020E73C4`): only collider group `0x15` (missiles) -> `StateHit`.
- **Touch challenge.** `0x155` TouchSteerControl: stylus steering pad, fire by tapping the yoke centre (around
  `0x80`, `0xB0`), D-pad up/down for throttle.
- **Placements** `0x02E6`: 5 red (`0x93`) and 3 blue (`0x9A`) balloons in group 0.
- **Sounds.** `SE_Smokey_Hit_01`-`03`, overtake laugh `SE_evil_laugh_04` (`SmokeyBoss_PlayOvertakeVoice`).
- **Cutscenes.** Before race `0xA6` (shot `0x105F`), boss wins `0xA7`, boss loses `0xA8` (shots `0x1078`/`0x1079`).
  Text: race 1 `0x05B5`; race 2 `0x1190`; touch `0x14C4`, `0x118E`, `0x118F`, `0x12D2`; boss wins `0x05AF`; first win
  `0x05B6` + `0x1294`; second win `0x05B7` + `0x14E7`; touch win `0x14C5`.
- **Tunes.** `0xA8` (player wins) uses `TUNE_BOSS_RHM` (84) and `0xA7` (player loses) `TUNE_BOSS_INFO` (12); the other
  guardians use 12 and `TUNE_BOSS_LOSE` (13) for the same two scenes. See [`../sound.md`](../docs/sound.md).
- **Flags.** Beaten `0x800` / `0x1000` (`BossScene_GetBeatenFlags`); touch intro seen: Flags20 `0x2000`.
- **Text.** The only "SMOKEY" string is `0x0CF0`, the short battle-arena label.

## See also

- [Boss races](Boss_races.md), [Dragon Forest](Dragon_Forest.md), [Plane](Plane.md), [Smokey Castle](Smokey_Castle.md)
- [Tricky](Tricky.md), [Bluey](Bluey.md), [Bubbler](Bubbler.md), [Wizpig](Wizpig.md)
