#!/usr/bin/env python3
"""Name thunks and state handlers after the class that uses them.

usage: tools/classnames.py <ver> [--write]

Two structural rules, applied until nothing changes:

- A this-adjusting thunk (`push {r2}; ldr r2, =delta; adds r0, r2, r0; ...;
  ldr r2, =target; push {r2}; ...; pop {pc}`) whose target has a name is
  named `thunk_<target>`.
- An unnamed function that is never called directly but whose address is
  taken -- in the literal pool of a function, or as the function half of an
  8-byte member-function pointer `{function, 0}` in a table that a function
  loads -- is a handler of the class of the functions that take it, when
  they all belong to one class and sit within 0x4000 bytes of it in the same
  module, and the class has a constructor, destructor, Init or Update. It is named `<Class>_State<N>` when one of them calls a
  `*_SetState*` function, `<Class>_Callback<N>` otherwise (N counts up in
  address order per class). A member-function-pointer entry whose takers are
  all unnamed takes the class of the named methods around it instead, when
  the nearest one before and the nearest one after belong to the same class.

The class of a function is its name up to the last underscore
(`RaceScene_Update` -> `RaceScene`). New names go to
config/<ver>/names_<module>.txt.
"""
import collections
import glob
import re
import sys

UNNAMED = re.compile(r"^(ov\d+_)?func_[0-9a-f]{8}$")
NOCLASS = {"thunk", "sym", "Object", "ObjectBase", "ObjectManager", "SceneBase", "Scene", "Game"}


def cls_of(name):
    if UNNAMED.match(name) or "_" not in name or name.startswith(("thunk_", "sym_", "_")):
        return None
    c = name.rsplit("_", 1)[0]
    return None if c in NOCLASS or c.isupper() else c


def parse(ver):
    funcs = {}      # name -> dict(mod, addr, calls, ptrs, lits, body)
    tables = {}     # (mod, addr) -> [words]
    for f in sorted(glob.glob(f"asm/{ver}/*/*.s")):
        mod = f.split("/")[2]
        cur = None
        lab = None
        labname = None
        for ln in open(f):
            m = re.match(r"\s+(?:arm|thumb|non_word_aligned_thumb)_func_start (\w+)", ln)
            if m:
                cur = None
                continue
            m = re.match(r"^(\w+): @ 0x([0-9a-f]{8})", ln)
            if m:
                a = int(m.group(2), 16)
                if "data_" in m.group(1) and not re.match(r"^(ov\d+_)?data_", m.group(1)) is None:
                    lab = a
                    labname = m.group(1)
                    tables[(mod, lab)] = []
                    continue
                cur = m.group(1)
                funcs[cur] = dict(mod=mod, addr=a, calls=set(), ptrs=set(), lits=set(), body=[], refs=set())
                lab = None
                continue
            s = ln.strip()
            if not s or s.startswith("@"):
                continue
            w = re.match(r"\.word (.*)$", s)
            if w:
                vals = [v.strip() for v in w.group(1).split("@")[0].split(",")]
                if lab is not None:
                    tables[(mod, lab)].extend(vals)
                    # only the function's own literal pool, not the data that follows the code
                    if cur and labname in funcs[cur]["refs"]:
                        funcs[cur]["ptrs"].update(v for v in vals if not v.startswith("0x"))
                continue
            if s.startswith("."):
                if not s.startswith(".L"):
                    lab_keep = lab
                    lab = lab_keep if s.startswith((".byte", ".short")) and False else lab
                continue
            if cur is None:
                continue
            fn = funcs[cur]
            fn["body"].append(s)
            fn["refs"].update(re.findall(r"\b((?:ov\d+_)?data_[0-9a-f]{8})\b", s))
            m = re.match(r"(?:bl|blx|b) (\w+)$", s)
            if m:
                fn["calls"].add(m.group(1))
            m = re.search(r"@ =0x([0-9a-f]{8})$", s)
            if m:
                fn["lits"].add(int(m.group(1), 16))
    return funcs, tables


THUNK = ["push {r2}", None, "adds r0, r2, r0", "pop {r2}", "mov ip, r2", None, "push {r2}", "mov r2, ip", "pop {pc}"]


def main():
    ver = sys.argv[1]
    write = "--write" in sys.argv
    funcs, tables = parse(ver)
    called = set()
    for fn in funcs.values():
        called |= fn["calls"]
    name = {n: n for n in funcs}             # current name per original name
    new = {}

    def cur(n):
        return new.get(n, n)

    # thunks (several classes can share a target: later ones get _2, _3, ...)
    used = set(funcs)
    for n, fn in sorted(funcs.items(), key=lambda kv: (kv[1]["mod"], kv[1]["addr"])):
        b = fn["body"]
        if not UNNAMED.match(n) or len(b) != len(THUNK):
            continue
        if any(t is not None and t != x for t, x in zip(THUNK, b)):
            continue
        tgt = [p for p in fn["ptrs"] if p in funcs]
        if len(tgt) == 1 and not UNNAMED.match(cur(tgt[0])):
            base = nn = "thunk_" + cur(tgt[0])
            i = 2
            while nn in used:
                nn = f"{base}_{i}"
                i += 1
            new[n] = nn
            used.add(nn)
    # address-taken handlers
    takers = collections.defaultdict(set)    # function -> functions that take its address
    near = collections.defaultdict(set)
    in_pmf = set()                           # functions held in a member-function-pointer table
    order = collections.defaultdict(list)    # module -> [(addr, name)] in address order
    for n, fn in funcs.items():
        order[fn["mod"]].append((fn["addr"], n))
    for v in order.values():
        v.sort()
    index = {n: (fn["mod"], i) for mod, v in order.items() for i, (_, n) in enumerate(v) for fn in [funcs[n]]}

    def enclosing(g):
        """Class of the nearest named methods on both sides of g, when they agree."""
        mod, i = index[g]
        v = order[mod]
        found = []
        for step in (-1, 1):
            j = i + step
            c = None
            while 0 <= j < len(v) and abs(v[j][0] - funcs[g]["addr"]) <= 0x4000:
                nm = cur(v[j][1])
                if not UNNAMED.match(nm) and not nm.startswith("thunk_"):
                    c = cls_of(nm)
                    break
                j += step
            found.append(c)
        return found[0] if found[0] and found[0] == found[1] else None

    by_mod_tabs = collections.defaultdict(list)
    for (mod, a), vals in tables.items():
        by_mod_tabs[mod].append((a, vals))
    for n, fn in funcs.items():
        for p in fn["ptrs"]:
            if p in funcs and p != n:
                takers[p].add(n)
        for a, vals in by_mod_tabs[fn["mod"]]:
            exact = any(a <= lit < a + 4 * len(vals) for lit in fn["lits"])
            if exact or any(lit <= a < lit + 0x80 for lit in fn["lits"]):
                for k in range(0, len(vals) - 1, 2):
                    if vals[k] in funcs and vals[k + 1] == "0x00000000":
                        (takers if exact else near)[vals[k]].add(n)
                        in_pmf.add(vals[k])
    # a table reached through a nearby base address only counts when nothing loads it directly
    for g, ts in near.items():
        if g not in takers:
            takers[g] = ts
    # only classes with a constructor, destructor or Init/Update method count
    real = set()
    for n in funcs:
        if n.rsplit("_", 1)[-1] in ("Ctor", "Dtor", "DeletingDtor", "Init", "Update", "Create", "Start", "Enter"):
            real.add(n.rsplit("_", 1)[0])
    changed = True
    kind = {}
    cls_new = {}
    while changed:
        changed = False
        for g, ts in takers.items():
            if not UNNAMED.match(g) or g in new or g in cls_new or g in called:
                continue
            gm, ga = funcs[g]["mod"], funcs[g]["addr"]
            cl = set()
            ok = True
            for t in ts:
                c = cls_new.get(t) or cls_of(cur(t))
                if funcs[t]["mod"] != gm or abs(funcs[t]["addr"] - ga) > 0x4000:
                    ok = False
                if c:
                    cl.add(c)
                elif not UNNAMED.match(cur(t)):
                    ok = False
            if ok and not cl and g in in_pmf and enclosing(g):
                cl.add(enclosing(g))
            if not ok or len(cl) != 1 or any(cur(t).endswith("_StaticInit") for t in ts):
                continue
            c = cl.pop()
            if c not in real:
                continue
            st = any(any("SetState" in x or "SetPageHandlers" in x for x in funcs[t]["calls"]) for t in ts)
            cls_new[g] = c
            kind[g] = "State" if st else "Callback"
            changed = True
    taken = set(funcs) | set(new.values())
    per = collections.defaultdict(list)
    for g, c in cls_new.items():
        per[(c, kind[g])].append((funcs[g]["addr"], g))
    for (c, k), items in sorted(per.items()):
        i = 1
        for _, g in sorted(items):
            while f"{c}_{k}{i}" in taken:
                i += 1
            new[g] = f"{c}_{k}{i}"
            taken.add(new[g])
    bymod = collections.defaultdict(list)
    for g, nn in new.items():
        bymod[funcs[g]["mod"]].append((funcs[g]["addr"], nn))
    for mod, items in sorted(bymod.items()):
        print(f"{ver} {mod}: {len(items)} names")
        if "-v" in sys.argv:
            for a, nn in sorted(items):
                print(f"  0x{a:08x} {nn}")
        if write:
            with open(f"config/{ver}/names_{mod}.txt", "a") as out:
                out.write("# thunks and address-taken handlers (tools/classnames.py)\n")
                for a, nn in sorted(items):
                    out.write(f"0x{a:08x} {nn}\n")
                out.write("#\n")
    print(f"{ver}: {len(new)} new names")


if __name__ == "__main__":
    main()
