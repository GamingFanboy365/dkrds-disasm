#!/usr/bin/env python3
"""Name functions from assert strings.

usage: tools/assertnames.py <ver> [--write]

Library code compiled with asserts loads (expression, "file.c", line,
"FunctionName") for each check. For every function, take the identifier
strings that are loaded right after a "*.c" string; if there is exactly
one, and no other function yields the same one, it is the function's own
name (__FUNCTION__). Names go to config/<ver>/names_<module>.txt.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402

IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{3,}$")
DENY = {"time"}  # too generic to trust
VAL = re.compile(r"@ =0x([0-9a-f]{8})")


def main():
    ver = sys.argv[1]
    mods, _ = M.load(ver)
    by = {m.name: m for m in mods}
    main_m = by["arm9"]

    def cstr(m, a):
        for mm in (m, main_m):
            s = mm.seg_of(a)
            if s:
                o = s.file_off + a - s.vaddr
                e = mm.data.find(b"\0", o, o + 128)
                t = mm.data[o:e]
                if e > o and all(32 <= c < 127 for c in t):
                    return t.decode()
        return None

    cands = {}   # (mod, addr) -> set(names)
    for f in sorted(glob.glob(f"asm/{ver}/*/*.s")):
        modname = f.split("/")[2]
        m = by[modname]
        cur, strs = None, []

        def done():
            if cur is None:
                return
            names = set()
            for i, s in enumerate(strs):
                if s.endswith((".c", ".cpp")) and i + 1 < len(strs) and IDENT.match(strs[i + 1]) and strs[i + 1] not in DENY:
                    names.add(strs[i + 1])
            if names:
                cands[cur] = names

        for ln in open(f):
            mm = re.match(r"^(\w+): @ 0x([0-9a-f]{8})", ln)
            if mm and (ln.startswith(mm.group(1)) and "func" in ln or cur is None or True):
                pass
            if ln.startswith(("\tthumb_func_start", "\tarm_func_start")):
                done()
                cur, strs = None, []
                continue
            if mm and cur is None:
                cur = (modname, int(mm.group(2), 16), mm.group(1))
                continue
            v = VAL.search(ln)
            if v and cur:
                s = cstr(m, int(v.group(1), 16))
                if s and (not strs or strs[-1] != s):
                    strs.append(s)
        done()
    single = {k: next(iter(v)) for k, v in cands.items() if len(v) == 1}
    count = {}
    for n in single.values():
        count[n] = count.get(n, 0) + 1
    good = {k: n for k, n in single.items() if count[n] == 1}
    permod = {}
    for (modname, addr, old), n in good.items():
        permod.setdefault(modname, {})[addr] = (n, old)
    for modname, d in sorted(permod.items()):
        p = f"config/{ver}/names_{modname}.txt"
        existing = {}
        if os.path.exists(p):
            for ln in open(p):
                ln = ln.split("#", 1)[0].split()
                if len(ln) >= 2:
                    existing[int(ln[0], 16)] = ln[1]
        new = {a: n for a, (n, old) in d.items() if a not in existing and n not in existing.values()
               and re.match(r".*func_[0-9a-f]{8}$", old)}
        print(f"{ver} {modname}: {len(new)} new names from asserts")
        if "--write" in sys.argv and new:
            with open(p, "a") as f:
                f.write("# from assert strings (__FUNCTION__ after the source file name)\n")
                for a in sorted(new):
                    f.write(f"0x{a:08x} {new[a]}\n")
        elif new:
            for a in sorted(new):
                print(f"  0x{a:08x} {new[a]}")


if __name__ == "__main__":
    main()
