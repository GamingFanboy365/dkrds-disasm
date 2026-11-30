#!/usr/bin/env python3
"""Show which strings each function loads (via literal pools).

usage: tools/func_strings.py <ver> [--unref] [--grep REGEX]

--unref   only functions listed in config/<ver>/unreferenced_functions.txt
--grep    only functions using a string matching REGEX
Useful for spotting debug/test code and for naming functions.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402

args = sys.argv[1:]
ver = args.pop(0)
only_unref = "--unref" in args
pat = None
if "--grep" in args:
    pat = re.compile(args[args.index("--grep") + 1], re.I)

mods, _ = M.load(ver)
bymod = {m.name: m for m in mods}
main = bymod["arm9"]


def cstring(m, a):
    for mm in (m, main):
        b = mm.read(a, 1)
        if b is None:
            continue
        s = mm.seg_of(a)
        o = s.file_off + a - s.vaddr
        end = mm.data.find(b"\0", o, o + 256)
        if end <= o:
            return None
        raw = mm.data[o:end]
        if len(raw) >= 3 and all(32 <= c < 127 or c in (9, 10) for c in raw):
            return raw.decode()
        return None
    return None


unref = set()
if only_unref:
    for ln in open(f"config/{ver}/unreferenced_functions.txt"):
        if not ln.startswith("#"):
            unref.add(ln.split()[2])

FUNC = re.compile(r"^(\w+): @ 0x([0-9a-f]{8})")
VAL = re.compile(r"@ =0x([0-9a-f]{8})")
for path in sorted(glob.glob(f"asm/{ver}/*/*.s")):
    m = bymod[path.split("/")[2]]
    cur = None
    strs = []

    def flush():
        if cur and strs and (not only_unref or cur in unref):
            if pat is None or any(pat.search(s) for s in strs):
                print(f"{m.name} {cur}: " + " | ".join(repr(s) for s in dict.fromkeys(strs)))

    for ln in open(path):
        if ln.startswith(("\tarm_func_start", "\tthumb_func_start")):
            flush()
            cur, strs = ln.split()[1], []
            continue
        v = VAL.search(ln)
        if v and cur:
            s = cstring(m, int(v.group(1), 16))
            if s:
                strs.append(s)
    flush()
