#!/usr/bin/env python3
"""Name functions from reference objects or sources of a different build.

usage: tools/orderalign.py <ver> <module> <ref.o|ref.c ...> [--write] [--verbose]

tools/sigmatch.py needs byte-identical code. When the reference library was
compiled as ARM and the game's copy as Thumb (or with other options), the
bytes differ but the structure does not: each reference object keeps its
functions in source order, and the game links each object as a unit
(usually in reverse order). This tool

1. anchors functions by the string literals they load (a reference
   function and one of ours with the same non-empty set of strings,
   unique on both sides) and by names that already agree;
2. pairs the functions between two anchors of one object by position
   (equal counts and compatible sizes), or by a dynamic-programming
   alignment when the counts differ, keeping only forced pairs;
3. grows runs outward from anchors while calls keep agreeing;
4. names unnamed callees from the calls of matched pairs.

A .c reference contributes names, calls (in execution order) and strings
only. External callees (SDK and other libraries) are named too. See
docs/naming.md section 8. Only names are written.
"""
import collections
import glob
import os
import re
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402

READELF = "arm-none-eabi-readelf"
PLACEHOLDER = re.compile(r"^\$|^\.|^(sub|func|FUN)_[0-9A-Fa-f]{6,8}$|_[0-9A-Fa-f]{7,8}$|^(MOD|ov)\d+_|\$\d+$")
UNNAMED = re.compile(r"^(ov\d+_|arm7_)?func_[0-9a-f]{8}$")


def run(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


def cstr(b, o):
    if o < 0 or o >= len(b):
        return None
    e = b.find(b"\0", o)
    if e < 0:
        return None
    s = b[o:e]
    if not s or any(c < 0x20 and c not in (9, 10, 13) for c in s):
        return None
    try:
        return s.decode("latin-1")
    except Exception:
        return None


def ref_object(path):
    """[(name, size, callees, strings)] in section order."""
    data = open(path, "rb").read()
    secs = {}
    for ln in run(READELF, "-SW", path).splitlines():
        m = re.match(r"\s*\[\s*(\d+)\]\s+(\S+)\s+(\S+)\s+[0-9a-f]+\s+([0-9a-f]+)\s+([0-9a-f]+)", ln)
        if m:
            secs[int(m.group(1))] = (m.group(2), m.group(3), int(m.group(4), 16), int(m.group(5), 16))
    syms = []
    for ln in run(READELF, "-sW", path).splitlines():
        p = ln.split()
        if len(p) >= 7 and p[0].endswith(":") and p[0][:-1].isdigit():
            sec = int(p[6]) if p[6].isdigit() else None
            syms.append((int(p[0][:-1]), int(p[1], 16), int(p[2], 0), p[3], p[4], sec, p[7] if len(p) > 7 else ""))
    byidx = {s[0]: s for s in syms}
    funcs = {}   # sec -> (name, size)
    for idx, val, size, typ, bind, sec, name in syms:
        if typ == "FUNC" and sec is not None and not name.startswith("$"):
            funcs[sec] = (name, size or secs.get(sec, (0, 0, 0, 0))[3])
    # relocations per section
    rel = collections.defaultdict(list)
    cur = None
    for ln in run(READELF, "-rW", path).splitlines():
        m = re.match(r"Relocation section '(\S+)' at offset 0x([0-9a-f]+)", ln)
        if m:
            cur = None
            # map '.rel<name>' to the section it applies to: the one just before it
            for k, (n, t, off, sz) in secs.items():
                if int(m.group(2), 16) == off and t in ("REL", "RELA"):
                    cur = k - 1
            continue
        p = ln.split()
        if cur is not None and len(p) >= 5 and re.match(r"^[0-9a-f]{8}$", p[0]):
            info = int(p[1], 16)
            rel[cur].append((int(p[0], 16), p[2], info >> 8))
    out = []
    for sec in sorted(funcs):
        name, size = funcs[sec]
        callees, strings = [], set()
        soff = secs[sec][2]
        for off, typ, symi in rel.get(sec, ()):
            s = byidx.get(symi)
            if not s:
                continue
            _, val, _, styp, _, ssec, sname = s
            if typ in ("R_ARM_PC24", "R_ARM_CALL", "R_ARM_JUMP24", "R_ARM_THM_CALL", "R_ARM_THM_PC22"):
                if sname and not sname.startswith("$"):
                    callees.append(sname)
            elif typ == "R_ARM_ABS32":
                if styp == "FUNC" and sname and not sname.startswith("$"):
                    callees.append(sname)
                    continue
                if ssec in secs and secs[ssec][1] == "PROGBITS" and not secs[ssec][0].startswith(".debug"):
                    add = struct.unpack_from("<I", data, soff + off)[0] if soff + off + 4 <= len(data) else 0
                    st = cstr(data, secs[ssec][2] + val + add)
                    if st and len(st) >= 2:
                        strings.add(st)
        out.append((name, size, callees, frozenset(strings)))
    return out


C_KEYWORDS = {"if", "for", "while", "switch", "return", "sizeof", "else", "do", "case"}


def call_order(body):
    """Calls in a function body in the order they execute: arguments are
    evaluated first, so a call happens at its closing parenthesis."""
    body = re.sub(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'', '""', body)
    out = []
    for m in re.finditer(r"\b([A-Za-z_]\w*)\s*\(", body):
        depth, j = 1, m.end()
        while j < len(body) and depth:
            depth += {"(": 1, ")": -1}.get(body[j], 0)
            j += 1
        out.append((j, m.group(1)))
    return sorted(out)


# what the game's build defines (final ROM, CodeWarrior); the processor
# side is added per module
DEFINES = {"SDK_CW": 1, "SDK_FINALROM": 1, "SDK_TS": 1, "SDK_TS_VERSION": 200,
           "SDK_NITRO": 1, "TRUE": 1, "FALSE": 0, "NULL": 0}


def preprocess(src, defines):
    """Keep the lines of the #if branches the build takes. Conditions use
    `defines`, plus simple #defines met on the way; unknown names are 0,
    as in C. Includes are not followed."""
    d = dict(defines)
    out, stack = [], []          # stack: (taking, taken_any, parent_taking)

    def ev(expr):
        expr = re.sub(r"defined\s*\(?\s*(\w+)\s*\)?", lambda m: "1" if m.group(1) in d else "0", expr)
        expr = re.sub(r"\b([A-Za-z_]\w*)\b", lambda m: str(int(d.get(m.group(1), 0))
                      if isinstance(d.get(m.group(1), 0), (int, float)) else 0), expr)
        expr = re.sub(r"(\d+)[uUlL]+\b", r"\1", expr)
        expr = expr.replace("&&", " and ").replace("||", " or ").replace("!=", " __ne__ ")
        expr = re.sub(r"!(?!=)", " not ", expr).replace(" __ne__ ", "!=")
        try:
            return bool(eval(expr, {"__builtins__": {}}))
        except Exception:
            return False
    taking = True
    for ln in src.replace("\\\n", " ").split("\n"):
        m = re.match(r"\s*#\s*(\w+)\s*(.*)", ln)
        if not m:
            out.append(ln if taking else "")
            continue
        k, rest = m.group(1), re.sub(r"/[*/].*", "", m.group(2)).strip()
        if k in ("if", "ifdef", "ifndef"):
            c = ev(rest) if k == "if" else (rest.split()[0] in d if rest else False) ^ (k == "ifndef")
            stack.append((taking, c))
            taking = taking and c
        elif k == "elif" and stack:
            parent, done = stack[-1]
            c = not done and ev(rest)
            stack[-1] = (parent, done or c)
            taking = parent and c
        elif k == "else" and stack:
            parent, done = stack[-1]
            taking = parent and not done
            stack[-1] = (parent, True)
        elif k == "endif" and stack:
            taking = stack.pop()[0]
        elif k == "define" and taking:
            dm = re.match(r"(\w+)(?:\s+(\d+))?\s*$", rest)
            if dm:
                d[dm.group(1)] = int(dm.group(2) or 1)
        elif k == "undef" and taking:
            d.pop(rest.split()[0] if rest else "", None)
        out.append("")
    return "\n".join(out)


def ref_source(path, defines=None):
    """[(name, None, callees, strings)] for the functions of a C file, in
    order. Only the function names, the identifiers called and the string
    literals are read; sizes are unknown."""
    src = open(path, encoding="latin-1").read()
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.S)
    src = re.sub(r"//[^\n]*", " ", src)
    src = preprocess(src, defines if defines is not None else dict(DEFINES, SDK_ARM9=1))
    out, depth, i, start, name = [], 0, 0, 0, None
    while i < len(src):
        c = src[i]
        if c in "\"'":
            j = i + 1
            while j < len(src) and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            i = j + 1
            continue
        if c == "{":
            if depth == 0:
                m = re.search(r"(\w+)\s*\([^;{}]*\)\s*$", src[max(0, i - 600):i])
                name = m.group(1) if m and m.group(1) not in C_KEYWORDS else None
                start = i
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0 and name:
                body = src[start:i]
                calls = [x for _, x in call_order(body) if x not in C_KEYWORDS]
                strs = {bytes(x, "latin-1").decode("unicode_escape", "ignore")
                        for x in re.findall(r'"((?:[^"\\]|\\.)*)"', body)}
                out.append((name, None, calls, frozenset(x for x in strs if len(x) >= 2)))
                name = None
        i += 1
    return out


def our_module(ver, modname):
    """Ordered [(addr, name, size, callees, strings)] for one module."""
    syms = []
    for ln in open(f"config/{ver}/symbols_{modname}.txt"):
        n, a, k = ln.split()
        syms.append((int(a, 16), n))
    syms.sort()
    strs = collections.defaultdict(set)
    out = run(sys.executable, "tools/func_strings.py", ver)
    for ln in out.splitlines():
        p = ln.split(" ", 2)
        if len(p) == 3 and p[0] == modname:
            for s in re.findall(r"'((?:[^'\\]|\\.)*)'|\"((?:[^\"\\]|\\.)*)\"", p[2]):
                v = s[0] or s[1]
                v = v.encode().decode("unicode_escape", "ignore") if "\\" in v else v
                if len(v) >= 2:
                    strs[p[1].rstrip(":")].add(v)
    calls = collections.defaultdict(list)
    ptrs = collections.defaultdict(list)    # function addresses loaded as literals
    byaddr = {a: n for a, n in syms}
    for f in sorted(glob.glob(f"asm/{ver}/{modname}/*.s")):
        cur = None
        for ln in open(f):
            m = re.match(r"\s+(arm|thumb|non_word_aligned_thumb)_func_start (\w+)", ln)
            if m:
                cur = m.group(2)
                continue
            m = re.match(r"\s+(bl|blx)\s+(\w+)$", ln)
            if m and cur and not re.match(r"^r\d+$|^lr$", m.group(2)):
                # a call through a veneer is a call to its target
                calls[cur].append(re.sub(r"_veneer$", "", m.group(2)))
                continue
            m = re.search(r"\bldr r\d+, \S+ @ =0x([0-9a-f]{8})$", ln)
            if m and cur:
                v = int(m.group(1), 16)
                n = byaddr.get(v) or (byaddr.get(v - 1) if v & 1 else None)
                if n:
                    ptrs[cur].append(n)
    # the reference lists pointer relocations of the literal pool after the
    # calls of the code, so do the same
    for k, v in ptrs.items():
        calls[k] = calls[k] + v
    res = []
    for i, (a, n) in enumerate(syms):
        size = (syms[i + 1][0] - a) if i + 1 < len(syms) else 0
        # veneers are linker stubs, not functions of any object
        if not n.endswith("_veneer"):
            res.append((a, n, size, calls.get(n, []), frozenset(strs.get(n, ()))))
    return res


def lcs(a, b):
    """Length of the longest common subsequence of two call lists."""
    m = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            m[i][j] = m[i + 1][j + 1] + 1 if a[i] == b[j] else max(m[i + 1][j], m[i][j + 1])
    return m[0][0]


def similar_calls(oc, rc):
    """Call lists of different length (inlining) whose named calls agree:
    a common subsequence of at least 2, covering 60% of our named calls,
    and no named call of ours missing from the reference."""
    named = [c for c in oc if not UNNAMED.match(c)]
    if len(named) < 2 or any(c not in rc for c in named):
        return False
    m = [[0] * (len(rc) + 1) for _ in range(len(named) + 1)]
    for i in range(len(named) - 1, -1, -1):
        for j in range(len(rc) - 1, -1, -1):
            m[i][j] = m[i + 1][j + 1] + 1 if named[i] == rc[j] else max(m[i + 1][j], m[i][j + 1])
    return m[0][0] >= 2 and m[0][0] >= 0.6 * len(named)


def shape(calls):
    """Callee list as first-occurrence indices: [a, b, a] -> (0, 1, 0)."""
    seen = {}
    return tuple(seen.setdefault(c, len(seen)) for c in calls)


def gap_align(fs, rs, ours, score):
    """Pairs of our functions fs and reference rs that every optimal
    monotone alignment contains (and whose calls agree)."""
    n, m = len(fs), len(rs)
    sc = [[score(ours[fs[a]], rs[b]) for b in range(m)] for a in range(n)]

    def opt(ban=None):
        best = [[0] * (m + 1) for _ in range(n + 1)]
        for a in range(n - 1, -1, -1):
            for b in range(m - 1, -1, -1):
                v = max(best[a + 1][b], best[a][b + 1])
                if sc[a][b] is not None and (a, b) != ban:
                    v = max(v, best[a + 1][b + 1] + sc[a][b])
                best[a][b] = v
        return best
    best = opt()
    total = best[0][0]
    pairs, a, b = [], 0, 0
    while a < n and b < m:
        if sc[a][b] is not None and best[a + 1][b + 1] + sc[a][b] == best[a][b]:
            pairs.append((a, b))
            a, b = a + 1, b + 1
        elif best[a + 1][b] == best[a][b]:
            a += 1
        else:
            b += 1
    return [(fs[a], rs[b]) for a, b in pairs
            if sc[a][b] >= 2 and opt((a, b))[0][0] < total]


def main():
    args = sys.argv[1:]
    write = "--write" in args
    verbose = "--verbose" in args
    args = [a for a in args if not a.startswith("--")]
    ver, modname, objs = args[0], args[1], args[2:]
    ours = our_module(ver, modname)
    pos = {f[1]: i for i, f in enumerate(ours)}
    refs = []    # (obj, idx, name, size, callees, strings)
    for o in objs:
        cpu = dict(DEFINES, **({"SDK_ARM7": 1} if modname == "arm7" else {"SDK_ARM9": 1}))
        for k, (n, sz, ca, st) in enumerate(ref_source(o, cpu) if o.endswith(".c") else ref_object(o)):
            refs.append((o, k, n, sz, ca, st))
    if any(o.endswith(".c") for o in objs):
        known = {r[2] for r in refs}
        for f in glob.glob(f"config/{ver}/symbols_*.txt"):
            known |= {ln.split()[0] for ln in open(f) if ln.strip() and not UNNAMED.match(ln.split()[0])}
        refs = [(o, k, n, sz, [c for c in ca if c in known] if o.endswith(".c") else ca, st)
                for o, k, n, sz, ca, st in refs]
    rawdup = {n for n, c in collections.Counter(r[2] for r in refs).items() if c > 1}
    refnames = collections.Counter(r[2] for r in refs)
    # the same static name in several objects (char_from_long in md5.o and
    # sha1.o): prefix it with the object name
    refs = [(o, k, n if refnames[n] == 1 or not n or PLACEHOLDER.search(n)
             else f"{os.path.splitext(os.path.basename(o))[0]}_{n}", sz, ca, st)
            for o, k, n, sz, ca, st in refs]
    refnames = collections.Counter(r[2] for r in refs)
    # 1. string anchors
    bystr_ref = collections.defaultdict(list)
    for r in refs:
        if r[5]:
            bystr_ref[r[5]].append(r)
    bystr_our = collections.defaultdict(list)
    for f in ours:
        if f[4]:
            bystr_our[f[4]].append(f)
    match = {}   # our index -> ref
    for s, rl in bystr_ref.items():
        ol = bystr_our.get(s, [])
        if len(rl) == 1 and len(ol) == 1:
            match[pos[ol[0][1]]] = rl[0]
    # 2. name anchors
    refbyname = {r[2]: r for r in refs if refnames[r[2]] == 1}
    for i, f in enumerate(ours):
        if f[1] in refbyname:
            match[i] = refbyname[f[1]]
    def fits(f, r):
        if r[3] is None:
            return True
        return 0.3 * r[3] <= f[2] <= 1.25 * r[3] + 8
    # 2b. call-list anchors: an unnamed function whose calls agree with
    #     exactly one reference function (same length, every named callee in
    #     the same place, at least two named callees and one of them not a
    #     common helper), when no other unnamed function agrees with it
    callers = collections.Counter(c for r in refs for c in set(r[4]))
    def agrees(oc, rc):
        return len(oc) == len(rc) and all(UNNAMED.match(a) or a == b for a, b in zip(oc, rc))
    byfirst = collections.defaultdict(list)
    for r in refs:
        if r[4] and refnames[r[2]] == 1:
            byfirst[len(r[4])].append(r)
    known_ext = {f[1] for f in ours if not UNNAMED.match(f[1])}
    for g in glob.glob(f"config/{ver}/symbols_*.txt"):
        known_ext |= {ln.split()[0] for ln in open(g) if ln.strip() and not UNNAMED.match(ln.split()[0])}
    byrare = collections.defaultdict(list)
    for r in refs:
        if refnames[r[2]] == 1:
            for c in set(r[4]):
                byrare[c].append(r)
    cand = collections.defaultdict(list)
    for i, f in enumerate(ours):
        if i in match or not UNNAMED.match(f[1]):
            continue
        named = [a for a in f[3] if not UNNAMED.match(a)]
        if len(named) < 2 or not any(callers[a] <= 6 for a in named):
            continue
        hits = [r for r in byfirst[len(f[3])] if agrees(f[3], r[4]) and fits(f, r)]
        if not hits:
            # inlining: every named call of ours, in order, in the reference,
            # and most of the reference's calls we could see named in ours
            rare = min(named, key=lambda a: callers[a])
            hits = [r for r in byrare.get(rare, ()) if fits(f, r) and lcs(named, r[4]) == len(named)
                    and len(named) >= 0.6 * sum(1 for c in r[4] if c in known_ext)]
        if len(hits) == 1:
            cand[id(hits[0])].append((i, hits[0]))
    for l in cand.values():
        if len(l) == 1 and l[0][1] not in match.values():
            match[l[0][0]] = l[0][1]
    # 2c. call-shape anchors: at least five calls with repeats and at least
    #     one named callee, where the pattern of repeated callees (and every
    #     named callee) is unique on both sides
    def key(calls, named):
        first = {}
        return tuple(c if named(c) else first.setdefault(c, len(first)) for c in calls)
    def rich(calls):
        return len(calls) >= 5 and len(set(calls)) <= len(calls) - 2
    rk = collections.defaultdict(list)
    for r in refs:
        if refnames[r[2]] == 1 and rich(r[4]):
            # in the reference every callee is named; only those our side
            # could know count as named
            rk[key(r[4], lambda c: c in known_ext)].append(r)
    ok = collections.defaultdict(list)
    for i, f in enumerate(ours):
        if UNNAMED.match(f[1]) and i not in match and rich(f[3]) \
                and any(not UNNAMED.match(c) for c in f[3]):
            ok[key(f[3], lambda c: not UNNAMED.match(c))].append(i)
    taken_r = {id(r) for r in match.values()}
    for k, il in ok.items():
        rl = rk.get(k, [])
        if len(il) == 1 and len(rl) == 1 and id(rl[0]) not in taken_r and fits(ours[il[0]], rl[0]):
            match[il[0]] = rl[0]
    # 3. fill between anchors (per object; the game may lay an object out in
    #    reverse source order), then 4. follow calls, until nothing changes
    objrefs = collections.defaultdict(dict)
    for r in refs:
        objrefs[r[0]][r[1]] = r
    def close(f, r, q):
        """Sizes agree closely (for pairs that have no calls to compare)."""
        if q is None or r[3] is None:
            return False
        return abs(f[2] - q * r[3]) <= 0.15 * q * r[3] + 4

    def score(f, r):
        if not fits(f, r):
            return None
        oc, rc = f[3], r[4]
        if len(oc) != len(rc):
            return 1
        if any(not UNNAMED.match(a) and a != b for a, b in zip(oc, rc)):
            return None
        if oc and any(not UNNAMED.match(a) for a in oc):
            return 3
        if len(oc) >= 2 and len(set(oc)) < len(oc) and shape(oc) == shape(rc):
            return 3    # the same callees repeated in the same places
        return 2
    anchors0 = set(match)   # string and name anchors are never overridden
    overridden = set()
    changed = True
    while changed:
        changed = False
        anchors = sorted(match.items())
        for (i1, r1), (i2, r2) in zip(anchors, anchors[1:]):
            if r1[0] != r2[0] or r1[1] == r2[1]:
                continue
            step = 1 if r2[1] > r1[1] else -1
            nref = abs(r2[1] - r1[1]) - 1
            if nref <= 0 or nref != i2 - i1 - 1:
                continue
            pairs = []
            for k in range(1, nref + 1):
                r = objrefs[r1[0]].get(r1[1] + step * k)
                f = ours[i1 + k]
                if r is None or not fits(f, r):
                    pairs = None
                    break
                pairs.append((i1 + k, r))
            for i, r in pairs or ():
                if i not in match and r not in match.values():
                    match[i] = r
                    changed = True
        # gaps with different counts (dead-stripped or inlined functions):
        # align by dynamic programming, keep only an optimal alignment that
        # is unique, and from it only pairs whose calls also agree
        for (i1, r1), (i2, r2) in zip(anchors, anchors[1:]):
            if r1[0] != r2[0] or r1[1] == r2[1]:
                continue
            step = 1 if r2[1] > r1[1] else -1
            rs = [objrefs[r1[0]].get(r1[1] + step * k) for k in range(1, abs(r2[1] - r1[1]))]
            fs = list(range(i1 + 1, i2))
            if not rs or not fs or len(rs) == len(fs) or max(len(rs), len(fs)) > 16 or None in rs:
                continue
            for i, r in gap_align(fs, rs, ours, score):
                if i not in match and r not in match.values():
                    match[i] = r
                    changed = True
        # extend runs outward from every anchor while the neighbours keep
        # fitting with agreeing calls; the direction comes from the object's
        # anchors, else the game's usual reversed layout
        orient = {}
        byobj = collections.defaultdict(list)
        for i, r in anchors:
            byobj[r[0]].append((i, r[1]))
        for o, l in byobj.items():
            fw = sum(1 for (a, x), (b, y) in zip(l, l[1:]) if (y > x))
            bw = sum(1 for (a, x), (b, y) in zip(l, l[1:]) if (y < x))
            orient[o] = 1 if fw > bw else -1
        # our size / reference size per object, from its anchors
        ratio = {}
        for o in byobj:
            q = sorted(ours[i][2] / r[3] for i, r in anchors if r[0] == o and (r[3] or 0) >= 16)
            if q:
                ratio[o] = q[len(q) // 2]
        used = {id(r) for r in match.values()}
        for i, r in anchors:
            d = orient.get(r[0], -1)
            for e in (1, -1):
                k = 1
                while True:
                    j = i + e * k
                    rr = objrefs[r[0]].get(r[1] + d * e * k)
                    if rr is None or not 0 <= j < len(ours) or j in match or id(rr) in used:
                        break
                    sc = score(ours[j], rr)
                    if sc == 1 and similar_calls(ours[j][3], rr[4]):
                        sc = 2
                    if sc is None or sc < 2 or (not ours[j][3] and not close(ours[j], rr, ratio.get(r[0]))):
                        break
                    match[j] = rr
                    used.add(id(rr))
                    changed = True
                    k += 1
        # calls: same number of calls on both sides, every already-named callee agreeing
        refbyname_all = {r[2]: r for r in refs if refnames[r[2]] == 1}
        votes = collections.defaultdict(set)
        weak = set()   # targets of the set / first-call rules
        strict = set()  # targets of an exact call-list vote
        for i, r in match.items():
            oc, rc = ours[i][3], r[4]
            if len(oc) != len(rc) or not oc:
                continue
            if any(not UNNAMED.match(a) and a != b for a, b in zip(oc, rc)):
                continue
            for a, b in zip(oc, rc):
                if UNNAMED.match(a) and b in refbyname_all and a in pos:
                    votes[pos[a]].add(b)
                    strict.add(pos[a])
        # internal callees as sets: when a pair has exactly one callee left
        # unexplained on each side, those are the same function
        for i, r in list(match.items()):
            oset = {a for a in ours[i][3] if a in pos and a != ours[i][1] and UNNAMED.match(a)}
            rset = {b for b in r[4] if b in refbyname_all and b != r[2]}
            oleft = {a for a in oset if not (pos[a] in match and match[pos[a]][2] in rset)}
            rleft = {b for b in rset if not any(match.get(pos[a]) is refbyname_all[b] for a in oset)}
            if len(oleft) == 1 and len(rleft) == 1:
                weak.add(pos[next(iter(oleft))])
                votes[pos[next(iter(oleft))]].add(next(iter(rleft)))
            # inlining removes calls but keeps the order of the rest: when
            # both first calls are internal, they are the same function if
            # the sizes agree better than the current pairing
            oc, rc = ours[i][3], r[4]
            if oc and rc and UNNAMED.match(oc[0]) and oc[0] in pos and oc[0] != ours[i][1] \
                    and rc[0] in refbyname_all \
                    and rc[0] != r[2]:
                j, b = pos[oc[0]], refbyname_all[rc[0]]
                cur = match.get(j)
                if cur is not b and (cur is None or (b[3] is not None and cur[3] is not None
                                                     and abs(ours[j][2] - b[3]) < abs(ours[j][2] - cur[3]))):
                    weak.add(j)
                    votes[j].add(rc[0])
        # a vote may only place a function where its object already is
        span = {}
        for j, x in match.items():
            lo, hi = span.get(x[0], (ours[j][0], ours[j][0]))
            span[x[0]] = (min(lo, ours[j][0]), max(hi, ours[j][0]))
        for i, names in votes.items():
            if len(names) != 1:
                continue
            r = refbyname_all[next(iter(names))]
            if not UNNAMED.match(ours[i][1]):
                continue
            lo, hi = span.get(r[0], (None, None))
            if i in weak and i not in strict and (lo is None or not lo - 0x400 <= ours[i][0] <= hi + 0x400):
                continue
            if i in match:
                # a caller's calls outrank a pairing by position alone
                if match[i] is not r and i not in overridden and i not in anchors0 \
                        and fits(ours[i], r):
                    for j in [j for j, x in match.items() if x is r]:
                        del match[j]
                    match[i] = r
                    overridden.add(i)
                    changed = True
                continue
            if fits(ours[i], r) and r not in match.values():
                match[i] = r
                changed = True
    # callees outside the reference objects (SDK, other libraries): a pair
    # with the same number of calls and agreeing named callees names our
    # unnamed callee at the same position, when all such votes agree
    ext = collections.defaultdict(set)
    for i, r in match.items():
        oc, rc = ours[i][3], r[4]
        if len(oc) != len(rc) or any(not UNNAMED.match(a) and a != b for a, b in zip(oc, rc)):
            continue
        for a, b in zip(oc, rc):
            if UNNAMED.match(a) and b not in refnames and b not in rawdup and not PLACEHOLDER.search(b):
                ext[a].add(b)
    allnames = set()
    for f in glob.glob(f"config/{ver}/symbols_*.txt"):
        allnames |= {ln.split()[0] for ln in open(f) if ln.strip()}
    extnew = collections.defaultdict(list)
    seen = collections.Counter(next(iter(v)) for v in ext.values() if len(v) == 1)
    for a, v in sorted(ext.items()):
        b = next(iter(v))
        if len(v) == 1 and seen[b] == 1 and b not in allnames:
            m = re.match(r"^(?:(ov\d+|arm7)_)?func_([0-9a-f]{8})$", a)
            extnew[modname if a in pos else (m.group(1) or "arm9")].append((int(m.group(2), 16), b))
    for mod, items in sorted(extnew.items()):
        for addr, b in items:
            print(f"0x{addr:08x} {b}  # {mod}, called where the reference calls it")
    # report
    new = []
    for i, r in sorted(match.items()):
        f = ours[i]
        if UNNAMED.match(f[1]) and not PLACEHOLDER.search(r[2]) and refnames[r[2]] == 1:
            new.append((f[0], r[2], os.path.basename(r[0])))
        elif verbose and f[1] != r[2]:
            print(f"  differs: 0x{f[0]:08x} {f[1]} <-> {r[2]} ({os.path.basename(r[0])})")
    taken = {f[1] for f in ours}
    new = [(a, n, o) for a, n, o in new if n not in taken]
    for a, n, o in new:
        print(f"0x{a:08x} {n}  # {o}")
    print(f"{ver} {modname}: {len(refs)} reference functions, {len(match)} aligned, {len(new)} new names", file=sys.stderr)
    if write:
        for mod, items in sorted(extnew.items()):
            with open(f"config/{ver}/names_{mod}.txt", "a") as out:
                out.write("# called at the same place as in the reference objects (tools/orderalign.py)\n")
                for addr, b in items:
                    out.write(f"0x{addr:08x} {b}\n")
    if write and new:
        with open(f"config/{ver}/names_{modname}.txt", "a") as out:
            out.write("# aligned with reference objects of another build (tools/orderalign.py)\n")
            for a, n, o in new:
                out.write(f"0x{a:08x} {n}  # {o}\n")


if __name__ == "__main__":
    main()
