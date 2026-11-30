#!/usr/bin/env python3
"""List functions that nothing in the disassembly refers to.

usage: tools/unref_funcs.py <ver>

A function counts as referenced if any instruction or data word in any
module of the version names it (bl/blx/b, ldr from a pool holding its
address, .word tables). Functions found only by the prologue sweep and
never referenced are candidates for dead (unused) code. Writes
config/<ver>/unreferenced_functions.txt and prints a per-module summary.
"""
import glob
import os
import re
import sys

ver = sys.argv[1]
defs = {}      # name -> (module, addr)
refs = set()
DEF = re.compile(r"^(\w+): @ 0x([0-9a-f]{8})")
FUNC = re.compile(r"^\t(arm|thumb)_func_start (\w+)")
TOK = re.compile(r"\b(\w*func_[0-9a-f]{8}|\w+)\b")
for path in sorted(glob.glob(f"asm/{ver}/*/*.s")):
    mod = path.split("/")[2]
    pending = None
    for ln in open(path):
        m = FUNC.match(ln)
        if m:
            pending = m.group(2)
            continue
        m = DEF.match(ln)
        if m:
            if m.group(1) == pending:
                defs[m.group(1)] = (mod, int(m.group(2), 16))
            pending = None
            continue
        if ln.startswith("\t") and not ln.startswith(("\tarm_func_start", "\tthumb_func_start")):
            code = ln.split("@", 1)[0]
            for t in TOK.findall(code):
                refs.add(t)
# names used across modules via _ext.inc are spelled the same (func_XXXXXXXX)
unref = sorted((v[0], v[1], k) for k, v in defs.items() if k not in refs)
os.makedirs(f"config/{ver}", exist_ok=True)
with open(f"config/{ver}/unreferenced_functions.txt", "w") as f:
    f.write("# module address name -- functions with no static reference (dead-code candidates)\n")
    for mod, a, name in unref:
        f.write(f"{mod} 0x{a:08x} {name}\n")
per = {}
for mod, _, _ in unref:
    per[mod] = per.get(mod, 0) + 1
tot = {}
for k, (mod, _) in defs.items():
    tot[mod] = tot.get(mod, 0) + 1
for mod in sorted(tot):
    print(f"{ver} {mod}: {per.get(mod, 0)}/{tot[mod]} functions unreferenced")
