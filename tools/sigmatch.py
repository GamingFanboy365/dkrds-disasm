#!/usr/bin/env python3
"""Name functions by matching them against named reference object files.

usage: tools/sigmatch.py <ver> <module> <ref.o> [<ref.o> ...] [--write]

For every function symbol in the reference objects (assembled from another
project's NitroSDK sources, see docs/naming.md), build a byte signature in
which relocated words and branch/call offsets are masked, then look for it
at every function start found by the disassembler in <module>. A
reference function is accepted only if it matches exactly one of our
functions and that function matches no other reference function.

With --write, new names are appended to config/<ver>/names_<module>.txt
(existing names are never overwritten).
"""
import os
import re
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402

OBJDUMP = "arm-none-eabi-objdump"
PLACEHOLDER = re.compile(r"^(sub|func|FUN|unk|loc|thunk)_[0-9A-Fa-f]{6,8}$|_[0-9A-Fa-f]{7,8}$|^(MOD|ov)\d+_")
READELF = "arm-none-eabi-readelf"


def ref_functions(obj):
    """[(name, thumb, bytes, mask)] for each function in a reference object."""
    syms = subprocess.run([READELF, "-sW", obj], capture_output=True, text=True).stdout
    funcs = []
    allsyms = {}
    mapsyms = {}   # sec -> [(addr, thumb)] from $a/$t mapping symbols
    untyped = []
    for ln in syms.splitlines():
        p = ln.split()
        if len(p) >= 8 and p[0].endswith(":") and p[6].isdigit():
            val, size, typ, bind, sec, name = int(p[1], 16), int(p[2], 0), p[3], p[4], int(p[6]), p[7]
            allsyms.setdefault(sec, set()).add(val & ~1)
            if name in ("$a", "$t") or name.startswith(("$a.", "$t.")):
                mapsyms.setdefault(sec, []).append((val, name.startswith("$t")))
            elif typ == "FUNC":
                funcs.append((name, val, sec))
            elif typ == "NOTYPE" and bind == "GLOBAL":
                untyped.append((name, val, sec))
    for name, val, sec in untyped:
        modes = sorted(x for x in mapsyms.get(sec, []) if x[0] <= val)
        if modes:
            funcs.append((name, val | (1 if modes[-1][1] else 0), sec))
    if not funcs:
        return []
    # section contents
    secinfo = subprocess.run([READELF, "-SW", obj], capture_output=True, text=True).stdout
    secs = {}
    for ln in secinfo.splitlines():
        m = re.match(r"\s*\[\s*(\d+)\]\s+(\S+)\s+\S+\s+[0-9a-f]+\s+([0-9a-f]+)\s+([0-9a-f]+)", ln)
        if m:
            secs[int(m.group(1))] = (m.group(2), int(m.group(3), 16), int(m.group(4), 16))
    data = open(obj, "rb").read()
    relocs = {}
    rel = subprocess.run([READELF, "-rW", obj], capture_output=True, text=True).stdout
    cur = None
    for ln in rel.splitlines():
        m = re.match(r"Relocation section '\.rel(\S+)'", ln)
        if m:
            cur = m.group(1)
            continue
        p = ln.split()
        if cur and len(p) >= 3 and re.match(r"^[0-9a-f]{8}$", p[0]):
            relocs.setdefault(cur, set()).add(int(p[0], 16))
    out = []
    for name, val, sec in funcs:
        if sec not in secs:
            continue
        sname, off, size = secs[sec]
        start = val & ~1
        thumb = bool(val & 1)
        ends = sorted(x for x in allsyms.get(sec, ()) if x > start)
        # function ends at the next *function* symbol (local labels are inside)
        fends = sorted((v & ~1) for n, v, s in funcs if s == sec and (v & ~1) > start)
        end = fends[0] if fends else size
        b = bytearray(data[off + start:off + end])
        mask = bytearray(b"\xff" * len(b))
        for r in relocs.get(sname, ()):
            if start <= r < end:
                for k in range(4):
                    if r - start + k < len(mask):
                        mask[r - start + k] = 0
        # mask branch/call offsets
        i = 0
        while i + 2 <= len(b):
            if thumb:
                hw = struct.unpack_from("<H", b, i)[0]
                if (hw & 0xF800) == 0xF000 and i + 4 <= len(b):
                    for k in range(4):
                        mask[i + k] = 0
                    i += 4
                    continue
                i += 2
            else:
                if i + 4 > len(b):
                    break
                w = struct.unpack_from("<I", b, i)[0]
                if (w >> 25) & 7 == 5:
                    mask[i] = mask[i + 1] = mask[i + 2] = 0
                i += 4
        if len(b) >= 4:
            out.append((name, thumb, bytes(b), bytes(mask)))
    return out


def matches(sig, mask, data):
    if len(data) < len(sig):
        return False
    for k in range(len(sig)):
        if mask[k] and sig[k] != data[k]:
            return False
    return True


def main():
    args = sys.argv[1:]
    write = "--write" in args
    args = [a for a in args if a != "--write"]
    ver, modname, objs = args[0], args[1], args[2:]
    mods, _ = M.load(ver)
    mod = next(m for m in mods if m.name == modname)
    ours = []
    for ln in open(f"config/{ver}/symbols_{modname}.txt"):
        name, addr, kind = ln.split()
        ours.append((int(addr, 16), kind == "thumb", name))
    refs = []
    for o in objs:
        refs.extend(ref_functions(o))
    hits = {}
    for name, thumb, sig, mask in refs:
        if sum(1 for x in mask if x) < 12:
            continue   # too short to be meaningful
        if PLACEHOLDER.search(name):
            continue   # the reference does not know the real name either
        found = []
        for addr, th, oname in ours:
            if th != thumb:
                continue
            data = mod.read(addr, len(sig))
            if data and matches(sig, mask, data):
                found.append(addr)
        if len(found) == 1:
            hits.setdefault(found[0], []).append(name)
    good = {a: n[0] for a, n in hits.items() if len(set(n)) == 1}
    existing = {}
    p = f"config/{ver}/names_{modname}.txt"
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.split("#", 1)[0].split()
            if len(ln) >= 2:
                existing[int(ln[0], 16)] = ln[1]
    used = set(existing.values())
    new = {a: n for a, n in good.items() if a not in existing and n not in used}
    print(f"{ver} {modname}: {len(refs)} reference functions, {len(good)} unique matches, {len(new)} new names")
    if write and new:
        with open(p, "a") as f:
            f.write(f"# matched against reference objects ({os.path.basename(os.path.dirname(objs[0]))})\n")
            for a in sorted(new):
                f.write(f"0x{a:08x} {new[a]}\n")
    else:
        for a in sorted(new):
            print(f"  0x{a:08x} {new[a]}")


if __name__ == "__main__":
    main()
