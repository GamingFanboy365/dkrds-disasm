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
class) gets no class from them. A vtable stored by one unnamed constructor
that only subclass constructors call is a base class: it is named
`<first subclass>Base`; so is an unnamed-destructor vtable stored by
several subclass constructors (inlined base constructor). A class also takes a shared Init/Update when every
other vtable holding it is stored by a subclass constructor (one that
calls this class's constructor, directly or through other constructors). New names go to config/<ver>/names_<module>.txt.
"""
import collections
import glob
import os
import re
import sys

SLOTS = ("Init", "Update", "Dtor", "DeletingDtor")
UNNAMED = re.compile(r"^(ov\d+_)?func_[0-9a-f]{8}$")
BASE = {}                                 # version -> the base defaults of slots 4-7
FADDR = {}                                # function name -> address (filled by parse)
RUNMOD = []                               # module of each `.word` run (filled by parse)


def parse(ver):
    """All `.word` runs as (address, [values]), and every function's literal pool refs."""
    runs = []
    refs = collections.defaultdict(set)   # address -> functions that load it
    funcs = {}                            # name -> module
    calls = collections.defaultdict(set)  # function -> callers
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
            m = re.match(r"\s+blx? (\w+)$", ln)
            if m and cur:
                calls[m.group(1)].add(cur)
            lab = re.match(r"^(\w+): @ 0x([0-9a-f]{8})", ln)
            if lab and lab.group(1) == cur:
                FADDR[cur] = int(lab.group(2), 16)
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
                addr = int(lab.group(2), 16)
                if run and start is None:  # the run began without a label (e.g. after padding)
                    start = addr - 4 * len(run)
                continue                   # a label does not end a run of words
            if run:
                runs.append((start, run))
                RUNMOD.append(mod)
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
    return runs, refs, funcs, calls


def base_defaults(ver, runs):
    """The base class's implementations of slots 4-7 (the same in every plain object vtable)."""
    if ver not in BASE:
        # the most common tuple among the vtables whose destructor slots are named
        cnt = collections.Counter()
        for _, r in runs:
            for i in range(len(r) - 7):
                if r[i + 2].endswith("_Dtor") and r[i + 3].endswith("_DeletingDtor"):
                    cnt[tuple(r[i + 4:i + 8])] += 1
        BASE[ver] = cnt.most_common(1)[0][0]
    return BASE[ver]


def object_vtables(ver, runs):
    """(address, first 8 slots) of every object vtable: slots 4-7 hold the base class's
    defaults; a class may override some of them (the racers keep only slot 6)."""
    base = base_defaults(ver, runs)
    vts = []
    for start, r in runs:
        for i in range(len(r) - 7):
            n = sum(r[i + 4 + k] == base[k] for k in range(4))
            if n >= 2 and not (r[i + 4] == base[0] and r[i + 6] == base[2]):
                # (two matches may be the tail of one vtable and the head of the next)
                n = 1 if r[i + 5] == base[0] or r[i + 7] == base[2] or r[i + 4] == base[2] else n
            if n == 1:
                # the rest must look right: the destructor pair (two functions close together),
                # a GetSegments function and the empty header of the +0x48 part
                d, dd = FADDR.get(r[i + 2]), FADDR.get(r[i + 3])
                n = 2 if d and dd and 0 < dd - d <= 0x400 and len(r) > i + 10 and \
                    r[i + 8] in FADDR and r[i + 9] == r[i + 10] == "0x00000000" else 0
            if n >= 2:
                vts.append(((start + 4 * i) if start is not None else None, r[i:i + 8]))
    return vts


def main():
    ver = sys.argv[1]
    write = "--write" in sys.argv
    runs, refs, funcs, calls = parse(ver)
    vts = object_vtables(ver, runs)
    use = collections.Counter(w for _, v in vts for w in v[:4])
    taken = set(funcs)
    new = {}
    for addr, v in vts:
        cls = None
        for k, s in enumerate(SLOTS):
            m = re.match(rf"^(\w+?)_V?{s}$", v[k])
            if m and not (k < 2 and UNNAMED.match(v[2])):
                cls = m.group(1)            # (Init/Update alone may be inherited names)
                break
        if cls is None:
            # a base-class vtable is also stored by every subclass constructor
            ctors = {m.group(1) for fn in refs.get(addr, ())
                     for m in [re.match(r"^(\w+?)_Ctor\d?$", fn)] if m}
            if len(ctors) == 1:
                cls = ctors.pop()
        base = False
        if cls is None and addr is not None:
            # a base class: its own (unnamed) constructor stores the vtable and is called
            # only by subclass constructors; it is named after the first of them
            cand = {}
            for fn in refs.get(addr, ()):
                if UNNAMED.match(new.get(fn, fn)) and fn not in v[:4] and calls.get(fn):
                    sub = {m.group(1) for c in calls[fn] for m in [re.match(r"^(\w+?)_Ctor$", new.get(c, c))] if m}
                    if len(sub) == len(calls[fn]):
                        cand[fn] = sub
            if len(cand) == 1:
                (ctor, sub), = cand.items()
                cls = min(sub) + "Base"
                if f"{cls}_Ctor" in taken:
                    cls = None
                else:
                    base = True
                    new[ctor] = f"{cls}_Ctor"
                    taken.add(new[ctor])
                    rest = [fn for fn in refs[addr] if UNNAMED.match(fn) and fn not in v[:4] and fn != ctor]
                    if len(rest) == 1:      # the non-virtual destructor the subclasses call
                        new[rest[0]] = f"{cls}_DtorBase"
                        taken.add(new[rest[0]])
        if cls is None and addr is not None and UNNAMED.match(v[2]):
            # a base class whose constructor is inlined into several subclass constructors
            ctors = {m.group(1) for fn in refs.get(addr, ())
                     for m in [re.match(r"^(\w+?)_Ctor\d?$", new.get(fn, fn))] if m}
            if len(ctors) >= 2 and f"{min(ctors)}Base_Dtor" not in taken:
                cls = min(ctors) + "Base"
                rest = [fn for fn in refs[addr] if UNNAMED.match(new.get(fn, fn)) and fn not in v[:4]]
                if len(rest) == 1:
                    new[rest[0]] = f"{cls}_DtorBase"
                    taken.add(new[rest[0]])
        if cls is None or cls in ("Object", "ObjectBase"):
            continue
        # the class's constructor and everything that (transitively) calls it: its subclasses
        ctor = next((f for f in list(funcs) + list(new) if new.get(f, f) == f"{cls}_Ctor"), None)
        below = set(refs.get(addr, ())) if addr is not None else set()   # inlined base constructors
        todo = ([ctor] if ctor else []) + list(below)
        while todo:
            f = todo.pop()
            for c in calls.get(f, ()):
                if c not in below:
                    below.add(c)
                    todo.append(c)
        for k, s in enumerate(SLOTS):
            fn = v[k]
            if not UNNAMED.match(fn):
                continue
            if use[fn] != 1:
                # shared: this class defines it if every other vtable holding it is a subclass's
                others = [a2 for a2, v2 in vts if a2 != addr and fn in v2[:4]]
                if k >= 2 or not below or None in others or \
                   not all(refs.get(a2, set()) & below and
                           {f for f in refs[a2] if new.get(f, f).endswith("_Ctor")} <= below for a2 in others):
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
