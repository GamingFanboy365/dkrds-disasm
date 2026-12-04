# Vehicle upgrades

Vehicle upgrades are new bodywork that you buy from [Taj](Taj.md) with [Rare Coins](Rare_Coin.md). Each of the three
vehicles ([Car](Car.md), [Hovercraft](Hovercraft.md) and [Plane](Plane.md)) has its own set. Every piece changes the
look of your vehicle and nudges its stats: top speed, acceleration or handling. There are four upgrade lines,
Downforce, Sprint, Air and Customized, each with three levels, plus a cheap Race Bodywork that you need first. You can
also paint each vehicle for free.

| | |
|---|---|
| Type | Feature (shop items) |
| First appearance | New in DS |
| Where | [Taj's Wishes Menu](Taj_Wishes_Menu.md), Vehicle Upgrades |
| Lines | Race Bodywork, Downforce, Sprint, Air, Customized |
| Levels | Basic (Standard for Customized), A, B |
| Cost | 25 to 140 coins each; paint is free |
| Asset IDs | car kart `0x513`, hovercraft `0x56F`, plane `0x56E` |

## In the game

### Buying
Open the Wishes Menu, pick **Vehicle Upgrades**, choose a vehicle, then **Bodywork**.

1. Buy **Race Bodywork** (25 coins). Until you own it, the special bodywork list does not appear.
2. The **Special Bodywork** list then offers the four lines. Each line has a cheap first level and two dearer ones.
3. You can switch between bodyworks you own at any time. Picking **Standard Bodywork** puts the stock body back and
   removes the stat changes.

Each vehicle's upgrades are bought and used separately: a car upgrade does nothing for your plane.

### What they really do
The menu says Downforce improves handling, Sprint acceleration and Air top speed. The numbers in the game are a bit
different:

| Bodywork | Top speed | Acceleration | Handling | Car price | Hovercraft / plane price |
|---|---|---|---|---|---|
| Standard | - | - | - | free | free |
| Race Bodywork | +5% | +5% | +5% (none on the car) | 25 | 25 |
| Basic Downforce | +1% | - | +10% | 50 | 50 |
| Downforce A / B | +1.5% | - | +15% | 100 each | 100 each |
| Basic Sprint | +1% | +1% | - | **70** | 50 |
| Sprint A / B | +1.5% | +1.5% | - | **140** each | 100 each |
| Basic Air | +5% | +1% | - | 50 | 50 |
| Air A / B | +15% | +1.5% | - | 100 each | 100 each |
| Standard Custom | +5% | - | -10% | 50 | 50 |
| Custom A / B | +15% | - | -15% | 100 each | 100 each |

Only one bodywork is active at a time, so these do not stack.

### Tips
- **Air beats Sprint.** Both give exactly the same small acceleration boost, but Air adds far more top speed. Sprint
  is never the better pick, and on the car it is the most expensive line.
- **Downforce** is the one to choose if you keep sliding off corners. It is the only line that improves handling.
- **Customized** gives the same top speed as Air but makes the vehicle harder to steer, and adds no acceleration. It
  is mainly for looks.
- Level A and level B have the same numbers; B is just a different look.
- On the car, Race Bodywork gives speed and acceleration but no extra handling.

### Paint
Choose **Paint** instead of Bodywork to colour the vehicle with three sliders (red, green and blue). Painting is free
and each vehicle remembers its own colour.

## Differences from the N64 version
- Upgrades and paint are new. On N64 the only way to make a vehicle faster during a race was collecting bananas.

## Technical details
For ROM hackers and the curious:

- **Look index:** the active bodywork (0-13) is the vehicle look's part index (look `+0x08`, PlayerInfo `+0x3C`),
  stored per vehicle at `0x020D1070` + `0x14` / `0x34` / `0x54`.
- **Modifiers:** `Racer_GetStatModifiers` (`0x0203401C`) reads table `0x02097C70`. All 12 characters point to the
  same data (`0x02097E54`): 14 blocks of 12 s16 values in 4.12 fixed point (205 = 5%, 41 = 1%, 61 = 1.5%,
  410 = 10%, 614 = 15%). Look kinds 5-7 read blocks 8-10 and kinds 8-10 read blocks 5-7; the others read their own
  block. Modifier slots: 0-2 top speed (car, hovercraft, plane), 3-5 acceleration (same order), 6-7 car handling, 8-9
  hovercraft handling, 10-11 plane handling. They multiply the per-character stats (`0x02097C08`) in each vehicle's
  `InitStats`.
- **Menus and prices:** ov07 `WishesScene_BuildMenuItems` (`0x02102DB0`) sets the prices (car Sprint 70/140/140, all
  else 50/100/100, Race 25) and hides the Special Bodywork entry unless bit `0x1` (Race Bodywork) of the vehicle's ownership word is set.
  Ownership words: Progress `+0x58` car, `+0x5C` hovercraft, `+0x60` plane. `WishesScene_GrantWish` (`0x02103920`)
  applies a purchase. Names: Downforce `0xB07`, Air `0xB08`, Sprint `0xB09`, Customized `0xB0A`; descriptions
  `0x131F`-`0x1322`.
- **Body parts:** `Vehicle_GetBodyPartIndex`, tables `0x020981B0` (car), `0x02098B48` (hovercraft), `0x02098B80`
  (plane):

  | Look | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Car | -1 | 9 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 10 | 11 | 12 |
  | Hovercraft | -1 | 9 | 3 | 4 | 5 | 0 | 0 | 0 | 0 | 1 | 2 | 6 | 7 | 8 |
  | Plane | 0 | 15 | 7 | 8 | 9 | 10 | 11 | 12 | 4 | 5 | 6 | 1 | 2 | 3 |

- **Paint:** Wishes page 7 (`WishesScene_ColorEnter`) edits three s16 colour factors in the vehicle look (1.0 by
  default); `Racer_ApplyVehicleLook` applies them.
- **EUR:** the same data at modifiers `0x02099830`, stats `0x0209933C`, body parts `0x02099B8C`.

## Unused and cut content
- The hovercraft's three Sprint looks all use body part 0, the same as Basic Air, so on the hovercraft Sprint has no
  look of its own. Hovercraft parts 1-9 cover the other lines. Whether separate Sprint bodies were ever planned is not known.
- See [docs/unused.md](../docs/unused.md).

## See also
- [Taj's Wishes Menu](Taj_Wishes_Menu.md), [Rare Coin](Rare_Coin.md)
- [Car](Car.md), [Hovercraft](Hovercraft.md), [Plane](Plane.md)
