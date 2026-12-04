"""Decoder for the May 2004 prototype's embedded car/track models (docs/formats.md
"Prototype: embedded car/track data"). Usage: proto_models.py build/proto/extract/arm9.bin"""
import struct

PROTO_BASE = 0x02004000
PROTO_BSS = 0x02061994          # end of the ARM9 image; .bss follows (zero-filled)
# per scene: node table, part table, part count addr, DL table, material table,
# texture table + count addr, palette table + count addr, mtx slot list + count, mtx shift addr
PROTO_SCENES = {
    "car":   dict(nodes=0x0203225C, parts=0x0201712C, dls=0x02032DF4, mats=0x02033BEC,
                  tex=0x02032C54, ntex=0x0201711C, pal=0x02032448, npal=0x02017128,
                  slots=0x02017120, nslots=0x02017124, shift=0x02017118),
    "track": dict(nodes=0x0204E83C, parts=0x0201C218, dls=0x0204FB0C, mats=0x02052248,
                  tex=0x0204F86C, ntex=0x0201C208, pal=0x0204EC68, npal=0x0201C214,
                  slots=0x0201C204, nslots=0x0201C210, shift=0x0201C20C),
}
PROTO_COLL, PROTO_NCOLL = 0x0203405C, 0x5B8
TEXFMT_GX = {0: "pltt4", 1: "pltt16", 2: "pltt256", 3: "comp4x4", 4: "a5i3", 5: "direct"}
TEXFMT_BPP = {0: 2, 1: 4, 2: 8, 4: 8, 5: 16}
GX_NPARAMS = {0x00: 0, 0x10: 1, 0x11: 0, 0x12: 1, 0x13: 1, 0x14: 1, 0x15: 0, 0x16: 16, 0x17: 12,
              0x18: 16, 0x19: 12, 0x1A: 9, 0x1B: 3, 0x1C: 3, 0x20: 1, 0x21: 1, 0x22: 1, 0x23: 2,
              0x24: 1, 0x25: 1, 0x26: 1, 0x27: 1, 0x28: 1, 0x29: 1, 0x2A: 1, 0x2B: 1, 0x30: 1,
              0x31: 1, 0x32: 1, 0x33: 1, 0x34: 32, 0x40: 1, 0x41: 0, 0x50: 1, 0x60: 1,
              0x70: 3, 0x71: 2, 0x72: 1}


def _s16(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def parse_gx_dl(words):
    """Packed GXFIFO list -> [(cmd, [params])]; NOP padding dropped."""
    out, i = [], 0
    while i < len(words):
        cw = words[i]; i += 1
        for k in range(4):
            c = (cw >> (8 * k)) & 0xFF
            n = GX_NPARAMS[c]
            if c:
                out.append((c, words[i:i + n]))
            i += n
    if i != len(words):
        raise ValueError("display list overruns its size")
    return out


def dl_triangles(cmds):
    """Expand BEGIN_VTXS/VTX_16 runs into triangles (vertex tuples)."""
    tris, prim, vs = [], 0, []
    for c, p in cmds:
        if c == 0x40:
            prim, vs = p[0] & 3, []
        elif c == 0x23:
            vs.append((_s16(p[0]), _s16(p[0] >> 16), _s16(p[1])))
        elif c == 0x41:
            if prim == 0:
                tris += [tuple(vs[i:i + 3]) for i in range(0, len(vs) - 2, 3)]
            elif prim == 1:
                for i in range(0, len(vs) - 3, 4):
                    tris += [(vs[i], vs[i + 1], vs[i + 2]), (vs[i], vs[i + 2], vs[i + 3])]
            elif prim == 2:
                tris += [tuple(vs[i:i + 3]) for i in range(len(vs) - 2)]
            else:
                for i in range(0, len(vs) - 3, 2):
                    tris += [(vs[i], vs[i + 1], vs[i + 3]), (vs[i], vs[i + 3], vs[i + 2])]
    return tris


def parse_proto_models(arm9, base=PROTO_BASE):
    """arm9: the 0x5D994-byte prototype ARM9 image (loaded at 0x02004000)."""
    def rd(fmt, a):
        return struct.unpack_from("<" + fmt, arm9, a - base)

    def u32(a): return rd("I", a)[0]

    def name(a):
        return arm9[a - base:a - base + 64].split(b"\0")[0].decode("latin1")

    def blob(a, n):
        if a >= PROTO_BSS:            # all-zero arrays the linker put in .bss
            return bytes(n)
        return arm9[a - base:a - base + n]

    out = {}
    for sname, t in PROTO_SCENES.items():
        sc = {"mtx_shift": u32(t["shift"]),
              "mtx_slots": [u32(t["slots"] + 4 * i) for i in range(u32(t["nslots"]))]}
        nodes, todo = [], [0]
        while todo:                    # walk first-child / next-sibling links
            i = todo.pop()
            a = t["nodes"] + 0x6C * i
            par, child, sib = rd("bbb", a + 0x40)
            kind, = rd("I", a + 0x44)
            nparts, first = rd("bb", a + 0x48)
            nodes.append(dict(index=i, name=name(a), parent=par, child=child, sibling=sib,
                              kind=kind, part_count=nparts, first_part=first,
                              scale=rd("3i", a + 0x4C), rot=rd("3H", a + 0x58),
                              trans=rd("3i", a + 0x60)))
            todo += [x for x in (sib, child) if x >= 0]
        sc["nodes"] = nodes
        nparts = max(n["first_part"] + n["part_count"] for n in nodes)
        sc["parts"] = [dict(zip(("material", "dl"), rd("bb", t["parts"] + 2 * i)))
                       for i in range(nparts)]
        ndl = max(p["dl"] for p in sc["parts"]) + 1
        nmat = max(p["material"] for p in sc["parts"]) + 1
        sc["dls"] = []
        for i in range(ndl):
            ptr, size, *bb = rd("II7i", t["dls"] + 0x24 * i)
            cmds = parse_gx_dl(list(rd("%dI" % (size // 4), ptr)))
            sc["dls"].append(dict(addr=ptr, size=size, bbox_max=tuple(bb[0:3]),
                                  bbox_min=tuple(bb[3:6]), radius=bb[6], commands=cmds,
                                  triangles=dl_triangles(cmds)))
        sc["materials"] = []
        for i in range(nmat):
            a = t["mats"] + 0x51 * i
            f = rd("17b", a + 0x40)
            sc["materials"].append(dict(
                name=name(a), lit=f[0], cull=f[1], alpha=f[2], wire=f[3], palette=f[4],
                texture=f[5], repeat_s=f[6], repeat_t=f[7], diffuse=f[8:11],
                ambient=f[11:14], specular=f[14:17]))
        sc["textures"] = []
        for i in range(u32(t["ntex"])):
            a = t["tex"] + 0x20 * i
            fmt, _, w, h, _, ptr, size, ptr2, size2, vram, opaque = rd("bbhhH6I", a)
            sc["textures"].append(dict(format=TEXFMT_GX.get(fmt, fmt), width=w, height=h,
                                       addr=ptr, size=size, in_bss=ptr >= PROTO_BSS,
                                       color0_opaque=opaque, data=blob(ptr, size)))
        sc["palettes"] = []
        for i in range(u32(t["npal"])):
            ptr, size, _ = rd("3I", t["pal"] + 0xC * i)
            sc["palettes"].append(dict(addr=ptr, colors=list(rd("%dH" % (size // 2), ptr))))
        out[sname] = sc
    out["collision"] = []
    for i in range(PROTO_NCOLL):
        w = rd("18i", PROTO_COLL + 0x48 * i)
        out["collision"].append(dict(v=(w[0:3], w[3:6], w[6:9]), normal=w[9:12],
                                     center=w[12:15], plane_d=w[15], radius_xz=w[16]))
    return out


if __name__ == "__main__":
    import sys
    d = parse_proto_models(open(sys.argv[1], "rb").read())
    for s in ("car", "track"):
        sc = d[s]
        print(s, "nodes", [(n["name"], n["part_count"]) for n in sc["nodes"]],
              "shift", sc["mtx_shift"], "slots", sc["mtx_slots"])
        for p in sc["parts"]:
            m = sc["materials"][p["material"]]; dl = sc["dls"][p["dl"]]
            tx = sc["textures"][m["texture"]] if m["texture"] >= 0 else None
            print("  %-14s dl%-2d %4d tris  tex %s pal %d alpha %d" % (
                m["name"], p["dl"], len(dl["triangles"]),
                "%s %dx%d" % (tx["format"], tx["width"], tx["height"]) if tx else "-",
                m["palette"], m["alpha"]))
    print("collision", len(d["collision"]))
