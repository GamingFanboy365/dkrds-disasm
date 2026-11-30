#!/usr/bin/env python3
"""List filesystem files whose names never appear in any code module.

usage: tools/unref_files.py <ver>
A file can still be opened by FAT index, so this is a lead, not proof.
"""
import glob, json, re, sys
ver = sys.argv[1]
base = f"build/{ver}/extract"
info = json.load(open(f"{base}/info.json"))
blobs = [open(f, "rb").read().lower() for f in [f"{base}/arm9.bin"] + sorted(glob.glob(f"{base}/overlay9/*.bin"))]
names = {}
for fid, path in info["files"].items():
    leaf = path.split("/")[-1].lower().encode()
    hits = [i for i, b in enumerate(blobs) if leaf in b]
    stem = leaf.rsplit(b".", 1)[0]
    hits_stem = [i for i, b in enumerate(blobs) if re.search(rb"[^a-z0-9_]" + re.escape(stem) + rb"[^a-z0-9_]", b)]
    names[path] = (hits, hits_stem)
for path, (hits, hits_stem) in names.items():
    if not hits:
        print(f"{path}\t{'(stem found)' if hits_stem else 'UNREFERENCED'}")
