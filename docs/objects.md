# Game objects

Objects (karts, items, scenery, effects ...) share a base layout:
position at `+0x20` (`Object_SetPosition`), scale at `+0x2C`
(`Object_SetScale`), rotation at `+0x38` (`Object_SetRotation`), flags at
`+0x44`.

- `Object_CreateByType` (`0x0205A5E0` USA) is the factory: a switch over
  351 object types (0-`0x15E`). 208 types construct a class directly --
  `operator_new(size)` then the constructor -- with 157 distinct
  constructors (some in overlays); a few more go through shared helper
  functions, and the rest fall through to the default handler. USA and EUR
  have the same table shape; 53 types are spawned by a constant somewhere
  in the code.
- `Object_Spawn(manager, type, ...)` (`0x0200EEEC`) creates an object
  through the factory, sets position, scale 1.0 and rotation 0, calls its
  first virtual method and adds it to the manager
  (`ObjectManager_Add`). Handles come from `Object_NewHandle` (a running
  counter with a kind in the top 4 bits).

`tools/objects.py <ver>` writes the table (type, size, constructor, and
whether code spawns that type by a constant) to
`config/<ver>/objects.txt`.

The second list in each `.lev` manifest is **not** this type space: it
holds sound-effect IDs (see [`formats.md`](formats.md)), so it cannot be
used to declare object classes unused.

## Base object layout (partial)

From `Object_Ctor` (`0x0200E6BC` USA), `Object_Dtor` (`0x0200E770`) and their helpers:

| offset | meaning |
|---|---|
| `+0x00` | primary vtable |
| `+0x0C` | factory type (`ObjectManager_FindByType` compares it) |
| `+0x10` | handle (`Object_NewHandle`: counter \| (kind + 1) << 28); handles 0-7 are the racers, which the manager also keeps in direct slots (`ObjectManager_FindByHandle`) |
| `+0x18` | current state: an 8-byte C++ member-function pointer (function, adjustment) |
| `+0x20` / `+0x2C` / `+0x38` | position / scale / rotation (read by `Object_GetMatrix`) |
| `+0x44` | flags: bit 0 = deletion requested (`Object_Destroy`), bit 1 = state just changed |
| `+0x46` | update priority: `ObjectManager_Add` keeps the list sorted by it |
| `+0x48` | secondary base: bounding box (vtable, then min corner at `+0x54` and size at `+0x60`), registered with the world |

Objects are state machines. `Object_SetState(obj, &Class::State)` stores
the handler and sets bit 1; each handler starts with
`Object_StateJustEntered(obj)`, which tests and clears that bit, so the
handler can run its one-time setup on the first frame.

## Class names

Every object class has a descriptive name (`Zipper`, `CarRacer`,
`TajRival`, ...; table below). Earlier revisions named unidentified
classes `ObjNNN` after their factory type; those names are gone. A class
is named after the object the player sees; helper classes owned by an
object take its name plus a role (`ShakeTreeListener`,
`ActivationZoneCollider`, `MagnaMissileEffect`).

Base vtable (`0x02093878` USA): slot 1 `Object_Update` (per-frame
update, empty in the base class, called by `ObjectManager_Update`), slot
2 `Object_VDtor`, slot 3 `Object_DeletingDtor` (called by
`ObjectManager_DeleteAll`); the remaining slots are hooks plus a bounds
query. `<Class>_Ctor` is the constructor `Object_CreateByType` calls;
`_Init`, `_Update`, `_Dtor`, `_DeletingDtor` are vtable slots 0-3.

## Identified classes

Every class the factory constructs now has a descriptive name (the placeholder `ObjNNN` names are gone). The module is where the class's methods live (its constructor may be in ARM9); "probably" marks an inference, and **unused** marks a class that is neither placed in any level nor spawned by code.

| type | module | class | role |
|---|---|---|---|
| `0x002`+`0x054` | ARM9 | `Haystack` | 0x054: haystack with eyes (model `0x3C8`, `SE_straw_hit`; Windmill Plains, 21 placed); 0x002: two crossed blue rings spinning, no collision (Star City BTC, DL minigames) |
| `0x00B` | ov02 | `FrontEndBackdrop` | title-screen sky panel and landscape (model `0x5FA`, `Front_end_car`); scrolls the clouds |
| `0x029`+`0x062`+`0x063`+`0x0AE`+`0x0CF`-`0x0D4`+`0x0D6`+`0x0D7` | ov01 | `HubDoor` | hub rock door; opens with all of a world's balloons (text `0x5A4`), shows the required count |
| `0x02B` | ARM9 | `WindmillSails` | four red windmill sails spinning on their hub, solid (Windmill Plains) |
| `0x02F`-`0x032`+`0x053`+`0x08E` | ARM9 | `BillboardProp` | camera-facing decoration sprites: flower clumps (0x02F-0x032), volcano steam plume with `SE_lava_flare` (0x053, Hot Top Volcano), palm bush (0x08E); also the base of `BlowOutTorch`, `FloatingSmileyBall`, `JumpingFish` |
| `0x036` | ov01 | `CarveRockStand` | probably the stand around the carving rock (static model `0x8A4`, placed exactly on `CarveRock`) |
| `0x038` | ARM9 | `SparkleBurst` | burst of yellow sparkle stars (model `0x8D5`), e.g. when a key is taken or a trophy entrance appears |
| `0x03A` | ov00 | `WaterFountain` | water fountain: cyan droplets shot up in a loop (Star City, Haunted Woods) |
| `0x03B` / `0x03C` / `0x03E` | ARM9 | `FallingLeaves` / `FallingSnow` / `FallingCoconuts` | what falls from a tree shaken with the stylus (`ShakeProp_SpawnShakeEffect`): green leaves / snow clumps / bouncing nuts (coconuts, probably) |
| `0x03D` | ARM9 | `UnusedShakeDebris` | **unused** stub `ShakeDebris` variant: empty Init and particle update |
| `0x03F`+`0x086`+`0x087`+`0x08C`+`0x08D`+`0x08F`-`0x091`+`0x0A8`-`0x0AC`+`0x0B0`+`0x0B1`+`0x0B5` | ov00 | `ShakeTree` | tree/bush by the track you rub with the stylus: `SE_wood_wobble`, `SE_creak`, leaves/snow/nuts fall, 10 rubs give a coin (`HubCoin`, `SE_success`); 16 types by theme (palms, snowy pines ...), some probably non-fruit props |
| `0x041` | ARM9 | `SnowBurst` | burst of snow when a rolling snowball breaks |
| `0x042` | ov01 | `LampCloud` | cloud particles sent toward the camera by the magic lamp |
| `0x044` | ARM9 | `LaserBolt` | laser shot (model `0x991` + glow); explodes on a wall with `SE_wall_debris` |
| `0x045` | ARM9 | `LaserEmitter` | invisible laser turret on Spaceport Alpha: when its `ActivationZone` fires, shoots `LaserBolt`s for 300 frames (`SE_laser_shot_02`) |
| `0x047` | ARM9 | `ActivationZone` | invisible cylinder trigger that activates linked placements (laser turrets, the Star City monorail ...); network-synced |
| `0x048`-`0x04A` | ov01 | `HubCrackedWall` | probably cracked hub walls: break once on contact (`SE_wall_debris`, dust, 2-4 coins) and stay broken (progress flags 1/2/4) |
| `0x04B`-`0x04D` | ov01 | `Cushion` | **unused** blue/purple/red cushions pushed by racers (`SE_pillow_hit`); probably cut from Taj's tent |
| `0x04E`-`0x050` | ov01 | `TentVase` | vases in Taj's tent that wobble when hit (`SE_vase_smash`) |
| `0x051` | ov00 | `Monorail` | Star City two-car monorail train; started by an `ActivationZone`, Doppler-panned loop sound |
| `0x052`+`0x055` | ov00 | `HangingBell` | hanging bell / chain that swings when hit (`SE_bell` / `SE_chain_hit`; Haunted Woods, Boulder Canyon); the Boulder Canyon bell raises the `Drawbridge` |
| `0x056` | ov00 | `TouchBalloon` | Balloon Touch Challenge balloon (50, popped by touch) |
| `0x057` | ARM9 | `LaserSpaceship` | spaceship flying a path and firing `LaserBolt`s (`SE_laser_shot_02`; Space Dust Alley, Wizpig 2) |
| `0x058` / `0x105` | ov00 | `TouchBanana` / `BananaSack` | Balloon Touch Challenge banana dragged with the stylus (`SE_banana`) / its golden-sack drop target |
| `0x059` | ARM9 | `AmbientSoundEmitter` | invisible: plays a placed sound effect at random intervals, attenuated by distance |
| `0x05A` | ov01 | `TorchSmoke` | smoke rising from a flame that was blown out |
| `0x05B` | ov01 | `BlowOutTorch` | Taj target-challenge flame that you blow out with the microphone (`SE_flame_out`); the factory builds it only in hubs (`Scene_IsHub`), so the torches placed in Fossil Canyon, Treasure Caves and Strangled Shrine become plain `BillboardProp`s |
| `0x05C` | ARM9 | `EliminationFlare` | flash (`SE_lava_flare`) where a battle racer with no lives left disappears |
| `0x05D` | ov01 | `TajFinishLine` | finish-line plane of a Taj challenge race |
| `0x05E` | ov01 | `TajRival` | Taj on his flying carpet, the rival in his race and pickup challenges (follows paths 0x32-0x34) |
| `0x05F` / `0x108` | ov01 | `ShapePuzzle` / `ShapePuzzleCanvas` | draw-a-shape puzzle (64-cell touch mask, 3 shapes; rewards include a golden balloon) / its paint canvas |
| `0x060` | ARM9 | `GoldenBalloon` | golden balloon pickup (`SE_key_01`, `Progress_AddBalloon`), given by Taj, the hub games and `GoldenBalloonReveal` |
| `0x061` | ov01 | `ScratchCardGame` | probably scratch cards: three paint canvases scratched with the stylus, dust blown away with the microphone, winnings fly to the coin counter (`SE_cash_register`) |
| `0x068`+`0x092` | ARM9 | `Banana` | banana on race tracks (0x092, 357 placed); 0x068 (8 per track, local player only, counted by the coin HUD) probably the silver coin |
| `0x073` | ov01 | `Taj` | Taj (vehicle and challenge menus) |
| `0x074` | ov00 | `BattleEgg` | battle-mode egg (`SE_egg_fall`, hatches after 900 frames in a nest) |
| `0x075` | ov00 | `TussleToken` | Token Tussle token (10 to win) |
| `0x084` | ov01 | `LighthouseLaunch` | top of the hub lighthouse, model by four progress flags; with all four, reaching it plays scene `0x9C` LEVEL_LIGHTHOUSE_LAUNCH (then `FutureFunLandWarp` takes its place) |
| `0x085` | ov01 | `Lighthouse` | the hub lighthouse body (solid static model `0x6AA`) |
| `0x088`-`0x08A` | ARM9 | `Zipper` | boost pad: ground arrow / water arch / air ring (models `0x41B` / `0x3FD` / `0x375`) |
| `0x08B` | ov00 | `FloatingSmileyBall` | orange smiling ball bobbing on the water (probably a buoy or beach ball; water tracks) |
| `0x093`+`0x09A`-`0x09C`+`0x0B6` | ARM9 | `WeaponBalloon` | weapon balloon, one type per colour (`Racer_CollectBalloon`) |
| `0x094`-`0x099` | ARM9 | `TrackItem` | base of everything lying on the track (balloons, bananas, traps); its own types, one of each per track, are a blue badge with an up arrow (`Racer_SetUpgradeToken`, `SE_key_01`): probably weapon-upgrade tokens |
| `0x09D` | ov00 | `Brontosaurus` | walking brontosaurus (`SE_dino_step`, colliding feet and neck) |
| `0x09E` | ov00 | `Pterodactyl` | pterodactyl flying a path, with a collider |
| `0x09F` | ov00 | `SwimmingWhale` | background whale swimming a path (Whale Bay) |
| `0x0A0` | ov00 | `SurfacingWhale` | whale that surfaces under a racer, stays up 180 frames and sinks (Whale Bay) |
| `0x0A1`-`0x0A4` | ARM9 | `BattleKey` | golden key on the four key tracks (sets a progress bit, `SE_key_01`); base of `AutopilotPickup` |
| `0x0A5` | ov01 | `TajToken` | Taj medallion collected in the pickup challenge (15 spots in the hub) |
| `0x0A6` | ARM9 | `RollingAsteroid` | tumbling asteroid on a path (hazard; Space Dust Alley, Wizpig 2) |
| `0x0A7` | ARM9 | `RollingSnowball` | growing snowball with a face rolling down a path (`SE_aval_01`; Snowball Valley) |
| `0x0AD` / `0x107` | ov01 | `PalmCatapult` / `Coconut` | bent palm tree pulled back with the stylus (`SE_creak`, `SE_boing`) / the coconut it shoots (`SE_nut_hit`) |
| `0x0AF` | ov01 | `CarveRock` | rock you carve a shape into on an 8x8 touch grid |
| `0x0B2` | ov03 | `BlueySnowball` | growing snowball on a path in Bluey's boss level (`SE_aval_01`), smashed by two taps |
| `0x0B3` | ov01 | `GrassPatch` | **unused** patch of swaying grass blades (its texture asset `0x10CC` is missing) |
| `0x0B4` | ov01 | `MagicLamp` | Taj's magic lamp (rub it six times; text `0x586`) |
| `0x0B8` / `0x0BA` | ARM9 | `FishSchool` / `JumpingFish` | invisible spawner of a school of fish on water tracks / one fish sprite that leaps out (`SE_splash`) |
| `0x0BB` | ov00 | `WizpigGhostHead` | translucent Wizpig head floating along a path (Haunted Woods) |
| `0x0BC` | ov01 | `HubFrog` | hub frog: hops (`SE_croak`), flicked by touch, squashed by racers; one turns into Drumstick (red crest) and exits to scene `0x7E`, probably his unlock |
| `0x0BF` | ov01 | `SlidingIceBlock` | ice block flicked by touch into a goal (`SE_carve_01`, `SE_success`), releasing a golden balloon |
| `0x0C0` | ov02 | `FrontEndKart` | Diddy Kong in his kart on the title screen (intro animation) |
| `0x0C2` | ov03 | `IceBlock` | ice block (`SE_ice_smash`; Bluey's boss level) |
| `0x0C3` | ov01 | `TajRaceCheckpoint` | red checkered ring of Taj's race challenge (`SE_ding_01`; 100 in the hub) |
| `0x0D5` | ov01 | `WizpigHeadStatue` | hub Wizpig head that gains colour with each completed world |
| `0x0D8` | ARM9 | `FloatingLog` | floating log that spins when driven on (water tracks) |
| `0x0D9` | ov00 | `PlayerPortraitBoard` | framed portrait of each player's character marking their base (battle arenas) |
| `0x0DA` | ov00 | `Drawbridge` | Boulder Canyon drawbridge (`SE_db_wind_up`), raised by the bell: the model lies flat at rest, `Drawbridge_Activate` turns it up, and 60 frames after it is fully up `Drawbridge_Deactivate` lets it back down |
| `0x0DB` | ov03 | `ElectricZone` | invisible electric shock zone (`SE_elec_arc`; Wizpig 2) |
| `0x0DE` | ov03 | `WizpigBoss` | Wizpig (on foot) |
| `0x0DF` / `0x15B` | ov03 | `WizpigRocketBoss` / `RocketExhaust` | Wizpig's rocket race / its exhaust jet |
| `0x0E0` | ov01 | `TT` | T.T. (ghost times; text `0xBDA`) |
| `0x0E1` | ov03 | `BreakableWall` | breakable wall (`SE_wall_debris`; Bluey's boss level) |
| `0x0E2` | ov03 | `BlueyBoss` | Bluey (`boss_wally`, `SE_Wally_Hit`) |
| `0x0E3` | ov03 | `TrickyBoss` | Tricky (`SE_Tricky_Hit`) |
| `0x0E4` / `0x156`+`0x157` / `0x15A` | ov03 | `BubblerBoss` / `BubblerMine` / `BubblerBubbleTrap` | Bubbler (`SE_Blubber_Hit`) / its mines (0x157: a kind the player taps to set off) / trap bubble |
| `0x0E5` / `0x158` | ov03 | `SmokeyBoss` / `SmokeyFireball` | Smokey (`SE_Smokey_Hit`) / its fireball |
| `0x0E6` | ARM9 | `ElectricHazard` | electric hazard (`SE_elec_arc`; Space Dust Alley, Wizpig 2) |
| `0x0E7` / `0x10B` | ov01 | `TrophyRaceEntrance` / `TrophyDisplay` | trophy-race entrance (YES/NO, text `0xE8F`) / the trophy model |
| `0x0EC` | ARM9 | `PauseMenu` | pause menu |
| `0x0ED` | ARM9 | `NameEntry` | name-entry keyboard (10 characters) |
| `0x0EE` | ARM9 | `MessageBox` | typewriter message box |
| `0x0EF` | ARM9 | `ExitButton` | corner button that slides in, waits for a touch and slides out |
| `0x0F0` | ARM9 | `StylusCanvas` | touch-screen layer that traces the stylus (used by `CarveRock`) |
| `0x0F1` | ARM9 | `MicPrompt` | "blow into the microphone" hint icon |
| `0x0F2` | ARM9 | `IconEditor` | icon/billboard paint editor |
| `0x0F3` | ARM9 | `SoundRecorder` | microphone sound recorder with a waveform display |
| `0x0F4` | ARM9 | `WishShop` | Wishes shop list (buy with coins) |
| `0x0F5`+`0x0F6` | ARM9 | `ScrollSlider` | spring-loaded scroll knob (track picker / wish shop list) |
| `0x0F7` / `0x0F8` / `0x0F9` | ARM9 | `CarRacer` / `HovercraftRacer` / `PlaneRacer` | racer: car / hovercraft / plane (`Racer_GetObjectType`) |
| `0x0FA` / `0x0FB` / `0x0FC` | ov00 | `RemoteCar` / `RemoteHovercraft` / `RemotePlane` | another player's car / hovercraft / plane in network races (`Racer_GetObjectType`) |
| `0x0FD` / `0x0FE` / `0x0FF` | ov03 | `BossRaceCar` / `BossRaceHovercraft` / `BossRacePlane` | the player's car / hovercraft / plane in boss races |
| `0x101` / `0x102` / `0x103` | ARM9 | `CarStartBoost` / `PlaneStartBoost` / `HovercraftStartBoost` | race-start boost meter: swipe ("SPIN") / spin the propeller ("SPIN") / blow ("BLOW") |
| `0x104` | ov00 | `MagicCarpet` | magic carpet ridden through Balloon Touch Challenges (kept just below the path camera) |
| `0x109` | ov01 | `GoldenBalloonReveal` | golden balloon frozen in the `SlidingIceBlock`: rises and becomes a `GoldenBalloon` |
| `0x10A` | ARM9 | `HubCoin` | coin thrown out by shaken trees and broken hub walls (spent in the Wishes shop) |
| `0x10C` | ov01 | `FutureFunLandWarp` | warp to scene `0x7D` (Future Fun Land), in place of the lighthouse after its launch |
| `0x10D` | ov01 | `RaceDoorMenu` | race-door menu (Race, Balloon Touch Challenge, Boss 1st/2nd time, Boss Touch Challenge) |
| `0x10E` / `0x10F` / `0x110` | ov01 | `TajRaceChallenge` / `TajTargetChallenge` / `TajPickupChallenge` | Taj challenges: lap race / reach 8 targets in 1800 frames / first to 10 pickups (base `TajChallenge`) |
| `0x111` | ARM9 | `ChallengeArrow` | arrow pointing at the next challenge target |
| `0x112` | ov01 | `LampRubSparkle` | sparkle under the stylus while rubbing the lamp |
| `0x113` | ARM9 | `ExhaustPuffs` | car exhaust puffs at low speed (white spray in water) |
| `0x114` | ARM9 | `SkidDust` | dust puffs while a racer slides, coloured by the surface |
| `0x115` | ov01 | `EmberSparks` | sparks drifting from a flame being blown out |
| `0x116` | ARM9 | `SparkStreaks` | sparks from wall crashes and scrapes |
| `0x117` | ARM9 | `BoostFlame` | exhaust flame, rainbow-coloured while boosting |
| `0x118` | ARM9 | `SurfaceDust` | dust, sand or snow kicked up on soft ground |
| `0x119` | ov01 | `TeleportSparkles` | rising sparkles when Taj or a racer teleports (`SE_teleport`) |
| `0x11A` | ARM9 | `WeaponExplosion` | fireball explosion of missiles and mines |
| `0x11B` | ARM9 | `MissileSmokeTrail` | smoke trail behind a missile |
| `0x11C` | ARM9 | `BubblePopSplash` | splash when a bubble trap pops (`SE_bubbles`) |
| `0x11D` | ARM9 | `SmokePuffBurst` | grey dust puff (coconut impact, broken hub wall) |
| `0x11E` | ARM9 | `BlastShockwave` | expanding smoke ring of the Magna Missile blast |
| `0x127` | ARM9 | `MenuIcon` | touchable menu icon sprite (back buttons, front-end icons) |
| `0x128` | ARM9 | `MenuDualIcon` | menu icon with a second sprite; no spawn found: probably **unused** |
| `0x129` | ARM9 | `TextLabel` | menu text label (captions, "???" for locked characters) |
| `0x12A` | ARM9 | `IconTextLabel` | menu text label with an icon |
| `0x12C` | ov02 | `FrontEndLogo` | "Diddy Kong Racing DS" logo on the title screen |
| `0x12D` | ARM9 | `LobbyVehicle` | vehicle shown in the multiplayer lobby (spawns `LobbyCar` ...) |
| `0x12E`-`0x139` | ov02 | `SelectCharacterModel` | character model on the character-select screen (one type per character) |
| `0x13A` | ov02 | `TrackEditorTT` | T.T. in the Wish Race track editor |
| `0x13B` | ov02 | `WishesTaj` | Taj on the Wishes screen, talking in a message box |
| `0x13C` / `0x13D` / `0x13E` | ov02 | `PreviewCar` / `PreviewHovercraft` / `PreviewPlane` | player's car / hovercraft / plane shown on the Wishes and results screens |
| `0x13F` / `0x140` / `0x141` | ARM9 | `LobbyCar` / `LobbyHovercraft` / `LobbyPlane` | the same vehicles in the multiplayer lobby |
| `0x142` | ov02 | `ResultsTrophy` | spinning trophy on the results screen |
| `0x143` | ARM9 | `Rocket` | red weapon levels 1-2 (and 3 in battle, boss and token scenes): straight, then homing rocket |
| `0x144` | ARM9 | `TrackRocket` | red weapon level 3 in races: follows the track to the racer ahead (`SE_homing_missile`) |
| `0x145` / `0x146` | ARM9 | `OilSlick` / `OilSlickB` | green weapon level 1: oil slick dropped by a car (`SE_oil_spill`) / by a hovercraft or plane (`SE_oil_spill_02`) |
| `0x147` | ARM9 | `Mine` | green weapon level 2: mine (`SE_lay_mine`) |
| `0x148` | ARM9 | `BubbleTrap` | green weapon level 3: bubble trap (`SE_bubbles`, pops with `SE_bal_pop`) |
| `0x149` | ARM9 | `MineB` | green weapon level 4: mine with ammo (`SE_lay_mine`) |
| `0x14A` | ARM9 | `RacerAura` | shield bubble (`SE_force_field`) or magnet field (`SE_magnet_weapon`) around a racer |
| `0x14B` | ARM9 | `SalvoRocket` | one rocket of the red level-4 salvo, launched at its own racer |
| `0x14C` | ARM9 | `HomingMissile` | red weapon level 4: pod that fires the `SalvoRocket` fan (`SE_homing_missile_02`) |
| `0x14D` / `0x14E` | ov00 | `AutopilotRocket` / `AutopilotPickup` | blue weapon level 4: rocket that places an autopilot pickup / the pickup: a timing bar where a tap in the zone gives a boost |
| `0x14F` | ARM9 | `MagnaMissile` | magnet level 4 ("Magna Msl."): touch to lock on, area blast |
| `0x150` | ARM9 | `MinimapTargetMarker` | invisible: minimap icon on the racer a missile targets |
| `0x151` | ov00 | `BattleLifeToken` | battle life token trailing a racer (4 each), dropped on a hit |
| `0x152`+`0x153` / `0x154` / `0x155` | ov03 | `TouchPathControl` / `NullTouchControl` / `TouchSteerControl` | touch-screen racer controllers: draw a path on the minimap / dummy / drag-to-steer pad (base `TouchControl`) |
| `0x159` | ARM9 | `ScorchSmoke` | smoke on a racer stunned by electricity or a fireball |
| `0x15C` | ov03 | `WizpigShockRing` | probably an electric ring on Wizpig's rocket when hit (`SE_elec_arc`) |
| `0x15D` | ov00 | `WishSceneryCluster` | Wish Race scenery placed by the track builder |
| `0x15E` | ov00 | `WishStartGate` | probably the start gate of a Wish Race track (model per world) |

Base classes without a factory type of their own:

| class | module | role |
|---|---|---|
| `Racer` | ARM9 | base of all racers (`0x0F7`-`0x0FF`) |
| `BossRacer` | ov03 | base of the bosses (`0x0DE`, `0x0DF`, `0x0E2`-`0x0E5`) |
| `StartBoostMeter` | ARM9 | race-start power meter (`0x101`-`0x103`) |
| `TajChallenge` | ov01 | Taj challenge (`0x10E`-`0x110`): teleport, rival, HUD, ending |
| `TouchControl` | ARM9 | touch-screen racer controller (`0x152`-`0x155`) |
| `Trap` | ARM9 | dropped hazard derived from `TrackItem` (`0x145`-`0x149`) |
| `Missile` | ARM9 | fired weapon (`0x143`, `0x144`, `0x14B`, `0x14D`, `0x14F`) |
| `SeekerMissile` | ARM9 | missile with a target racer (`Rocket`, ...) |
| `TrackSeekerMissile` | ARM9 | missile that follows the track segments (`TrackRocket`, `MagnaMissile`) |
| `ShakeProp` | ARM9 | prop shaken with the stylus; base of `ShakeTree` |
| `ShakeDebris` | ARM9 | particles falling from a shaken prop (`0x03B`-`0x03E`) |
| `ParticleSystem` | ARM9 | particle effects (sparkles, dust, smoke ...) |
| `AnimObject` | ARM9 | object with an animated model |
| `TriggerObject` | ARM9 | object with two trigger volumes; `SimpleTrigger` and `ModelTrigger` derive from it |
| `MenuWidget` | ARM9 | touchable menu element (`MenuIcon`, `TextLabel`, ...) |
| `MenuActor` | ov02 | front-end presenter that slides in and speaks in a `MessageBox` (`WishesTaj`, `PreviewVehicle`) |
| `PreviewVehicle` | ov02 | character in their vehicle on the Wishes/results screens (`0x13C`-`0x13E`, lobby `0x13F`-`0x141`) |
