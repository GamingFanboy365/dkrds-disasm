#!/usr/bin/env python3
"""Recover the object-type table from the object factory.

usage: tools/objects.py <ver>

The factory (USA: func_0205A5E0, Object_CreateByType) is a Thumb switch on
the object type; each case does `operator_new(size)` and calls the class
constructor (directly, or behind a `bne` over the branch to the default
handler); cases without a class go to the default handler. Also lists
the constant types passed to the spawner (Object_Spawn). Note: the second
list of a .lev manifest holds sound-effect IDs (docs/formats.md), not
factory types, so it is not used here.
Writes config/<ver>/objects.txt.
"""
import glob
import json
import os
import re
import struct
import sys

FACTORY = {"usa": "Object_CreateByType", "eur": "Object_CreateByType"}
SPAWN = {"usa": "Object_Spawn", "eur": "Object_Spawn"}


def main():
    ver = sys.argv[1]
    files = {f: open(f).read().splitlines() for f in sorted(glob.glob(f"asm/{ver}/*/*.s"))}
    fac = FACTORY[ver]
    table = {}
    for f, L in files.items():
        s = next((i for i, l in enumerate(L) if l.startswith(fac + ":")), None)
        if s is None:
            continue
        e = next(i for i in range(s + 1, len(L)) if "func_start" in L[i])
        cases = {}
        for l in L[s:e]:
            m = re.search(r"case (\d+) -> (\S+)", l)
            if m:
                cases.setdefault(m.group(2), []).append(int(m.group(1)))
        labels = {re.match(r"^(\.?\w+):", l).group(1): i for i, l in enumerate(L[s:e], s)
                  if re.match(r"^(\.?\w+):", l)}
        for lab, types in cases.items():
            i = labels.get(lab)
            size = ctor = None
            if i is not None:
                r0 = None
                seen_new = False
                for l in L[i + 1:i + 16]:
                    m = re.match(r"^(\.?\w+):", l)
                    if (m and m.group(1) in cases) or l.strip().startswith("pop "):
                        break               # next case, or the end of this one
                    m = re.match(r"\s+ldr r0, \S+ @ =0x([0-9a-f]+)", l) or re.match(r"\s+movs r0, #(0x[0-9a-f]+|\d+)$", l)
                    if m:
                        r0 = int(m.group(1), 16) if "=" in l else int(m.group(1), 0)
                    m = re.match(r"\s+bl (\S+)$", l)
                    if m and m.group(1).startswith(".L"):
                        continue            # long branch to the default handler
                    if m and m.group(1) == "operator_new":
                        seen_new = True
                        size = r0
                    elif m and seen_new:    # first call after operator new: the constructor
                        ctor = m.group(1)
                        break
                    elif m:
                        r0 = None
            for t in types:
                table[t] = (size, ctor)
        break
    spawned = set()
    for L in files.values():
        for i, l in enumerate(L):
            if l.strip() == f"bl {SPAWN[ver]}":
                for j in range(i - 1, max(0, i - 10), -1):
                    m = re.match(r"\s+movs r1, #(0x[0-9a-f]+|\d+)$", L[j]) or re.match(r"\s+ldr r1, \S+ @ =0x([0-9a-f]{8})$", L[j])
                    if m:
                        spawned.add(int(m.group(1), 16) if "=" in L[j] else int(m.group(1), 0))
                        break
                    if re.match(r"\s+(adds|subs|ldr|ldrh|lsls|mov|movs) r1\b", L[j]):
                        break
    # a constructor in an overlay is called as sym_<address> (overlays share addresses):
    # use the name when exactly one module has a constructor there
    at = {}
    for nf in glob.glob(f"config/{ver}/names_*.txt"):
        for ln in open(nf):
            p = ln.split("#")[0].split()
            if len(p) >= 2 and re.match(r"\w+_Ctor\d*$", p[1]):
                at.setdefault(int(p[0], 16), set()).add(p[1])
    for t, (size, ctor) in list(table.items()):
        m = re.match(r"sym_([0-9a-f]{8})$", ctor or "")
        if m and len(at.get(int(m.group(1), 16), ())) == 1:
            table[t] = (size, next(iter(at[int(m.group(1), 16)])))
    os.makedirs(f"config/{ver}", exist_ok=True)
    ctors = {}
    for t, (size, ctor) in table.items():
        if ctor:
            ctors.setdefault(ctor, []).append(t)
    with open(f"config/{ver}/objects.txt", "w") as out:
        out.write("# type size constructor spawned-by-constant  (tools/objects.py)\n")
        for t in sorted(table):
            size, ctor = table[t]
            if ctor is None:
                continue
            out.write(f"0x{t:03x} {size if size is not None else '-':>6} {ctor:28} "
                      f"{'spawned' if t in spawned else '-'}\n")
    n_cls = sum(1 for v in table.values() if v[1])
    print(f"{ver}: {len(table)} factory cases, {n_cls} with a class ({len(ctors)} distinct constructors), "
          f"{len(spawned & set(t for t, v in table.items() if v[1]))} spawned by constant")


if __name__ == "__main__":
    main()
