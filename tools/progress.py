#!/usr/bin/env python3
"""Compute completion percentages and rewrite the block between
<!-- progress:start --> and <!-- progress:end --> in README.md.

Inputs: config/<ver>/stats.json (written by tools/disasm.py),
tools/verify.py results, and the hand-maintained FORMATS table below.

Overall % per version = 30% matching rebuild + 50% functions named
+ 20% file formats documented. Code coverage (bytes decoded as
instructions) is shown for information; it cannot reach 100% because
modules also hold data.
"""
import glob
import json
import os
import re
import subprocess
import sys

VERSIONS = [("usa", "USA (AWDE)"), ("eur", "Europe (AWDP)"),
            ("demo", "Download Station video demo"), ("proto", "May 2004 \"TEST CAR\" prototype")]

# Data formats found in the filesystems: 1.0 = fully documented,
# 0.5 = structure known/partially documented, 0 = unknown.
FORMATS = {
    "usa": {"*.lev (level asset manifests)": 1.0, "assets.bin (container, textures, models, worlds, animations)": 1.0,
            "sound_data.sdat (NitroSDK SDAT, every entry proven used or unused)": 1.0, "dwc/utility.bin (all 342 files parsed; every field the code reads identified)": 1.0,
            "2264.bin / 2265.bin (copies of assets 0x8D8/0x8D9)": 1.0},
    "eur": {"*.lev (level asset manifests)": 1.0, "assets.bin (container, textures, models, worlds, animations)": 1.0,
            "sound_data.sdat (NitroSDK SDAT, every entry proven used or unused)": 1.0, "dwc/utility.bin (all 342 files parsed; every field the code reads identified)": 1.0,
            "2264.bin / 2265.bin (copies of assets 0x8D8/0x8D9)": 1.0},
    "demo": {"embedded video stream (VX container, video and audio codecs; bit-exact decoder)": 1.0},
    "proto": {"embedded car/track model data and vehicle tuning (all records decoded; 3 tuning words never read)": 1.0},
}

W_MATCH, W_NAMED, W_FORMATS = 0.30, 0.50, 0.20
# instructions emitted as raw words (.inst / .short with the decoded text in a comment)
RAW_LINE = re.compile(r"^\t\.(inst|short) 0x[0-9a-f]+(, 0x[0-9a-f]+)? @ (?!case )")


def matching(ver):
    if not os.path.exists(f"build/{ver}/extract/info.json"):
        return None
    r = subprocess.run([sys.executable, "tools/verify.py", ver], capture_output=True, text=True)
    lines = [ln for ln in r.stdout.splitlines() if re.match(rf"{ver} \S+: ", ln)]
    ok = sum(1 for ln in lines if ": OK" in ln)
    return ok, len(lines)


def bar(p):
    n = round(p / 5)
    return "`" + "#" * n + "-" * (20 - n) + "`"


def main():
    rows = []
    overall = []
    for ver, label in VERSIONS:
        sp = f"config/{ver}/stats.json"
        if not os.path.exists(sp):
            continue
        st = json.load(open(sp))
        m = matching(ver)
        if m is None:
            # no baserom here: fall back to last recorded state
            match_p = 100.0 if st.get("_matching") else 0.0
            mtxt = "n/a (no baserom)"
        else:
            match_p = 100.0 * m[0] / m[1] if m[1] else 0.0
            mtxt = f"{m[0]}/{m[1]} modules"
            st["_matching"] = m[0] == m[1]
            json.dump(st, open(sp, "w"), indent=1, sort_keys=True)
        mods = {k: v for k, v in st.items() if not k.startswith("_")}
        funcs = sum(v["functions"] for v in mods.values())
        named = sum(v.get("named", 0) for v in mods.values())
        code = sum(v["code_bytes"] for v in mods.values())
        total = sum(v["bytes"] for v in mods.values())
        raw = 0
        for f in glob.glob(f"asm/{ver}/*/*.s"):
            for ln in open(f):
                if RAW_LINE.match(ln):
                    raw += 1
        named_p = 100.0 * named / funcs if funcs else 0.0
        fm = FORMATS.get(ver, {})
        fmt_p = 100.0 * sum(fm.values()) / len(fm) if fm else 100.0
        tot = W_MATCH * match_p + W_NAMED * named_p + W_FORMATS * fmt_p
        overall.append(tot)
        rows.append(f"| {label} | **{tot:.1f}%** {bar(tot)} | {match_p:.0f}% ({mtxt}) | "
                    f"{named_p:.1f}% ({named}/{funcs}) | {fmt_p:.0f}% | "
                    f"{100.0 * code / total:.1f}% ({code:#x}/{total:#x}) | {raw} |")
    out = ["| Version | Overall | Matching rebuild | Functions named | File formats documented | "
           "Bytes decoded as code | Raw-encoded insns |",
           "|---|---|---|---|---|---|---|"] + rows
    if overall:
        avg = sum(overall) / len(overall)
        out.insert(0, f"**Project completion: {avg:.1f}%** {bar(avg)}\n")
    out.append("")
    out.append("Overall = 30% matching rebuild + 50% functions named + 20% file formats documented "
               "(`make progress` recomputes this table).")
    update_unref()
    txt = "\n".join(out)
    readme = open("README.md").read()
    readme = re.sub(r"<!-- progress:start -->.*<!-- progress:end -->",
                    f"<!-- progress:start -->\n{txt}\n<!-- progress:end -->", readme, flags=re.S)
    open("README.md", "w").write(readme)
    print(txt)


def update_unref():
    """Refresh the unreferenced-function counts in docs/unused.md."""
    rows = ["| version | module | unreferenced / functions |", "|---|---|---|"]
    for ver, label in VERSIONS:
        p = f"config/{ver}/unreferenced_functions.txt"
        sp = f"config/{ver}/stats.json"
        if not (os.path.exists(p) and os.path.exists(sp)):
            continue
        st = json.load(open(sp))
        cnt = {}
        for ln in open(p):
            if not ln.startswith("#") and ln.strip():
                cnt[ln.split()[0]] = cnt.get(ln.split()[0], 0) + 1
        for mod in sorted(k for k in st if not k.startswith("_")):
            if st[mod]["functions"]:
                rows.append(f"| {ver} | {mod} | {cnt.get(mod, 0)} / {st[mod]['functions']} |")
    doc = open("docs/unused.md").read()
    doc = re.sub(r"<!-- unref:start -->.*<!-- unref:end -->",
                 "<!-- unref:start -->\n" + "\n".join(rows) + "\n<!-- unref:end -->", doc, flags=re.S)
    open("docs/unused.md", "w").write(doc)


if __name__ == "__main__":
    main()
