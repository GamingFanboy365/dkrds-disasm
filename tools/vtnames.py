#!/usr/bin/env python3
"""Name object virtual methods from their vtables.

usage: tools/vtnames.py <ver> [--write]

Object vtables are recognised by the base class's empty defaults in slots
4 and 6 (USA func_0200E66C / func_0200E6AC; the EUR addresses are found by
looking them up in the USA vtables). Slot 0 is Init, 1 Update, 2 Dtor and
3 DeletingDtor (see docs/naming.md section 6). The class name comes from
an already named slot (`<Class>_Init`, `<Class>_Update`, `<Class>_Dtor`,
...) or from the constructor that stores the vtable (`<Class>_Ctor`).
An unnamed slot function is named `<Class>_<Slot>` only when it appears
in no other vtable (shared base implementations stay unnamed) and the
name is not taken; a vtable stored by several constructors (a base
class) gets no class from them. New names go to config/<ver>/names_<module>.txt.
"""
import collections
import glob
import os
import re
import sys

SLOTS = ("Init", "Update", "Dtor", "DeletingDtor")
UNNAMED = re.compile(r"^(ov\d+_)?func_[0-9a-f]{8}$")
BASE = {"usa": ("func_0200e66c", "func_0200e6ac")}


def parse(ver):
    """All `.word` runs as (address, [values]), and every function's literal pool refs."""
    runs = []
    refs = collections.defaultdict(set)   # address -> functions that load it
    funcs = {}                            # name -> module
    for f in sorted(glob.glob(f"asm/{ver}/*/*.s")):
        mod = f.split("/")[2]
        cur = None
        run, start = [], None
        addr = None                       # location counter, known from the last label on
        for ln in open(f).read().split("\n") + [""]:
            m = re.match(r"\s+(arm|thumb|non_word_aligned_thumb)_func_start (\w+)", ln)
            if m:
                cur = m.group(2)
                funcs[cur] = mod
            m = re.search(r"@ =0x([0-9a-f]{8})$", ln)
            if m and cur:
                refs[int(m.group(1), 16)].add(cur)
            lab = re.match(r"^\w+: @ 0x([0-9a-f]{8})", ln)
            w = re.match(r"\s+\.word (.*)$", ln)
            if w:
                vals = [v.strip() for v in w.group(1).split(",")]
                if not run:
                    start = addr
                run += vals
                if addr is not None:
                    addr += 4 * len(vals)
                continue
            if lab:
                addr = int(lab.group(1), 16)
                if run and start is None:  # the run began without a label (e.g. after padding)
                    start = addr - 4 * len(run)
                continue                   # a label does not end a run of words
            if run:
                runs.append((start, run))
            run, start = [], None
            d = re.match(r"\s+\.(asciz|ascii|byte|short|hword) (.*)$", ln)
            if d and addr is not None:
                if d.group(1) in ("asciz", "ascii"):
                    body = d.group(2).strip()[1:-1]
                    n = len(re.sub(r"\\(x[0-9a-fA-F]{2}|[0-7]{1,3}|.)", "?", body))
                    addr += n + (d.group(1) == "asciz")
                else:
                    n = len(d.group(2).split("@")[0].split(","))
                    addr += n * (1 if d.group(1) == "byte" else 2)
            elif ln.strip() and not ln.strip().startswith(("@", ".")):
                addr = None                # an instruction: wait for the next label
    return runs, refs, funcs


def main():
    ver = sys.argv[1]
    write = "--write" in sys.argv
    runs, refs, funcs = parse(ver)
    b4, b6 = BASE.get(ver, (None, None))
    if b4 is None:
        # find the base defaults through any vtable whose slots 0-3 are named like USA's
        cnt = collections.Counter()
        for _, r in runs:
            for i in range(len(r) - 7):
                if r[i + 2].endswith("_Dtor") and r[i + 3].endswith("_DeletingDtor"):
                    cnt[(r[i + 4], r[i + 6])] += 1
        b4, b6 = cnt.most_common(1)[0][0]
    vts = []
    for start, r in runs:
        for i in range(len(r) - 7):
            if r[i + 4] == b4 and r[i + 6] == b6:
                vts.append(((start + 4 * i) if start is not None else None, r[i:i + 8]))
    use = collections.Counter(w for _, v in vts for w in v[:4])
    taken = set(funcs)
    new = {}
    for addr, v in vts:
        cls = None
        for k, s in enumerate(SLOTS):
            m = re.match(rf"^(\w+?)_V?{s}$", v[k])
            if m:
                cls = m.group(1)
                break
        if cls is None:
            # a base-class vtable is also stored by every subclass constructor
            ctors = {m.group(1) for fn in refs.get(addr, ())
                     for m in [re.match(r"^(\w+?)_Ctor$", fn)] if m}
            if len(ctors) == 1:
                cls = ctors.pop()
        if cls is None or cls in ("Object", "ObjectBase"):
            continue
        for k, s in enumerate(SLOTS):
            fn = v[k]
            if not UNNAMED.match(fn) or use[fn] != 1:
                continue
            name = f"{cls}_{s}"
            if name in taken or fn in new:
                continue
            new[fn] = name
            taken.add(name)
    bymod = collections.defaultdict(list)
    for fn, name in sorted(new.items()):
        a = int(fn.rsplit("_", 1)[1], 16)
        bymod[funcs.get(fn, "arm9")].append((a, name))
    for mod, items in sorted(bymod.items()):
        print(f"{ver} {mod}: {len(items)} names")
        for a, n in items:
            print(f"  0x{a:08x} {n}")
        if write:
            with open(f"config/{ver}/names_{mod}.txt", "a") as out:
                out.write("# vtable slots (tools/vtnames.py): Init / Update / Dtor / DeletingDtor of the class\n")
                for a, n in items:
                    out.write(f"0x{a:08x} {n}\n")
    print(f"{ver}: {len(vts)} object vtables, {len(new)} new names")


if __name__ == "__main__":
    main()
