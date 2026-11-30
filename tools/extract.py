#!/usr/bin/env python3
"""Extract a baserom into build/<ver>/extract/ and write a layout file that
rombuild.py uses to rebuild a byte-identical ROM.

usage: tools/extract.py <ver>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from nds import VERSIONS, Rom, sha1, module_params  # noqa: E402


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def main(ver):
    src, want, fmt = VERSIONS[ver]
    data = open(src, "rb").read()
    if sha1(data) != want:
        sys.exit(f"{src}: sha1 mismatch (got {sha1(data)}, want {want})")
    rom = Rom(data, fmt)
    h = rom.h
    out = f"build/{ver}/extract"
    regions = []  # (start, end, relpath)

    def add(start, size, rel, blob):
        if size == 0:
            return
        write(f"{out}/{rel}", blob)
        regions.append([start, start + size, rel])

    add(0, h.header_size, "header.bin", data[:h.header_size])
    add(h.arm9_off, h.arm9_size, "arm9.bin", rom.arm9)
    foot = rom.arm9_footer()
    add(h.arm9_off + h.arm9_size, len(foot), "arm9_footer.bin", foot)
    add(h.arm7_off, h.arm7_size, "arm7.bin", rom.arm7)
    if fmt == "retail":
        add(h.ov9_off, h.ov9_size, "arm9_ovt.bin", data[h.ov9_off:h.ov9_off + h.ov9_size])
        add(h.ov7_off, h.ov7_size, "arm7_ovt.bin", data[h.ov7_off:h.ov7_off + h.ov7_size])
        add(h.fnt_off, h.fnt_size, "fnt.bin", rom.fnt)
        add(h.fat_off, h.fat_size, "fat.bin", data[h.fat_off:h.fat_off + h.fat_size])
        add(h.banner_off, rom.banner_size(), "banner.bin", data[h.banner_off:h.banner_off + rom.banner_size()])
        ov_ids = {o.file_id: ("overlay9", o.id) for o in rom.ov9}
        ov_ids.update({o.file_id: ("overlay7", o.id) for o in rom.ov7})
        for fid, (s, e) in enumerate(rom.fat):
            if fid in ov_ids:
                kind, n = ov_ids[fid]
                rel = f"{kind}/ov{n:03d}.bin"
            elif fid in rom.names:
                rel = "files/" + rom.names[fid]
            else:
                rel = f"files/__unnamed_{fid:04d}.bin"
            if e > s:
                add(s, e - s, rel, data[s:e])

    # fill gaps; non-uniform gaps are kept as blobs (and are worth a look!)
    regions.sort()
    gaps = []
    pos = 0
    for s, e, rel in list(regions) + [[len(data), len(data), None]]:
        if s < pos:
            if rel is not None and s >= regions[0][0]:
                # overlapping / shared FAT entries are fine as long as data is identical
                pass
        elif s > pos:
            g = data[pos:s]
            if g.count(g[0]) == len(g):
                gaps.append({"start": pos, "end": s, "fill": g[0]})
            else:
                rel_g = f"gaps/gap_{pos:08x}.bin"
                write(f"{out}/{rel_g}", g)
                gaps.append({"start": pos, "end": s, "file": rel_g})
        pos = max(pos, e)

    layout = {
        "version": ver,
        "format": fmt,
        "size": len(data),
        "sha1": want,
        "regions": [{"start": s, "end": e, "file": r} for s, e, r in regions],
        "gaps": gaps,
    }
    info = {
        "title": h.title.decode("latin1"),
        "gamecode": h.code.decode("latin1"),
        "arm9": {"rom": h.arm9_off, "ram": h.arm9_ram, "entry": h.arm9_entry, "size": h.arm9_size},
        "arm7": {"rom": h.arm7_off, "ram": h.arm7_ram, "entry": h.arm7_entry, "size": h.arm7_size},
        "overlays9": [vars(o) for o in rom.ov9],
        "overlays7": [vars(o) for o in rom.ov7],
        "files": {fid: rom.names[fid] for fid in sorted(rom.names)},
        "dirs": rom.dirs,
    }
    mp = module_params(rom.arm9, h.arm9_ram)
    if mp:
        info["arm9_module_params"] = mp
    mp7 = module_params(rom.arm7, h.arm7_ram)
    if mp7:
        info["arm7_module_params"] = mp7
    write(f"{out}/layout.json", json.dumps(layout, indent=1).encode())
    write(f"{out}/info.json", json.dumps(info, indent=1).encode())
    nblob = sum(1 for g in gaps if "file" in g)
    print(f"{ver}: {len(regions)} regions, {len(gaps)} gaps ({nblob} non-uniform) -> {out}")


if __name__ == "__main__":
    for v in sys.argv[1:] or VERSIONS:
        main(v)
