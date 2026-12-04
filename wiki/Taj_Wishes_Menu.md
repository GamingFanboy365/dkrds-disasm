# Taj's Wishes Menu

Taj's Wishes menu is the shop of Diddy Kong Racing DS. You open it by rubbing the magic lamp in [Taj](Taj.md)'s tent on [Timber's Island](Timbers_Island.md), or by asking Taj for a wish when you meet him on the island. Here you spend the [Rare Coins](Rare_Coin.md) you pick up while racing. You can buy [vehicle upgrades](Vehicle_upgrades.md), paint your vehicle, personalise your profile, and unlock new tracks, modes and tools. The N64 game had no shop at all, so the whole menu is new in DS.

| | |
|---|---|
| Type | Mode / menu (shop) |
| First appearance | New in DS |
| How to open | Rub the magic lamp in Taj's tent, or pick "wishes" when you talk to Taj in the hub |
| Currency | Rare Coins (the counter stops at 9,999) |
| Sections | Vehicle Upgrades, Personalize Game, Unlockables, Change Character |
| Music | The lobby theme (the same one as the world hubs) |
| Asset IDs | scene `0x11` (`LEVEL_FE_WISHES.lev`) |

## In the game

The first page has four choices:

- **Vehicle Upgrades**: pick the Car, Hovercraft or Plane, then choose Paint or Bodywork.
- **Personalize Game**: Edit Name, Edit Icon, Sound Recorder and Edit Billboard. The last two appear only after you buy them.
- **Unlockables**: the shop of tracks, modes and extras.
- **Change Character**: swap your racer.

Before every purchase the game asks "Are you sure you want to buy this option?". If you cannot afford it, Taj tells you to go and pick up more coins while racing.

### Paint

Painting is **free**. Three colour sliders (red, green and blue) set your vehicle's colour.

### Bodywork

Each vehicle has its own set of bodywork, and the three vehicles are bought separately.

| Bodywork | What it does | Car | Hovercraft | Plane |
|---|---|---|---|---|
| Standard Bodywork | Back to the stock body. This removes the vehicle's upgrades. | free | free | free |
| Race Bodywork | A new body style | 25 | 25 | 25 |
| Downforce (Basic / A / B) | Better handling and cornering | 50 / 100 / 100 | 50 / 100 / 100 | 50 / 100 / 100 |
| Sprint (Basic / A / B) | Better acceleration | **70 / 140 / 140** | 50 / 100 / 100 | 50 / 100 / 100 |
| Air (Basic / A / B) | Higher top speed | 50 / 100 / 100 | 50 / 100 / 100 | 50 / 100 / 100 |
| Customized (Standard / A / B) | More speed and a custom look, but worse handling | 50 / 100 / 100 | 50 / 100 / 100 | 50 / 100 / 100 |

Buying a performance upgrade also unlocks the matching "special" bodywork. Note that the car's Sprint parts cost more than everyone else's: 70 and 140 coins instead of 50 and 100.

### Unlockables

| Item | Cost | What you get |
|---|---|---|
| Thunder Cove | 80 | A [DK Island](DK_Island.md) track |
| Meandering Mount | 80 | A DK Island track |
| Splashdown Pass | 80 | A DK Island track |
| Strangled Shrine | 80 | A DK Island track |
| Coin Challenge | 20 | The single-player [Silver Coin Challenge](Silver_Coin_Challenge.md) mode |
| Coin Ch. Mirror | 20 | The same mode on mirrored tracks. It is hidden until you unlock Adventure 2. |
| SP Wish Race | 50 | Single-player [Wish Race](Wish_Race.md). It appears after you free [T.T.](TT.md) in a world. |
| MP Wish Race | 50 | Multiplayer Wish Race (same condition) |
| MP Token Tussle | 50 | Token Tussle for [Multiplayer](Multiplayer.md) |
| Battle Track 1-4 | 30 each | The four [Battle Mode](Battle_Mode.md) arenas |
| Billboard Editor | 50 | The [Billboard Editor](Billboard_Editor.md) |
| Sound Recorder | 50 | The [Sound Recorder](Sound_Recorder.md) |
| T.T., Taj, Drumstick, Wizpig | free | Racers. Each one only shows up here as owned once you have unlocked them in play. |
| Mirror Mode, Adventure 2 | free | Owned once you unlock [Adventure 2](Adventure_2.md) by finishing [Adventure Mode](Adventure_Mode.md) |
| Credits | free | Watch the staff credits again. It is owned once you beat Wizpig the first time. |

An item you cannot get yet is listed as "- HIDDEN -".

Tips:

- Coins carry over between all modes, so cheap Coin Challenge runs are a good way to save up.
- Buy the four arenas before you invite friends to play [Battle Mode](Battle_Mode.md).

## Differences from the N64 version

- The N64 game had no coins and no shop. Its bananas only made you faster. On DS, Rare Coins are spent here.
- The battle arenas, which were part of the N64 adventure, are bought from this shop on DS.
- The bodywork upgrades, paint, name, icon, billboard and recorded sounds are all new in DS.

## Technical details

For ROM hackers and the curious:

- **Scene and overlay:** scene `0x11` `LEVEL_FE_WISHES`, class `WishesScene` in overlay 7. `WishesScene_EnterPage` (`0x02101A3C`) switches between these pages:

  | page | contents |
  |---|---|
  | 5 | menu |
  | 6 | name |
  | 7 | colours |
  | 8 | billboard editor |
  | 9 | sound recorder |
  | 10 | shop |
  | 20 | icon editor |
  | 21 | icon picker |
  | 22 | billboard picker |
- **Menu table:** ov07 `0x021086DC`, `0x30` bytes per menu, text IDs at `+0x1C`. Menu 0 is the top level, menu 1 the vehicle choice, menus 2/9/16 Paint/Bodywork, menus 3/10/17 the bodywork lists, and menus 4/11/18 Special Bodywork. Menu `0x19` is Personalize, 23 is the yes/no confirmation and 24 is "not enough coins".
- **Upgrade prices:** set in `WishesScene_BuildMenuItems` (`0x02102DB0`).
  - Ownership bits are in Progress `+0x58` / `+0x5C` / `+0x60` (car / hover / plane): bit 1 Race; 2/4/8 Downforce; `0x10`/`0x20`/`0x40` Sprint; `0x80`/`0x100`/`0x200` Air; `0x400`/`0x800`/`0x1000` Custom.
  - The active bodywork is stored in the per-vehicle records at `0x020D1070` + `0x14` / `+0x34` / `+0x54`.
  - `WishesScene_CheckPrice` (`0x02103D24`) opens menu 23 or 24.
  - `WishesScene_GrantWish` (`0x02103920`) applies the purchase.
- **Description texts:** `0x131F` handling, `0x1320` acceleration, `0x1321` top speed, `0x1322` custom.
- **Bodywork notes:** `0x131C` warns that standard bodywork removes upgrades. `0x131D` explains the special bodyworks.
- **Shop:**
  - The shop is object `0xF4` (`WishShop`) and `ShopItem_Buy` is at `0x02052DB8`.
  - Its 22-entry item table is at ARM9 `0x0209A270`, 16 bytes per entry: `+0` category, `+4` name text, `+8` u16 price, `+0xA` "show as hidden" byte, `+0xC` misc flag.
  - The misc flag is set with `Progress_SetMiscFlags`, in Progress word `+0x508`. The flags are:

    | item | misc flag |
    |---|---|
    | DK Island tracks | `0x4000`, `0x2000`, `0x8000`, `0x10000` |
    | Coin Challenge | `0x1` |
    | Coin Ch. Mirror | `0x2` |
    | MP Token Tussle | `0x4` |
    | Battle tracks | `0x8`-`0x40` |
    | Drumstick | `0x80` |
    | T.T. | `0x100` |
    | Taj | `0x200` |
    | Wizpig | `0x400` |
    | SP Wish Race | `0x800` |
    | MP Wish Race | `0x1000` |
    | Billboard Editor | `0x20000` |
    | Sound Recorder | `0x40000` |
  - Gates:
    - The Wish Race items need `Progress_CountFlags25` > 0 (a T.T. freed).
    - The mirror and Adventure 2 items need `Progress_HasFlag4000OrA2Started`.
    - Credits needs Progress flag `0x2000` (Wizpig beaten) and leaves to scene `0xB7` through `WishShop_ExitToCredits`.
- **Coins:** Progress `+0x28`. `Progress_AddCoins` clamps the total to 9999.
- **Texts:** the hidden-item text is `0x125B`. Item descriptions are `0x126A`-`0x127E`.

## Unused and cut content

- The text table has a shop-style label "MUSIC PLAYER" (`0xB56`). No shop entry or menu uses it, which suggests a sound-test item was planned for the shop. See [docs/unused.md](../docs/unused.md) for other unused content.

## See also

- [Taj](Taj.md), [Rare Coin](Rare_Coin.md), [Vehicle upgrades](Vehicle_upgrades.md)
- [Billboard Editor](Billboard_Editor.md), [Sound Recorder](Sound_Recorder.md)
- [DK Island](DK_Island.md), [Battle Mode](Battle_Mode.md), [Silver Coin Challenge](Silver_Coin_Challenge.md)
- [Options and saving](Options_and_saving.md)
