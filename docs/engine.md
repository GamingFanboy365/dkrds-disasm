# Engine notes

Runtime systems recovered from the code (addresses are USA ARM9). Object
layout and the object factory are in [`objects.md`](objects.md).

## Network session

A global at `0x027E0080` points to the current network session object, or
is NULL in single player (`Net_SetSession` / `Net_GetSession`). Code that
cares about multiplayer asks `Net_IsConnected()` (session method `+0x10`)
and `Net_GetLocalPlayerId()` (method `+0x20`, 0 when offline); several
objects compare the latter with a stored player ID to tell whether they
belong to the local player.

Three session classes share the interface (vtables of 24 methods):

| vtable | instance | notes |
|---|---|---|
| `0x0209375C` | -- | base class (`0x0200B9A8`), state block at `0x020A0C80` |
| `0x02093484` | `0x0209E2D8` | derived from the base; installed temporarily by `0x020095F4`, which saves and later restores the previous session |
| `0x020934F8` | `0x0209E360` | Nintendo Wi-Fi Connection: calls into overlay 5 and builds the matchmaking filter `game_mtype = 'DKR'` |

## Sprites

2D sprites are 0x44-byte nodes (vtable `0x02093A9C`, `Sprite_Ctor`) kept
in linked lists (`SpriteList_Add`, `SpriteList_AddAt`). Each refers to a
type-`0x00` asset (`Sprite_SetAsset`): byte 3 of the asset data tells a
sprite-cell set (0) from a sprite animation (1, sets sprite flag `0x20`),
matching the two subtypes in [`formats.md`](formats.md). `+0x28` selects
the screen (1 = sub screen); character VRAM comes from pool 4 or 5
(`VramPool_Alloc`). Flag changes (`Sprite_SetFlags` / `Sprite_ClearFlags`,
flags at `+0x3C`) set bit `0x4000` so the sprite is re-uploaded.
