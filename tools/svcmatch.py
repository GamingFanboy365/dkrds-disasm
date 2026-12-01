#!/usr/bin/env python3
"""Name BIOS-call (SWI) wrapper functions by comparing their instruction
text with a reference syscall library listing.

usage: tools/svcmatch.py <ver> <module> <ref_syscall.s> [--write]
"""
import glob
import os
import re
import sys


def norm(ins):
    ins = ins.split("@")[0].split(";")[0].strip().lower()
    if not ins:
        return None
    ins = re.sub(r"^swi\s+(0x[0-9a-f]+|\d+)", lambda m: f"svc #{int(m.group(1), 0)}", ins)
    ins = re.sub(r"^svc\s+#(0x[0-9a-f]+|\d+)", lambda m: f"svc #{int(m.group(1), 0)}", ins)
    ins = re.sub(r"#(0x[0-9a-f]+)", lambda m: f"#{int(m.group(1), 16)}", ins)
    ins = re.sub(r"^(mov|add|sub|lsl|lsr|asr|and|orr|eor|neg|mul)s\b", r"\1", ins)
    ins = re.sub(r"\s+", " ", ins).replace(", ", ",")
    return ins


def ref_funcs(path):
    out, cur = {}, None
    for ln in open(path):
        s = ln.strip()
        m = re.match(r"^([A-Za-z_]\w*):", s)
        if m and not s.startswith("_0"):
            cur = m.group(1)
            out[cur] = []
            continue
        if cur and s and not s.startswith((".", ";", "@")):
            n = norm(s)
            if n:
                out[cur].append(n)
    return {k: v for k, v in out.items() if v and any(x.startswith("svc") for x in v)}


def our_funcs(ver, mod):
    out, cur = {}, None
    for f in sorted(glob.glob(f"asm/{ver}/{mod}/*.s")):
        for ln in open(f):
            m = re.match(r"^(\w+): @ 0x([0-9a-f]{8})", ln)
            if m:
                cur = (int(m.group(2), 16), m.group(1))
                out[cur] = []
                continue
            if ln.startswith(("\tthumb_func_start", "\tarm_func_start")):
                cur = None
                continue
            if cur and ln.startswith("\t") and not ln.startswith("\t."):
                out[cur].append(norm(ln))
            elif cur and ln.startswith("\t.word"):
                cur = None
    return out


def main():
    a = [x for x in sys.argv[1:] if x != "--write"]
    ver, mod, ref = a
    refs = ref_funcs(ref)
    ours = our_funcs(ver, mod)
    by_body = {}
    for name, body in refs.items():
        by_body.setdefault(tuple(body), []).append(name)
    found = {}
    for (addr, oname), body in ours.items():
        for rbody, names in by_body.items():
            if len(names) == 1 and tuple(body[:len(rbody)]) == rbody and \
                    (len(body) == len(rbody) or body[len(rbody) - 1].startswith("bx")):
                found.setdefault(addr, set()).add(names[0])
    good = {k: next(iter(v)) for k, v in found.items() if len(v) == 1}
    counts = {}
    for n in good.values():
        counts[n] = counts.get(n, 0) + 1
    good = {k: v for k, v in good.items() if counts[v] == 1}
    p = f"config/{ver}/names_{mod}.txt"
    existing = {}
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.split("#", 1)[0].split()
            if len(ln) >= 2:
                existing[int(ln[0], 16)] = ln[1]
    new = {k: v for k, v in good.items() if k not in existing and v not in existing.values()}
    print(f"{ver} {mod}: {len(refs)} reference SWI wrappers, {len(new)} new names")
    if "--write" in sys.argv and new:
        with open(p, "a") as f:
            f.write("# BIOS call wrappers (matched against a NitroSDK 3.2 syscall listing)\n")
            for k in sorted(new):
                f.write(f"0x{k:08x} {new[k]}\n")
    else:
        for k in sorted(new):
            print(f"  0x{k:08x} {new[k]}")


if __name__ == "__main__":
    main()
