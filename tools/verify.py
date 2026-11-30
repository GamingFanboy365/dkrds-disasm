#!/usr/bin/env python3
"""Assemble + link every module of a version and compare with the baserom.

usage: tools/verify.py <ver> [--fix] [module ...]

With --fix, instructions whose bytes differ are added to
config/<ver>/raw_<module>.txt so the next tools/disasm.py run emits them
as raw words. Built binaries go to build/<ver>/bin/.
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402

AS = "arm-none-eabi-as"
LD = "arm-none-eabi-ld"
OBJCOPY = "arm-none-eabi-objcopy"


def build_module(ver, m):
    out = f"build/{ver}/bin"
    os.makedirs(out, exist_ok=True)
    src = f"asm/{ver}/{m.name}.s"
    obj = f"{out}/{m.name}.o"
    elf = f"{out}/{m.name}.elf"
    binf = f"{out}/{m.name}.bin"
    march = "armv5te" if m.cpu == 9 else "armv4t"
    r = subprocess.run([AS, f"-march={march}", "-mthumb-interwork", "-I", ".", "-o", obj, src],
                       capture_output=True, text=True)
    if r.returncode:
        return None, r.stderr
    r = subprocess.run([LD, "-T", f"asm/{ver}/{m.name}.ld", "--no-warn-rwx-segments", "--use-blx", "-o", elf, obj],
                       capture_output=True, text=True)
    if r.returncode:
        return None, r.stderr
    r = subprocess.run([OBJCOPY, "-O", "binary", elf, binf], capture_output=True, text=True)
    if r.returncode:
        return None, r.stderr
    return open(binf, "rb").read(), ""


def addr_of(m, off):
    for s in m.segments:
        if s.file_off <= off < s.file_off + s.size:
            return s.vaddr + off - s.file_off
    return None


def main():
    args = sys.argv[1:]
    ver = args.pop(0)
    fix = "--fix" in args
    only = [a for a in args if not a.startswith("--")]
    mods, _ = M.load(ver)
    ok_all = True
    for m in mods:
        if only and m.name not in only:
            continue
        data, err = build_module(ver, m)
        if data is None:
            ok_all = False
            lines = err.strip().splitlines()
            print(f"{ver} {m.name}: BUILD FAILED ({len(lines)} lines)")
            print("\n".join(lines[:15]))
            if fix:
                # map assembler errors back to instruction addresses via line comments
                bad = set()
                import re
                for ln in lines:
                    mm = re.match(r"(.+?\.s):(\d+): Error", ln)
                    if mm:
                        src = open(mm.group(1)).read().splitlines()
                        n = int(mm.group(2)) - 1
                        # walk back to find address via preceding labels is unreliable; use addr map file
                        amap = f"build/{ver}/maps/" + mm.group(1).split(f"asm/{ver}/", 1)[1] + ".map"
                        if os.path.exists(amap):
                            am = dict(x.split() for x in open(amap))
                            if str(n + 1) in am:
                                bad.add(int(am[str(n + 1)], 16))
                _append_raw(ver, m.name, bad)
            continue
        want = m.data
        if data == want:
            print(f"{ver} {m.name}: OK ({len(data):#x} bytes)")
            continue
        ok_all = False
        diffs = []
        for o in range(min(len(data), len(want))):
            if data[o] != want[o]:
                diffs.append(o)
        print(f"{ver} {m.name}: MISMATCH size {len(data):#x} vs {len(want):#x}, {len(diffs)} bytes differ")
        for o in diffs[:10]:
            a = addr_of(m, o)
            print(f"   off {o:#x} addr {a:#x}: {data[o]:02x} != {want[o]:02x}")
        if fix and len(data) == len(want):
            bad = {addr_of(m, o) & ~1 for o in diffs} | {addr_of(m, o) & ~3 for o in diffs}
            _append_raw(ver, m.name, bad)
    sys.exit(0 if ok_all else 1)


def _append_raw(ver, name, addrs):
    p = f"config/{ver}/raw_{name}.txt"
    old = set()
    if os.path.exists(p):
        old = {x.split()[0] for x in open(p) if x.strip()}
    new = old | {f"{a:08x}" for a in addrs if a is not None}
    with open(p, "w") as f:
        f.write("".join(f"{x}\n" for x in sorted(new)))
    print(f"   -> {len(new) - len(old)} new raw entries in {p}")


if __name__ == "__main__":
    main()
