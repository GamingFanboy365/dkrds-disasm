#!/usr/bin/env python3
"""Rebuild a ROM from a layout file and component files.

usage: tools/rombuild.py <ver> <out.nds> [--override rel=path ...]

Components are taken from build/<ver>/extract/ unless overridden, e.g.
  --override arm9.bin=build/usa/arm9.bin
so that freshly assembled code modules are slotted into the image.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from nds import sha1  # noqa: E402


def main():
    ver, outp = sys.argv[1], sys.argv[2]
    ov = {}
    args = sys.argv[3:]
    while args:
        a = args.pop(0)
        if a == "--override":
            k, v = args.pop(0).split("=", 1)
            ov[k] = v
    base = f"build/{ver}/extract"
    lay = json.load(open(f"{base}/layout.json"))
    rom = bytearray(lay["size"])
    for g in lay["gaps"]:
        if "fill" in g:
            rom[g["start"]:g["end"]] = bytes([g["fill"]]) * (g["end"] - g["start"])
        else:
            rom[g["start"]:g["end"]] = open(f"{base}/{g['file']}", "rb").read()
    for r in lay["regions"]:
        blob = open(ov.get(r["file"], f"{base}/{r['file']}"), "rb").read()
        if len(blob) != r["end"] - r["start"]:
            sys.exit(f"{r['file']}: size {len(blob):#x} != expected {r['end'] - r['start']:#x}")
        rom[r["start"]:r["end"]] = blob
    os.makedirs(os.path.dirname(outp) or ".", exist_ok=True)
    open(outp, "wb").write(rom)
    h = sha1(rom)
    ok = h == lay["sha1"]
    print(f"{outp}: {h} {'OK' if ok else 'MISMATCH (expected ' + lay['sha1'] + ')'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
