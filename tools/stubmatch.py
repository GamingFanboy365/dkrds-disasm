#!/usr/bin/env python3
"""Locate small reference functions (e.g. BIOS-call wrappers) anywhere in a
module by their exact bytes, and register them as code + names even when
nothing in the game calls them.

usage: tools/stubmatch.py <ver> <module> <ref.o> [--write]

Writes config/<ver>/code_<module>.txt (extra code seeds: '<addr> arm|thumb')
and appends to config/<ver>/names_<module>.txt.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402
import sigmatch as S  # noqa: E402


def main():
    a = [x for x in sys.argv[1:] if x != "--write"]
    ver, modname, obj = a
    mod = next(m for m in M.load(ver)[0] if m.name == modname)
    hits = {}
    for name, thumb, sig, mask in S.ref_functions(obj):
        if not all(mask):
            continue          # only fully position-independent stubs
        found = []
        for s in mod.segments:
            blob = mod.data[s.file_off:s.file_off + s.size]
            i = blob.find(sig)
            while i >= 0:
                if i % (2 if thumb else 4) == 0:
                    found.append((s.vaddr + i, thumb))
                i = blob.find(sig, i + 1)
        if len(found) == 1:
            hits[found[0]] = name
    names_p = f"config/{ver}/names_{modname}.txt"
    existing = {}
    if os.path.exists(names_p):
        for ln in open(names_p):
            ln = ln.split("#", 1)[0].split()
            if len(ln) >= 2:
                existing[int(ln[0], 16)] = ln[1]
    new = {k: v for k, v in hits.items() if k[0] not in existing and v not in existing.values()}
    print(f"{ver} {modname}: {len(hits)} stubs located, {len(new)} new")
    for (addr, th), n in sorted(new.items()):
        print(f"  0x{addr:08x} {'thumb' if th else 'arm'} {n}")
    if "--write" in sys.argv:
        code_p = f"config/{ver}/code_{modname}.txt"
        seeds = set()
        if os.path.exists(code_p):
            seeds = {ln.strip() for ln in open(code_p) if ln.strip() and not ln.startswith("#")}
        seeds |= {f"0x{addr:08x} {'thumb' if th else 'arm'}" for (addr, th) in hits}
        with open(code_p, "w") as f:
            f.write("# extra code entry points: <address> arm|thumb\n")
            f.writelines(f"{x}\n" for x in sorted(seeds))
        if new:
            with open(names_p, "a") as f:
                f.write(f"# located by exact bytes ({os.path.basename(obj)})\n")
                for (addr, th), n in sorted(new.items()):
                    f.write(f"0x{addr:08x} {n}\n")


if __name__ == "__main__":
    main()
