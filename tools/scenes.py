#!/usr/bin/env python3
"""Recover the scene table from the disassembly.

usage: tools/scenes.py <ver> [--md]

Every scene (menu, race, hub, cutscene, ...) is a global C++ object built
by a static initializer that calls the base constructor
`Scene_Ctor(obj, &def)` (USA/EUR: func_020417d4) -- directly, or through a
subclass constructor that forwards `def` in r1. The constructor links the
object into a global list; `Scene_Find(id)` walks it comparing
`def->id`. Each `def` starts with:

    +0x00 u32  scene id   (the value the game stores to switch scenes)
    +0x04 char *level     (.lev manifest in game/)

The rest of the record depends on the scene class (see docs/scenes.md).
"""
import glob
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402

BASE_CTOR = {"usa": "Scene_Ctor", "eur": "Scene_Ctor"}
LDR = re.compile(r"\s+ldr (r[01]), \S+ @ =0x([0-9a-f]{8})")


def find_base_ctor(ver):
    """The base ctor stores a vtable at [r0], r1 at [r0+0xc] and calls the
    list-link helper. Identify it by name if known, else by shape."""
    if BASE_CTOR.get(ver):
        return BASE_CTOR[ver]
    pat = ["push {r4, lr}", "adds r4, r0, #0", "movs r2, #0", "str r2, [r4, #8]",
           "str r2, [r4, #4]"]
    for f in sorted(glob.glob(f"asm/{ver}/arm9/*.s")):
        L = open(f).read().splitlines()
        for i, ln in enumerate(L):
            if ln.startswith("\tthumb_func_start "):
                body = [x.strip() for x in L[i + 2:i + 2 + 8]]
                if body[:5] == pat and body[6].startswith("str r2, [r4]") and body[7] == "str r1, [r4, #0xc]":
                    return ln.split()[1]
    return None


def load_asm(ver):
    files = {}
    for f in sorted(glob.glob(f"asm/{ver}/*/*.s")):
        files[f] = open(f).read().splitlines()
    return files


def wrappers(files, base):
    """Functions that call `base` within their first few instructions
    without touching r1 (subclass constructors forwarding the def)."""
    out = {base}
    changed = True
    while changed:
        changed = False
        for L in files.values():
            for i, ln in enumerate(L):
                if not ln.startswith(("\tthumb_func_start ", "\tarm_func_start ")):
                    continue
                name = ln.split()[1]
                if name in out:
                    continue
                for j in range(i + 2, min(i + 8, len(L))):
                    s = L[j].strip()
                    if re.match(r"(ldr|mov|movs|adds|add) r1\b", s):
                        break
                    if s.startswith("bl ") and s[3:] in out:
                        out.add(name)
                        changed = True
                        break
    return out


def main():
    ver = sys.argv[1]
    md = "--md" in sys.argv
    mods, info = M.load(ver)
    by = {m.name: m for m in mods}
    files = load_asm(ver)
    base = find_base_ctor(ver)
    ctors = wrappers(files, base)
    defs = {}
    for f, L in files.items():
        mod = f.split("/")[2]
        for i, ln in enumerate(L):
            s = ln.strip()
            if not (s.startswith("bl ") and s[3:] in ctors):
                continue
            regs = {}
            for j in range(i - 1, max(0, i - 8), -1):
                m = LDR.match(L[j])
                if m and m.group(1) not in regs:
                    regs[m.group(1)] = int(m.group(2), 16)
            if "r1" in regs:
                defs.setdefault(regs["r1"], (mod, regs.get("r0")))

    def read(mod, a, n):
        for m in (by[mod], by["arm9"]):
            b = m.read(a, n)
            if b:
                return b
        return None

    def cstr(mod, a):
        for m in (by[mod], by["arm9"]):
            s = m.seg_of(a)
            if s:
                o = s.file_off + a - s.vaddr
                e = m.data.find(b"\0", o, o + 80)
                t = m.data[o:e]
                if e > o and all(32 <= c < 127 for c in t):
                    return t.decode()
        return None

    files_lc = {p.split("/")[-1].lower(): p for p in info["files"].values()}
    rows = []
    for rec, (mod, obj) in defs.items():
        w = struct.unpack("<4I", read(mod, rec, 16))
        lev = cstr(mod, w[1]) if w[1] else None
        exists = (lev.lower() in files_lc) if lev else None
        rows.append({"id": w[0], "module": mod, "def": rec, "object": obj, "level": lev,
                     "exists": exists, "word2": w[2], "word3": w[3]})
    rows.sort(key=lambda r: (r["id"], r["def"]))
    os.makedirs(f"config/{ver}", exist_ok=True)
    json.dump(rows, open(f"config/{ver}/scenes.json", "w"), indent=1)
    referenced = {r["level"].lower() for r in rows if r["level"]}
    orphans = sorted(p for k, p in files_lc.items() if k.endswith(".lev") and k not in referenced)
    if md:
        print("| id | level | defined in | def | file exists |")
        print("|---|---|---|---|---|")
        for r in rows:
            ex = "" if r["exists"] is None else ("yes" if r["exists"] else "**missing**")
            print(f"| `0x{r['id']:02X}` | {('`' + r['level'] + '`') if r['level'] else '-'} | "
                  f"{r['module']} | `0x{r['def']:08X}` | {ex} |")
        print()
        print("Level files no scene refers to: " + ", ".join(f"`{p}`" for p in orphans))
    else:
        for r in rows:
            print(f"0x{r['id']:02x} {r['module']:5} 0x{r['def']:08x} {r['level']} "
                  f"{'' if r['exists'] in (None, True) else 'MISSING'}")
        print("ctor:", base, "wrappers:", len(ctors) - 1, "scenes:", len(rows))
        print("orphan .lev files:", ", ".join(orphans))


if __name__ == "__main__":
    main()
