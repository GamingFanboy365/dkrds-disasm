#!/usr/bin/env python3
"""Copy function names from one version to another by fingerprint.

usage: tools/propagate.py <src_ver> <dst_ver> [module ...] [--write]

For every named function in <src_ver> (config/<src>/names_<module>.txt),
take its bytes up to the next function start as found by the
disassembler, mask branch/call offsets and pointer-like literal words, and
look for the same pattern at the function starts of <dst_ver>. A name is
copied only when the match is unique in both directions. Modules are
matched by name (arm9 also searches dst arm9, ov05 searches dst ov05, ...);
pass e.g. `arm9:ov00` to map a source module to a different one.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402


def load_names(ver, mod):
    p = f"config/{ver}/names_{mod}.txt"
    out = {}
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.split("#", 1)[0].split()
            if len(ln) >= 2:
                out[int(ln[0], 16)] = ln[1]
    return out


def funcs(ver, mod):
    p = f"config/{ver}/symbols_{mod}.txt"
    out = []
    for ln in open(p):
        name, addr, kind = ln.split()
        out.append((int(addr, 16), kind == "thumb"))
    return sorted(out)


def fingerprint(m, addr, thumb, end, cpu):
    n = min(end - addr, 0x400)
    b = m.read(addr, n)
    if b is None:
        return None
    b = bytearray(b)
    i = 0
    while i + 2 <= len(b):
        if thumb:
            hw = struct.unpack_from("<H", b, i)[0]
            if (hw & 0xF800) == 0xF000 and i + 4 <= len(b):
                b[i:i + 4] = b"\0\0\0\0"
                i += 4
                continue
            i += 2
        else:
            i += 4
    # pointer-like words anywhere (literal pools) and ARM branch offsets
    for k in range(0, len(b) - 3, 2 if thumb else 4):
        if (addr + k) % 4:
            continue
        w = struct.unpack_from("<I", b, k)[0]
        if 0x01FF8000 <= w < 0x02800000 or 0x037F8000 <= w < 0x03810000:
            b[k:k + 4] = b"\0\0\0\0"
        elif not thumb and (w >> 25) & 7 == 5:
            b[k:k + 3] = b"\0\0\0"
    return bytes(b)


def main():
    args = [a for a in sys.argv[1:] if a != "--write"]
    src, dst = args[0], args[1]
    pairs = [(x.split(":")[0], x.split(":")[-1]) for x in args[2:]]
    smods = {m.name: m for m in M.load(src)[0]}
    dmods = {m.name: m for m in M.load(dst)[0]}
    if not pairs:
        pairs = [(n, n) for n in smods if n in dmods]
    for sm, dm in pairs:
        snames = load_names(src, sm)
        if not snames:
            continue
        sf, df = funcs(src, sm), funcs(dst, dm)
        sends = {a: (sf[i + 1][0] if i + 1 < len(sf) else a + 0x400) for i, (a, _) in enumerate(sf)}
        dends = {a: (df[i + 1][0] if i + 1 < len(df) else a + 0x400) for i, (a, _) in enumerate(df)}
        dprints = {}
        for a, th in df:
            fp = fingerprint(dmods[dm], a, th, dends[a], dmods[dm].cpu)
            if fp and len(fp) >= 8:
                dprints.setdefault((th, fp), []).append(a)
        sprints = {}
        for a, th in sf:
            fp = fingerprint(smods[sm], a, th, sends[a], smods[sm].cpu)
            if fp:
                sprints.setdefault((th, fp), []).append(a)
        dnames = load_names(dst, dm)
        used = set(dnames.values())
        new = {}
        for a, th in sf:
            if a not in snames or snames[a] in used:
                continue
            fp = fingerprint(smods[sm], a, th, sends[a], smods[sm].cpu)
            if not fp or len(fp) < 8:
                continue
            hit = dprints.get((th, fp), [])
            if len(hit) == 1 and len(sprints.get((th, fp), [])) == 1 and hit[0] not in dnames:
                new[hit[0]] = snames[a]
        print(f"{src}->{dst} {sm}->{dm}: {len(snames)} source names, {len(new)} copied")
        if "--write" in sys.argv and new:
            with open(f"config/{dst}/names_{dm}.txt", "a") as f:
                f.write(f"# propagated from {src} {sm} by fingerprint\n")
                for a in sorted(new):
                    f.write(f"0x{a:08x} {new[a]}\n")


if __name__ == "__main__":
    main()
