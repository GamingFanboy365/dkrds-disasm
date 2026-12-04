#!/usr/bin/env python3
"""Name the class-specific virtual methods of the object classes.

usage: tools/vtslots.py <ver> [--write | --check]

An object vtable (see tools/vtnames.py) is one block: the primary part
(Init, Update, Dtor, DeletingDtor, four base virtuals, GetSegments), the
part of the base at +0x48 (index 11: Draw thunk, GetSegments thunk) and
then the virtual methods the subclasses add. Those are reached through
the primary vtable pointer, so `ldr r1, [vtable, #0x5c]` calls index 23.

Every unnamed function in indices 4-7 and 15+ is named
`<Class>_Vfunc<offset>` with the vtable byte offset in hex (the number
seen at the call sites). A function that several vtables share goes to
the class the others derive from (the constructors give the hierarchy),
or failing that to the class whose destructors are nearest to it (the
methods of a class are contiguous). This-adjusting
thunks are left to tools/classnames.py.
"""
import collections
import glob
import re
import sys

import vtnames as V


def scan(ver):
    """Labelled addresses, and the functions that are this-adjusting thunks."""
    labels, thunks = set(), set()         # labels as (module, address): overlays share addresses
    for f in sorted(glob.glob(f"asm/{ver}/*/*.s")):
        mod = f.split("/")[2]
        L = open(f).read().split("\n")
        for i, ln in enumerate(L):
            m = re.match(r"^(\w+): @ 0x([0-9a-f]{8})", ln)
            if not m:
                continue
            labels.add((mod, int(m.group(2), 16)))
            body = [x.strip() for x in L[i + 1:i + 4]]
            if body[:1] == ["push {r2}"] and len(body) > 1 and body[1].startswith("ldr r2,"):
                thunks.add(m.group(1))
            if len(body) > 1 and re.match(r"(sub|add)s? r0, ", body[0]) and re.match(r"b \w+$", body[1]):
                thunks.add(m.group(1))
    return labels, thunks


def ancestry(ver, cls_of):
    """class -> all its base classes, from the constructors: a constructor calls its base's
    constructor, or (when that one is inlined) stores the base's vtable before its own."""
    parents = collections.defaultdict(set)
    byaddr = collections.defaultdict(set)
    for (mod, a), c in cls_of.items():
        byaddr[a].add(c)
    cls_of = {a: next(iter(c)) for a, c in byaddr.items() if len(c) == 1}
    ctor_at = collections.defaultdict(set)
    for fn, a in V.FADDR.items():
        m = re.match(r"^(\w+?)_Ctor\d?$", fn)
        if m:
            ctor_at[a].add(m.group(1))
    for f in sorted(glob.glob(f"asm/{ver}/*/*.s")):
        cur, ev = None, []

        def flush():
            m = re.match(r"^(\w+?)_Ctor\d?$", cur or "")
            own = [c for kind, c in ev if kind == "vt"]
            if m and own:
                c = own[-1]                 # the class is the one whose vtable is stored last
                for kind, x in ev:
                    if x != c:
                        parents[c].add(x)
        for ln in open(f):
            m = re.match(r"\s+(arm|thumb|non_word_aligned_thumb)_func_start (\w+)", ln)
            if m:
                flush()
                cur, ev = m.group(2), []
                continue
            m = re.match(r"\s+blx? (\w+?)_Ctor\d?$", ln)
            if m:
                ev.append(("bl", m.group(1)))
            m = re.match(r"\s+blx? sym_([0-9a-f]{8})$", ln)   # a call into an overlay
            if m and len(ctor_at[int(m.group(1), 16)]) == 1:
                ev.append(("bl", next(iter(ctor_at[int(m.group(1), 16)]))))
            m = re.search(r"ldr r\d, .*@ =0x([0-9a-f]{8})$", ln)
            if m and int(m.group(1), 16) in cls_of:
                ev.append(("vt", cls_of[int(m.group(1), 16)]))
        flush()
    anc = {}

    def close(c, seen=()):
        if c not in anc:
            anc[c] = set()
            for p in parents.get(c, ()):
                if p not in seen:
                    anc[c] |= {p} | close(p, seen + (c,))
        return anc[c]
    for c in list(parents):
        close(c)
    return anc


def main():
    ver = sys.argv[1]
    write = "--write" in sys.argv
    check = "--check" in sys.argv           # recompute the existing Vfunc names and list the changes
    runs, refs, funcs, calls = V.parse(ver)
    labels, thunks = scan(ver)
    V.base_defaults(ver, runs)
    full = {}                               # (module, vtable address) -> all its words
    for (start, r), mod in zip(runs, V.RUNMOD):
        if start is None:
            continue
        starts = {a for a, _ in V.object_vtables(ver, [(start, r)])}
        for i in range(len(r) - 7):
            a = start + 4 * i
            if a not in starts:
                continue
            n = 13
            while i + n < len(r):
                at = a + 4 * n
                w = r[i + n]
                if (mod, at) in labels or at in starts or not (w in funcs or w == "0x00000000"):
                    break
                n += 1
            full[mod, a] = r[i:i + n]
    cls_of = {}
    for a, v in full.items():
        m = re.match(r"^(\w+?)_V?Dtor$", v[2])
        if m and V.FADDR.get(v[2]) and m.group(1) not in ("Object", "ObjectBase"):
            cls_of[a] = m.group(1)
    where = collections.defaultdict(list)   # function -> [(vtable, index)]
    for a, v in full.items():
        for k, w in enumerate(v):
            redo = check and re.search(r"_Vfunc[0-9A-F]+$", w)
            if (4 <= k < 8 or k >= 15) and (V.UNNAMED.match(w) or redo) and w not in thunks:
                where[w].append((a, k))
    anc = ancestry(ver, cls_of)
    taken = {f for f in funcs if not (check and re.search(r"_Vfunc[0-9A-F]+$", f))}
    new = {}
    for fn, uses in sorted(where.items()):
        fa = V.FADDR.get(fn)
        if any(a not in cls_of for a, _ in uses):
            continue                        # also in a vtable of an unnamed class: wait
        cands = {cls_of[a] for a, _ in uses}
        top = [c for c in cands if all(c == o or c in anc.get(o, ()) for o in cands)]
        if top:
            pool = [(a, k) for a, k in uses if cls_of[a] == top[0]]
        else:
            # siblings share it: one of them, or a common base whose own slot holds something else
            pool = [(a, k) for a, k in uses if funcs.get(full[a][2]) == funcs.get(fn)]
            common = set.intersection(*(set(anc.get(c, ())) for c in cands))
            kmin = min(k for _, k in uses)
            pool += [(a, kmin) for a, c in cls_of.items()
                     if c in common and funcs.get(full[a][2]) == funcs.get(fn)]
        best = None
        for a, k in pool:
            v = full[a]
            d = min(abs(fa - V.FADDR[v[2]]), abs(fa - V.FADDR[v[3]]))
            if best is None or (d, k) < best[:2]:
                best = (d, k, cls_of[a])
        if best is None:
            continue
        name = f"{best[2]}_Vfunc{best[1] * 4:02X}"
        if name in taken and best[2] not in cands:
            name += "B"                     # the base's own slot holds another function
        if name in taken:
            continue
        taken.add(name)
        new[fn] = name
    if check:
        bad = [(fn, name) for fn, name in sorted(new.items()) if fn != name]
        for fn, name in bad:
            print(f"  0x{V.FADDR[fn]:08x} {fn} -> {name}")
        print(f"{ver}: {len(new)} names recomputed, {len(bad)} differ")
        return
    bymod = collections.defaultdict(list)
    for fn, name in sorted(new.items()):
        bymod[funcs[fn]].append((V.FADDR[fn], name))
    for mod, items in sorted(bymod.items()):
        print(f"{ver} {mod}: {len(items)} names")
        for a, n in sorted(items):
            print(f"  0x{a:08x} {n}")
        if write:
            with open(f"config/{ver}/names_{mod}.txt", "a") as out:
                out.write("# class-specific virtual methods (tools/vtslots.py): Vfunc<vtable offset>\n")
                for a, n in sorted(items):
                    out.write(f"0x{a:08x} {n}\n")
                out.write("#\n")
    print(f"{ver}: {len(full)} object vtables, {len(new)} new names")


if __name__ == "__main__":
    sys.path.insert(0, "tools")
    main()
