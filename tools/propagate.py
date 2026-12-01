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

A second pass aligns the two function lists: every unique fingerprint
match (named or not) is an anchor, and between two consecutive anchors
with the same number of functions in between, functions are paired by
position when they are the same kind (ARM/Thumb), their sizes differ by
at most 1/8 and at least 85% of their masked bytes agree.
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
        # pass 2: anchor alignment
        anchors = []
        for (th, fp), sl in sprints.items():
            dl = dprints.get((th, fp), [])
            if len(sl) == 1 and len(dl) == 1:
                anchors.append((sl[0], dl[0]))
        anchors.sort()
        sidx = {a: i for i, (a, _) in enumerate(sf)}
        didx = {a: i for i, (a, _) in enumerate(df)}
        mono = []
        for sa, da in anchors:  # keep a strictly increasing chain
            if not mono or didx[da] > didx[mono[-1][1]]:
                mono.append((sa, da))
        taken = set(dnames) | set(new)
        aligned = 0
        for (sa0, da0), (sa1, da1) in zip(mono, mono[1:]):
            i0, i1, j0, j1 = sidx[sa0], sidx[sa1], didx[da0], didx[da1]
            if i1 - i0 != j1 - j0 or i1 - i0 < 2:
                continue
            for k in range(1, i1 - i0):
                a, th = sf[i0 + k]
                b, th2 = df[j0 + k]
                if a not in snames or snames[a] in used or b in taken or th != th2:
                    continue
                ls, ld = sends[a] - a, dends[b] - b
                if abs(ls - ld) * 8 > max(ls, ld):
                    continue
                f1 = fingerprint(smods[sm], a, th, sends[a], smods[sm].cpu)
                f2 = fingerprint(dmods[dm], b, th, dends[b], dmods[dm].cpu)
                if not f1 or not f2:
                    continue
                n = min(len(f1), len(f2))
                same = sum(1 for x, y in zip(f1[:n], f2[:n]) if x == y)
                if same >= 0.85 * max(len(f1), len(f2)):
                    new[b] = snames[a]
                    taken.add(b)
                    used.add(snames[a])
                    aligned += 1
        print(f"{src}->{dst} {sm}->{dm}: {len(snames)} source names, {len(new)} copied ({aligned} by alignment)")
        if "--write" in sys.argv and new:
            with open(f"config/{dst}/names_{dm}.txt", "a") as f:
                f.write(f"# propagated from {src} {sm} by fingerprint\n")
                for a in sorted(new):
                    f.write(f"0x{a:08x} {new[a]}\n")


if __name__ == "__main__":
    main()
