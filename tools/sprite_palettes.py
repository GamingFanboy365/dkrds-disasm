#!/usr/bin/env python3
"""Sprite -> palette pairs taken from the code.

usage: tools/sprite_palettes.py <ver>

`SpriteList_Add(list, sprite asset, palette asset, screen)` (and
`SpriteList_AddAt`) take the palette as a separate asset ID (-1 = the u16
at the start of the sprite data, which is always 0). This scans every call
for a constant sprite ID in r1 and a constant palette ID in r2 (a literal,
or the sprite ID plus a constant, the usual `adds r2, r1, #n`), and writes
config/<ver>/sprite_palettes.txt: `sprite palette` per line. The asset
extractor uses these pairs and guesses the rest (see extract_assets.py).
"""
import glob
import re
import sys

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
    with open(f"config/{ver}/sprite_palettes.txt", "w") as out:
        out.write("# sprite asset -> palette asset, from constant SpriteList_Add(At) calls (tools/sprite_palettes.py)\n")
        for s in sorted(pairs):
            for p in sorted(pairs[s]):
                out.write(f"0x{s:04x} 0x{p:04x}\n")
    print(f"{ver}: {sum(len(v) for v in pairs.values())} pairs for {len(pairs)} sprites")


if __name__ == "__main__":
    main()
