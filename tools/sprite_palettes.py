#!/usr/bin/env python3
"""Sprite -> palette pairs taken from the code.

usage: tools/sprite_palettes.py <ver>

`SpriteList_Add(list, sprite asset, palette asset, screen)` (and
`SpriteList_AddAt`) take the palette as a separate asset ID (-1 = the u16
at the start of the sprite data, which is always 0). This scans every call
for a constant sprite ID in r1 and a constant palette ID in r2 (a literal,
or the sprite ID plus a constant, the usual `adds r2, r1, #n`), and writes
config/<ver>/sprite_palettes.txt: `sprite palette source` per line. The asset
extractor uses these pairs and guesses the rest (see extract_assets.py).

It also scans the ARM9 and overlay data for (u16 sprite, u16 palette)
pairs -- palette of the right size for the sprite's colour depth, a
little after it -- that are either preceded by the u32 2 of a UI element
descriptor (`2, sprite, palette, x, y, ...`) or part of a run of such
pairs (the per-character / per-item lists); isolated matches are left
out as likely coincidences. Code pairs win over data pairs.
"""
import glob
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(__file__))
import assets as A  # noqa: E402

CALLS = ("SpriteList_Add", "SpriteList_AddAt")


def value(L, j, reg, depth=0):
    """Constant loaded into `reg` before line j (same basic block), or None."""
    for k in range(j - 1, max(0, j - 25), -1):
        ln = L[k].strip()
        if ln.startswith(("bl ", "blx ", "b ", "bx ", "pop ")) or ln.endswith(":"):
            return None
        m = re.match(rf"movs {reg}, #(0x[0-9a-f]+|\d+)$", ln)
        if m:
            return int(m.group(1), 0)
        m = re.match(rf"ldr {reg}, \S+ @ =0x([0-9a-f]+)$", ln)
        if m:
            return int(m.group(1), 16)
        m = re.match(rf"adds {reg}, (r\d), #(0x[0-9a-f]+|\d+)$", ln)
        if m and depth < 3:
            b = value(L, k, m.group(1), depth + 1)
            return b + int(m.group(2), 0) if b is not None else None
        if re.match(rf"\w+ {reg}\b", ln):
            return None
    return None


def main():
    ver = sys.argv[1]
    pairs = {}
    for f in sorted(glob.glob(f"asm/{ver}/*/*.s")):
        L = open(f).read().split("\n")
        for j, ln in enumerate(L):
            m = re.match(r"\s+bl (\w+)$", ln)
            if m and m.group(1) in CALLS:
                s, p = value(L, j, "r1"), value(L, j, "r2")
                if s is not None and p is not None and 0 <= s < 0x10000 and 0 <= p < 0x10000 and s != p:
                    pairs.setdefault(s, set()).add(p)
    a = A.Assets(f"build/{ver}/extract/files/game/assets.bin")
    kinds = {i: A.classify(*a.get(i)[1:3]) for i in a.ids}
    spr = {i: a.get(i)[2][3] for i, k in kinds.items() if k in ("sprite-cells", "sprite-cells8")}
    pal = {i: len(a.get(i)[2]) for i, k in kinds.items() if k == "palette"}

    def ok(x, y):
        return x in spr and y in pal and 0 < y - x < 40 and pal[y] == (512 if spr[x] else 32)
    data = {}
    bins = [f"build/{ver}/extract/arm9.bin"] + sorted(glob.glob(f"build/{ver}/extract/overlay9/*"))
    for path in bins:
        b = open(path, "rb").read()
        for o in range(4, len(b) - 8, 4):
            x, y = struct.unpack_from("<HH", b, o)
            if not ok(x, y):
                continue
            desc = struct.unpack_from("<I", b, o - 4)[0] == 2
            run = ok(*struct.unpack_from("<HH", b, o - 4)) or ok(*struct.unpack_from("<HH", b, o + 4))
            if desc or run:
                data.setdefault(x, set()).add(y)
    with open(f"config/{ver}/sprite_palettes.txt", "w") as out:
        out.write("# sprite asset -> palette asset (tools/sprite_palettes.py): 'code' = constant\n"
                  "# SpriteList_Add(At) arguments, 'data' = pairs in UI descriptor tables / pair lists\n")
        for s in sorted(set(pairs) | set(data)):
            src, ps = ("code", pairs[s]) if s in pairs else ("data", data[s])
            for p in sorted(ps):
                out.write(f"0x{s:04x} 0x{p:04x} {src}\n")
    print(f"{ver}: {len(pairs)} sprites from code, {len(set(data) - set(pairs))} more from data tables")


if __name__ == "__main__":
    main()
