#!/usr/bin/env python3
"""Classify every asset in game/assets.bin by how the game can reach it.

usage: tools/asset_usage.py <ver>

  live      listed in the manifest of a level that some scene loads
            (config/<ver>/scenes.json, from tools/scenes.py) or ALWAYS_LOADED
  orphan    listed only in manifests no scene loads (test/debug levels)
  code      in no manifest, but the ID appears as a constant somewhere in
            the code, so it may be loaded directly (needs checking)
  unused    in no manifest and the ID never appears in the code

Writes config/<ver>/asset_usage.txt (one line per asset) and prints a summary.
"""
import collections
import glob
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(__file__))
import assets as A  # noqa: E402


def lev(path):
    d = open(path, "rb").read()
    c = struct.unpack_from("<H", d, 0)[0]
    return struct.unpack_from(f"<{c}H", d, 2)


def code_constants(ver):
    vals = collections.Counter()

    def num(s):
        s = s.strip()
        try:
            return int(s, 16) if s.startswith("0x") else int(s, 10)
        except ValueError:
            return None

    for f in glob.glob(f"asm/{ver}/*/*.s"):
        for ln in open(f):
            code = ln.split("@")[0]
            for g in re.findall(r"#(0x[0-9a-f]+|\d+)\b", code):
                vals[num(g)] += 1
            m = re.search(r"@ =0x([0-9a-f]{8})", ln)
            if m:
                vals[int(m.group(1), 16)] += 1
            m = re.match(r"\s*\.(word|short) (.*)", code)
            if m:
                for w in m.group(2).split(","):
                    x = num(w)
                    if x is not None:
                        vals[x] += 1
                        vals[x & 0xFFFF] += 1
                        vals[x >> 16] += 1
    return vals


def main():
    ver = sys.argv[1]
    a = A.Assets(f"build/{ver}/extract/files/game/assets.bin")
    typ = {aid: a.header(i)[1] for i, aid in enumerate(a.ids)}
    scenes = json.load(open(f"config/{ver}/scenes.json"))
    live_levels = {r["level"].lower() for r in scenes if r["level"]} | {"always_loaded.lev"}
    users = collections.defaultdict(list)
    live = set()
    for p in sorted(glob.glob(f"build/{ver}/extract/files/game/*.lev")):
        name = os.path.basename(p)
        for i in lev(p):
            users[i].append(name[:-4])
            if name.lower() in live_levels:
                live.add(i)
    consts = code_constants(ver)
    rows = []
    for i, aid in enumerate(a.ids):
        o, s = a.entries[i]
        flags, t, usize = a.header(i)
        headerless = (flags & 0x7FF0) != 0 or (flags & 0xF) not in A.COMP or usize == 0
        if aid in live:
            st = "live"
        elif aid in users:
            st = "orphan"
        elif consts[aid]:
            st = "code"
        else:
            st = "unused"
        rows.append((aid, "-" if headerless else f"0x{t:02x}", s, st, users.get(aid, [])))
    os.makedirs(f"config/{ver}", exist_ok=True)
    with open(f"config/{ver}/asset_usage.txt", "w") as f:
        f.write("# id type stored_size status levels  (see tools/asset_usage.py)\n")
        for aid, t, s, st, u in rows:
            f.write(f"0x{aid:04x} {t:>4} 0x{s:06x} {st:6} {','.join(u)}\n")
    c = collections.Counter(r[3] for r in rows)
    print(f"{ver}: {len(rows)} assets: " + ", ".join(f"{k} {c[k]}" for k in ("live", "orphan", "code", "unused")))
    bt = collections.defaultdict(collections.Counter)
    for aid, t, s, st, u in rows:
        bt[t][st] += 1
    for t in sorted(bt):
        print(f"  type {t:>4}: " + ", ".join(f"{k} {v}" for k, v in sorted(bt[t].items())))


if __name__ == "__main__":
    main()
