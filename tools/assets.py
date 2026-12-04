#!/usr/bin/env python3
"""Read game/assets.bin (format documented in docs/formats.md).

usage:
  tools/assets.py <ver> list              one line per asset
  tools/assets.py <ver> stats             summary per type code
  tools/assets.py <ver> classify          sub-format guesses per type
  tools/assets.py <ver> models            parse every model (counts)
  tools/assets.py <ver> worlds            parse every level world (counts)
  tools/assets.py <ver> dump <id> <out>   write one decompressed asset

This is a reader for format research; the full asset extractor comes later.
"""
import os
import struct
import sys

COMP = {0: "raw", 1: "huffman", 2: "lz77", 4: "rle"}


def lz77(src):
    """DS BIOS LZ77 (type 0x10)."""
    size = struct.unpack_from("<I", src, 0)[0] >> 8
    out = bytearray()
    i = 4
    while len(out) < size:
        flags = src[i]
        i += 1
        for bit in range(8):
            if len(out) >= size:
                break
            if flags & (0x80 >> bit):
                b1, b2 = src[i], src[i + 1]
                i += 2
                n = (b1 >> 4) + 3
                disp = ((b1 & 0xF) << 8 | b2) + 1
                for _ in range(n):
                    out.append(out[-disp])
            else:
                out.append(src[i])
                i += 1
    return bytes(out[:size])


def rle(src):
    """DS BIOS RLE (type 0x30)."""
    size = struct.unpack_from("<I", src, 0)[0] >> 8
    out = bytearray()
    i = 4
    while len(out) < size:
        f = src[i]
        i += 1
        if f & 0x80:
            out += bytes([src[i]]) * ((f & 0x7F) + 3)
            i += 1
        else:
            n = (f & 0x7F) + 1
            out += src[i:i + n]
            i += n
    return bytes(out[:size])


def huffman(src):
    """DS BIOS Huffman (type 0x24 = 4-bit, 0x28 = 8-bit)."""
    hdr = struct.unpack_from("<I", src, 0)[0]
    bits = hdr & 0xF
    size = hdr >> 8
    tree_size = (src[4] + 1) * 2
    tree = src[4:4 + tree_size]
    i = 4 + tree_size
    out = bytearray()
    acc = 0
    nacc = 0
    node = 1           # offset of root node within tree
    pos = tree[1]
    node_off = 1
    while len(out) < size:
        word = struct.unpack_from("<I", src, i)[0]
        i += 4
        for b in range(31, -1, -1):
            bit = (word >> b) & 1
            val = tree[node_off]
            nxt = (node_off & ~1) + ((val & 0x3F) + 1) * 2
            if bit:
                child, is_leaf = nxt + 1, val & 0x40
            else:
                child, is_leaf = nxt, val & 0x80
            if is_leaf:
                acc |= tree[child] << nacc
                nacc += bits
                node_off = 1
                if nacc == 8:
                    out.append(acc)
                    acc = 0
                    nacc = 0
                    if len(out) >= size:
                        break
            else:
                node_off = child
    del node, pos
    return bytes(out[:size])


TEX_BPP = {1: 8, 2: 2, 3: 4, 4: 8, 5: 2, 6: 8, 7: 16}   # DS GX texture formats
TEX_FMT = {0: "none", 1: "a3i5", 2: "4-colour", 3: "16-colour", 4: "256-colour",
           5: "4x4-compressed", 6: "a5i3", 7: "direct"}


def texture_bundle(b, p=0):
    """Parse a texture bundle (type 0x0C assets; also section 2 of models).

    u16 ntex, u16 npal
    ntex x { u32 name_hash, u32 palette_hash, u16 format, u16 flags,
             u16 ?, u16 size16, u16 width, u16 height }
             + size16*16 bytes of texel data unless flags & 0x4000, 4-aligned
    npal x { u32 hash, u16 size, u16 ? } + size bytes of BGR555, 4-aligned
    Returns (textures, palettes, end_offset).
    """
    ntex, npal = struct.unpack_from("<HH", b, p)
    p += 4
    texs, pals = [], []
    for _ in range(ntex):
        h, ph, fmt, fl, x, sz, w, hgt = struct.unpack_from("<IIHHHHHH", b, p)
        p += 0x14
        data = b""
        if not fl & 0x4000:
            data = b[p:p + sz * 16]
            p += sz * 16
        p = (p + 3) & ~3
        texs.append({"hash": h, "palette": ph, "format": fmt, "flags": fl, "width": w,
                     "height": hgt, "data": data})
    for _ in range(npal):
        h, sz, x = struct.unpack_from("<IHH", b, p)
        pals.append({"hash": h, "data": b[p + 8:p + 8 + sz]})
        p = (p + 8 + sz + 3) & ~3
    return texs, pals, p


def model(b):
    """Parse a type 0x18/0x63 model (current 0x30-byte-header format).

    Returns dict(nodes, meshes=[{part, flags, vertices, faces}], textures,
    palettes). vertices: (x, y, z[, node]) s16 tuples (node only when the
    model has a skeleton); faces: (texture or None, (i0, i1, i2),
    (c0, c1, c2) BGR555, ((u0, v0), (u1, v1), (u2, v2))) with s16 UVs.
    """
    nnodes, nmesh = struct.unpack_from("<HH", b, 2)
    geo, texsec = struct.unpack_from("<II", b, 0x1C)
    stride = 8 if nnodes else 6
    meshes = []
    for k in range(nmesh):
        r = geo + 16 * k
        nv, nf, offv, offf, part, flags = struct.unpack_from("<HHIIHH", b, r)
        verts = [struct.unpack_from("<hhhH" if nnodes else "<hhh", b, r + offv + stride * i)
                 for i in range(nv)]
        faces = []
        for i in range(nf):
            f = struct.unpack_from("<HHHHHHHhhhhhh", b, r + offf + 26 * i)
            faces.append((None if f[0] == 0xFFFF else f[0], f[1:4], f[4:7],
                          (f[7:9], f[9:11], f[11:13])))
        meshes.append({"part": part, "flags": flags, "vertices": verts, "faces": faces})
    texs, pals, _ = texture_bundle(b, texsec)
    # +0x0C u16 count / +0x2C offset: animated textures (blinking eyes and the
    # like). Entry i is {u32 target hash, u32 offset from the table} -> a
    # texture bundle of frames (frame 0 carries the target's hash, the rest
    # their own). The model's own slot for that hash has flag 0x4000 (no
    # data); Texture_Init loads frame 0 into it when the model is set up
    # (0x02011D98) and later frames are swapped in to animate it.
    anims = []
    nanim = struct.unpack_from("<H", b, 0x0C)[0]
    tab = struct.unpack_from("<I", b, 0x2C)[0] if len(b) >= 0x30 else 0
    for i in range(nanim if tab else 0):
        h, off = struct.unpack_from("<II", b, tab + 8 * i)
        ftex, fpal, _ = texture_bundle(b, tab + off)
        anims.append({"hash": h, "frames": ftex, "palettes": fpal})
    for an in anims:
        if not an["frames"]:
            continue
        pals.extend(an["palettes"])
        for k, t in enumerate(texs):
            if t["hash"] == an["hash"] and not t["data"]:
                f0 = an["frames"][0]
                texs[k] = dict(f0, flags=(t["flags"] & ~0x4000) | (f0["flags"] & 0x10))
    return {"nodes": nnodes, "meshes": meshes, "textures": texs, "palettes": pals, "texanims": anims}


def world(b):
    """Parse a type 0x9A level world (see docs/formats.md).

    Returns dict(segments=[{vertices, uvs, colours, faces, ranges,
    attributes}], visibility, textures, palettes). Faces are dicts with
    'v', 'uv', 'c' index triples plus the raw flag words.
    """
    nseg = struct.unpack_from("<I", b, 0)[0]
    vis_off, tex_off = struct.unpack_from("<I", b, 0x10)[0], struct.unpack_from("<I", b, 0x1C)[0]
    offs = struct.unpack_from(f"<{nseg}I", b, 0x38)
    segs = []
    for k in range(nseg):
        s = 0x38 + offs[k]
        c = struct.unpack_from("<6H", b, s)
        o = struct.unpack_from("<5I", b, s + 0x0C)
        nranges, nv, nuv, ncol = c[2], c[3], c[4], c[5]
        nf = (o[1] - o[0]) // 20
        ranges = [struct.unpack_from("<6H", b, s + 0x6C + 12 * i) for i in range(nranges)]
        faces = []
        for i in range(nf):
            w = struct.unpack_from("<5I", b, s + o[0] + 20 * i)
            tri = lambda x: tuple((x >> sh) & 0x3FF for sh in (0, 10, 20))
            tex = struct.unpack("<h", struct.pack("<H", w[0] & 0xFFFF))[0] >> 1
            faces.append({"texture": None if tex < 0 else tex,
                          "v": tri(w[2]), "uv": tri(w[3]), "c": tri(w[4]),
                          "w0": w[0], "w1": w[1], "flag": w[2] >> 30})
        segs.append({
            "counts": c,
            "bbox": struct.unpack_from("<6i", b, s + 0x3C),
            "ranges": ranges,
            "faces": faces,
            "attributes": [struct.unpack_from("<I", b, s + o[1] + 4 * i)[0] for i in range(nf)],
            "vertices": [struct.unpack_from("<hhh", b, s + o[2] + 6 * i) for i in range(nv)],
            "uvs": [struct.unpack_from("<hh", b, s + o[3] + 4 * i) for i in range(nuv)],
            "colours": list(struct.unpack_from(f"<{ncol}H", b, s + o[4])),
        })
    vis = list(struct.unpack_from(f"<{nseg}I", b, vis_off))
    texs, pals, _ = texture_bundle(b, tex_off)
    return {"segments": segs, "visibility": vis, "textures": texs, "palettes": pals}


def _bits(b, pos, n, signed=False):
    """LSB-first bit read from little-endian 32-bit words (as the ITCM
    readers at 0x01FFE68C / 0x01FFE6B8 do)."""
    word = int.from_bytes(b[(pos >> 5) * 4:(pos >> 5) * 4 + 8].ljust(8, b"\0"), "little")
    v = (word >> (pos & 31)) & ((1 << n) - 1)
    if signed and n and v >> (n - 1):
        v -= 1 << n
    return v


def animation(b):
    """Decode a type 0x2E skeletal animation clip (mode 2: per-node indices
    into three vector codebooks; see docs/formats.md).

    Returns dict(nodes, frames, parents, poses) where poses[f][n] =
    (rotation(3), translation(3), scale(3)) as raw integers (scale 0x1000
    = 1.0).
    """
    mode = struct.unpack_from("<H", b, 0)[0]
    noscale = bool(mode & 0x8000)
    nodes, poff = struct.unpack_from("<II", b, 0x0C)
    frames = struct.unpack_from("<I", b, 0x1C)[0]
    stream = struct.unpack_from("<I", b, 0x24)[0]
    bpf, wa, ia, wb, ib, wc, ic = struct.unpack_from("<7H", b, 0x28)
    ta, tb, tc = struct.unpack_from("<III", b, 0x38)
    parents = [p if p != 0xFFFF else None for p in struct.unpack_from(f"<{nodes}H", b, poff)]
    if mode & 7 != 2:
        raise ValueError(f"unsupported animation mode {mode & 7}")
    sb = b[stream:]          # codebook offsets are relative to the stream
    ta, tb, tc = stream + ta, stream + tb, stream + tc
    poses = []
    for f in range(frames):
        pos = f * bpf
        frame = []
        for _ in range(nodes):
            i = _bits(sb, pos, ia); pos += ia
            rot = tuple(_bits(b[ta:], i * 3 * wa + k * wa, wa, True) for k in range(3))
            j = _bits(sb, pos, ib); pos += ib
            tr = tuple(_bits(b[tb:], j * 3 * wb + k * wb, wb, True) for k in range(3))
            if noscale:
                sc = (0x1000,) * 3
            else:
                m = _bits(sb, pos, ic); pos += ic
                sc = (0x1000,) * 3 if m == 0 else tuple(
                    _bits(b[tc:], m * 3 * wc + k * wc, wc, True) for k in range(3))
            frame.append((rot, tr, sc))
        poses.append(frame)
    return {"nodes": nodes, "frames": frames, "parents": parents, "poses": poses}


PLACEMENT_SIZES = None  # record size per object type, from the ARM9 binary (set by Assets)


def find_placement_sizes(arm9):
    """Locate Placement_GetRecordSize's table (352 s16 sizes; USA 0x0208DAB8)."""
    sig = struct.pack("<12h", 0, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20) + struct.pack("<h", 24)
    i = arm9.find(sig)
    if i < 0:
        return None
    return list(struct.unpack_from("<352h", arm9, i))


OBJ_SIZES = {0: [(8, 8), (16, 16), (32, 32), (64, 64)],     # square
             1: [(16, 8), (32, 8), (32, 16), (64, 32)],    # wide
             2: [(8, 16), (8, 32), (16, 32), (32, 64)]}    # tall


def sprite_cells(b):
    """Parse a type-0x00 sprite cell set (starts 00 00 01 xx).

    +0x03 u8 colour depth (0 = 4bpp, 1 = 8bpp; Sprite_SetAsset sets sprite
    flag 0x20 for 1), +0x04 u32 VRAM size in 32-byte units (the largest
    cell), +0x08 u32 0x0C; at +0x0C: u16 cell count, u16 ?, then per cell
    {u16 data offset, u16 OBJ list offset, u16 OBJ count, u16 data size}
    (offsets from +0x0C). OBJ: {s16 x, s16 y, u8 size in 32-byte units,
    u8 shape << 2 | size code (the OAM attribute codes), u16 0}; x and y
    are relative to the previous OBJ (the first to the cell origin). Each OBJ's
    tiles follow the previous one's in the data, 1D-mapped (row-major
    8x8 tiles).

    Returns dict(bpp, cells=[{objs: [(x, y, w, h, data)], ...}]).
    """
    bpp = 8 if b[3] else 4
    ncell = struct.unpack_from("<H", b, 0x0C)[0]
    cells = []
    for i in range(ncell):
        doff, ooff, n, size = struct.unpack_from("<HHHH", b, 0x10 + 8 * i)
        data = b[0x0C + doff:0x0C + doff + size]
        objs, p, x, y = [], 0, 0, 0
        for k in range(n):
            dx, dy, units, code, _ = struct.unpack_from("<hhBBH", b, 0x0C + ooff + 8 * k)
            x, y = x + dx, y + dy  # positions are deltas from the previous OBJ
            w, h = OBJ_SIZES.get(code >> 2, OBJ_SIZES[0])[code & 3]
            nb = w * h * bpp // 8
            objs.append((x, y, w, h, data[p:p + nb]))
            p += nb
        cells.append({"objs": objs})
    return {"bpp": bpp, "cells": cells}


def parse_text(body):
    """Text table (assets 0x30A-0x30F): count, sorted IDs, offsets, UTF-16 strings."""
    n = struct.unpack_from("<I", body, 0)[0]
    ids = struct.unpack_from(f"<{n}I", body, 4)
    offs = struct.unpack_from(f"<{n}I", body, 4 + 4 * n)
    out = {}
    for i, o in zip(ids, offs):
        e = o
        while body[e:e + 2] != b"\0\0":
            e += 2
        out[i] = body[o:e].decode("utf-16-le")
    return out


def parse_placements(body, sizes=None):
    """Object placement list: u32 count, then records whose size depends on
    the s16 object type at +0 (factory type); returns (records, tail)."""
    sizes = sizes or PLACEMENT_SIZES
    n = struct.unpack_from("<I", body, 0)[0]
    p, recs = 4, []
    for _ in range(n):
        t = struct.unpack_from("<h", body, p)[0]
        sz = sizes[t]
        recs.append((t, body[p:p + sz]))
        p += sz
    return recs, body[p:]


def parse_placement_list(body, sizes=None):
    """Object placement list -> {"records": [...], "unused_tail": [(off, bytes)]}.

    sizes: Placement_GetRecordSize's 352-entry table (PLACEMENT_SIZES).
    Each record: index, offset (from the records base = body+4), type,
    vis (+4: 1 = never spawned by the list, 2 = always visible), group (+6),
    pos (x, y, z fx32), extra (bytes from +0x14), prev/next (record indices;
    None for a link that does not land on a record start)."""
    sizes = sizes or PLACEMENT_SIZES
    n = struct.unpack_from("<I", body, 0)[0]
    p, recs, by_off = 4, [], {}
    for i in range(n):
        t, lo, vis, grp = struct.unpack_from("<4h", body, p)
        sz = sizes[t]
        recs.append({"index": i, "offset": p - 4, "type": t, "link_block": lo,
                     "vis": vis, "group": grp,
                     "pos": struct.unpack_from("<3i", body, p + 8),
                     "extra": bytes(body[p + 0x14:p + sz]), "prev": [], "next": []})
        by_off[p - 4] = i
        p += sz
    used = set()
    for r in recs:
        if not r["link_block"]:
            continue
        b = 4 + r["link_block"]
        np_, nn = struct.unpack_from("<hh", body, b)
        offs = struct.unpack_from(f"<{np_ + nn}I", body, b + 4)
        used.update(range(b, b + 4 + 4 * (np_ + nn)))
        r["prev"] = [by_off.get(o) for o in offs[:np_]]
        r["next"] = [by_off.get(o) for o in offs[np_:]]
    tail, start = [], None
    for q in range(p, len(body) + 1):
        if q < len(body) and q not in used:
            start = q if start is None else start
        elif start is not None:
            tail.append((start, bytes(body[start:q])))
            start = None
    return {"records": recs, "unused_tail": tail}


# --- ghosts (docs/formats.md "Ghost records") ---
def _strip(stream):
    n = len(stream)
    while n and stream[n - 1] == 0:
        n -= 1
    return n

def parse_ghost(body):
    """1,276-byte ghost record (T.T. ghost assets; save types 3/4)."""
    assert len(body) == 0x4FC
    track, char, vehicle = struct.unpack_from('<III', body, 0)
    boost, = struct.unpack_from('<h', body, 0x0C)
    time, scheme, f30, f34 = struct.unpack_from('<IIII', body, 0x10)
    name = body[0x18:0x2E].decode('utf-16-le').split('\0')[0]
    r, g, b, _, part, l0c, l10 = struct.unpack_from('<4h3I', body, 0x38)
    st = body[0x4C:]
    n, i, runs = _strip(st), 0, []
    while i < n:
        v = st[i]
        if v & 0x80:                 # single-frame run, no count byte
            runs.append((v & 0x7F, 1)); i += 1
        else:
            runs.append((v, st[i + 1])); i += 2
    keys = lambda v: {'up': v & 1, 'down': v >> 1 & 1, 'left': v >> 2 & 1,
                      'right': v >> 3 & 1, 'mask0': v >> 4 & 1,
                      'mask1': v >> 5 & 1, 'mask2': v >> 6 & 1}
    return {'track': track, 'character': char, 'vehicle': vehicle,
            'start_boost': boost / 4096, 'time_60ths': time,
            'control_scheme': scheme, 'name': name,
            'unk30': f30, 'unk34': f34,
            'look': {'color': (r, g, b), 'part': part, 'unk': (l0c, l10)},
            'stream_bytes': n, 'frames': sum(c for _, c in runs),
            'runs': [{'value': v, 'count': c, 'keys': keys(v)} for v, c in runs]}

def parse_old_recording(body):
    """3,608-byte unused recording (0x10C9, 0x10CA, 0x1110-0x1117)."""
    unk0, unk4 = struct.unpack_from('<II', body, 0)
    st = body[8:]
    n = _strip(st)
    n += n & 1
    runs = [{'count': st[i], 'value': st[i + 1]} for i in range(0, n, 2)]
    return {'unk0': unk0, 'unk4': unk4, 'stream_bytes': n,
            'frames': sum(r['count'] for r in runs), 'runs': runs}


# --- cutscene animations (docs/formats.md "Cutscene animations") ---
def cutscene(b):
    """Cutscene animation (type 0x00): header, models, parents, decoded node keys.
    Each frame is a list of per-node dicts {t: (x,y,z) fx32, r: (x,y,z) 20-bit angles,
    s: (x,y,z) fx32}. Uses lz77()/rle() from this module."""
    (nanim, rate, nframes, nnodes, nstatic, camnode, fpc, _pad) = struct.unpack_from("<8h", b, 0)
    o_anim, o_static, o_chunks, o_parents = struct.unpack_from("<4I", b, 0x10)
    anim = [dict(zip(("model", "count", "first"), struct.unpack_from("<Ihh", b, o_anim + 8 * i)))
            for i in range(nanim)]
    static = [dict(model=struct.unpack_from("<I", b, o_static + 52 * i)[0],
                   matrix=struct.unpack_from("<12i", b, o_static + 52 * i + 4))
              for i in range(nstatic)]
    parents = list(struct.unpack_from(f"<{nnodes}h", b, o_parents))
    nchunks = (nframes + fpc - 1) // fpc
    frames, p, prev = [], o_chunks, None
    for c in range(nchunks):
        size = struct.unpack_from("<I", b, p)[0]
        raw = rle(lz77(b[p + 4:p + 4 + size]))
        p += ((size >> 2) + 1) * 4
        n = min(fpc, nframes - c * fpc)
        words = list(struct.unpack_from(f"<{nnodes * n * 9}I", raw))
        for i in range(0, len(words), 2):            # even words are big-endian
            words[i] = int.from_bytes(words[i].to_bytes(4, "little"), "big")
        words = [w - (1 << 32) if w & 0x80000000 else w for w in words]
        for f in range(n):                           # planar: node, component, frame
            key = [[words[(nd * 9 + k) * n + f] for k in range(9)] for nd in range(nnodes)]
            if f:                                    # deltas after the chunk's first frame
                key = [[a + d for a, d in zip(pk, k)] for pk, k in zip(prev, key)]
            frames.append(key)
            prev = key
    assert p == o_parents
    frames = [[dict(t=tuple(k[0:3]), r=tuple(k[3:6]), s=tuple(k[6:9])) for k in fr] for fr in frames]
    return dict(rate=rate, frames_per_chunk=fpc, camera_node=camnode, anim_models=anim,
                static_models=static, parents=parents, frames=frames)


def is_cutscene(b):
    """Structural test for classify(): the offsets chain and the chunk walk ends at +0x1C."""
    if len(b) < 0x20:
        return False
    nanim, rate, nframes, nnodes, nstatic, cam, fpc, _ = struct.unpack_from("<8h", b, 0)
    o = struct.unpack_from("<4I", b, 0x10)
    if o[0] != 0x20 or fpc <= 0 or nframes <= 0 or nnodes <= 0:
        return False
    if o[1] != 0x20 + 8 * nanim or o[2] != o[1] + 52 * nstatic:
        return False
    p = o[2]
    for _ in range((nframes + fpc - 1) // fpc):
        if p + 4 > len(b):
            return False
        p += ((struct.unpack_from("<I", b, p)[0] >> 2) + 1) * 4
    return p == o[3] and len(b) - o[3] - 2 * nnodes in (0, 2)


# --- fonts, track-editor art, billboard quads (docs/formats.md) ---
FONT_TABLE_USA = 0x02093DC0      # Font_Get: 6 pointers to 20-byte font records


def font_table(arm9, table=FONT_TABLE_USA, base=0x02000000):
    """Font records from the USA ARM9 binary; one dict per font id 0-5."""
    out = []
    for fid in range(6):
        p = struct.unpack_from("<I", arm9, table - base + 4 * fid)[0]
        codes_p, glyph_p, n, gfx, pal, fallback, w, h, tiles = struct.unpack_from(
            "<IIHHHHBBB", arm9, p - base)
        codes = struct.unpack_from(f"<{n}H", arm9, codes_p - base)
        glyphs = {}
        for i, c in enumerate(codes):
            cell, adv = struct.unpack_from("<HH", arm9, glyph_p - base + 4 * i)
            glyphs.setdefault(c, {"cell": cell, "advance": adv})
        out.append({"id": fid, "record": p, "glyph_asset": gfx, "palette_asset": pal,
                    "fallback": fallback, "width": w, "height": h, "tiles": tiles,
                    "glyphs": glyphs})
    return out


def font_cells(body, width, height):
    """Glyph sheet (0x005E/0x005F/0x0060/0x0F02/0x11F4): headerless 4bpp 8x8
    tiles, (width/8)*(height/8) per cell, row-major inside the cell.
    Returns a list of cells, each `height` rows of palette indices."""
    tw, th = width // 8, height // 8
    size = tw * th * 32
    cells = []
    for c in range(len(body) // size):
        rows = [[0] * width for _ in range(height)]
        for t in range(tw * th):
            ox, oy = (t % tw) * 8, (t // tw) * 8
            base = c * size + t * 32
            for p in range(64):
                rows[oy + p // 8][ox + p % 8] = (body[base + p // 2] >> (4 * (p & 1))) & 15
        cells.append(rows)
    return cells


def track_canvas_art(body):
    """Asset 0x0FB5: 256x10 BGR555 bitmap = 16 hex cells of 16x10 px
    (0x83FF = painted in the row colour, 0x001F = outside the hex, cell 15 =
    blank hex used as blend partner). Returns 16 cells of 10 rows x 16 u16."""
    px = struct.unpack_from("<2560H", body)
    return [[list(px[y * 256 + c * 16: y * 256 + c * 16 + 16]) for y in range(10)]
            for c in range(16)]


def billboard_summary(body, model):
    """Billboard quad ("graphics block"): parse with assets.model(); adds the
    quad size the game derives in BillboardSprite_SetModel."""
    m = model(body)
    v = m["meshes"][0]["vertices"]
    xs, ys = [p[0] for p in v], [p[1] for p in v]
    t = m["textures"][0]
    return {"width": max(xs) - min(xs), "height": max(ys) - min(ys), "bottom": min(ys),
            "texture": (t["format"], t["width"], t["height"]), "model": m}


# --- type 0x17: dead animation clips (docs/formats.md) ---
def dead_animation(b):
    """Type 0x17: a type-0x2E clip whose writer left header fields
    uninitialised (0xCC). +0x00 holds 0xCCCCCCCA: keep only the codec bits
    (bit 15 would otherwise mean "no scale track", but the stream has scale
    indices). +0x18 and +0x36 are unused. Returns animation()'s dict plus
    the raw header extras."""
    import struct
    raw_mode, flags4 = struct.unpack_from("<II", b, 0)
    fixed = bytearray(b)
    struct.pack_into("<I", fixed, 0, raw_mode & 7)
    clip = animation(bytes(fixed))
    clip["raw_mode"] = raw_mode            # 0xCCCCCCCA in all 46
    clip["flags4"] = flags4                # 0 or 0x89 (0x89 <=> length = (frames+1)/60)
    clip["length_fx"] = struct.unpack_from("<I", b, 8)[0]
    return clip


def is_text(body):
    n = len(body)
    if n < 8:
        return False
    c = struct.unpack_from("<I", body, 0)[0]
    if not 0 < c < 4096 or n < 4 + 8 * c:
        return False
    ids = struct.unpack_from(f"<{c}I", body, 4)
    offs = struct.unpack_from(f"<{c}I", body, 4 + 4 * c)
    return list(ids) == sorted(ids) and min(offs) == 4 + 8 * c and all(o < n for o in offs)


def is_placements(body):
    if PLACEMENT_SIZES is None or len(body) < 8:
        return False
    c = struct.unpack_from("<I", body, 0)[0]
    if not 0 < c < 5000:
        return False
    p = 4
    for _ in range(c):
        if p + 2 > len(body):
            return False
        t = struct.unpack_from("<h", body, p)[0]
        if not 0 <= t < len(PLACEMENT_SIZES) or PLACEMENT_SIZES[t] <= 0:
            return False
        p += PLACEMENT_SIZES[t]
    return p <= len(body)


def classify(typ, body):
    """Best-effort sub-format guess for an unpacked asset (see docs/formats.md)."""
    n = len(body)
    if typ == 0x9A:
        return "world"
    if typ in (0x18, 0x63) and n >= 0x20 and struct.unpack_from("<I", body, 0x1C)[0] == 0x30:
        return "model"
    if typ in (0x18, 0x63) and n >= 0x20 and struct.unpack_from("<I", body, 0x18)[0] == 0x2C:
        return "model-old"
    if typ == 0x0C:
        return "texture-bundle"
    if typ == 0x2E:
        return "animation"
    if typ == 0x17:
        return "animation-dead"
    if typ != 0x00:
        return f"type{typ:02x}"
    if n >= 4:
        w, h = struct.unpack_from("<HH", body, 0)
        if 0 < w <= 256 and 0 < h <= 256 and n == 4 + w * h * 2:
            return "tilemap"
    if n in (32, 64, 96, 128, 192, 256, 384, 512):
        if all(x < 0x8000 for x in struct.unpack_from(f"<{n // 2}H", body)):
            return "palette"
        if n == 512:  # 256 colours; bit 15 (ignored by the hardware) set in a few entries
            return "palette"
    if is_text(body):
        return "text"
    if n >= 4 and body[:4] == b"\0\0\x01\0":
        return "sprite-cells"
    if n >= 4 and body[:4] == b"\0\0\x01\x01":
        return "sprite-cells8"
    if is_cutscene(body):
        return "cutscene"
    if n >= 4:
        cnt = struct.unpack_from("<I", body, 0)[0]
        if cnt and n == 4 + 32 * cnt:
            return "metatiles"
        if cnt and n == 4 + 48 * cnt:
            return "blocks48"
        if cnt and n == 4 + 64 * cnt:
            return "tiles8"
    if n == 0x4FC:
        return "ghost"
    if n == 3608 and struct.unpack_from("<I", body, 4)[0] == 3:
        return "ghost-old"
    if is_placements(body):
        return "placements"
    if n >= 0x30 and struct.unpack_from("<III", body, 0) == (0, 1, 1) and struct.unpack_from("<I", body, 0x1C)[0] == 0x30:
        return "billboard"
    return "other"


def decompress(payload, comp):
    if comp == 0:
        return payload
    if comp == 2:
        return lz77(payload)
    if comp == 4:
        return rle(payload)
    if comp == 1:
        return huffman(payload)
    raise ValueError(comp)


class Assets:
    def __init__(self, path):
        global PLACEMENT_SIZES
        self.d = open(path, "rb").read()
        arm9 = os.path.join(os.path.dirname(path), "..", "..", "arm9.bin")
        if PLACEMENT_SIZES is None and os.path.exists(arm9):
            PLACEMENT_SIZES = find_placement_sizes(open(arm9, "rb").read())
        d = self.d
        n = struct.unpack_from("<I", d, 0)[0]
        self.ids = list(struct.unpack_from(f"<{n}H", d, 4))
        t = (4 + 2 * n + 3) & ~3
        self.table_off = t
        self.entries = [struct.unpack_from("<II", d, t + 8 * i) for i in range(n)]
        self.by_id = {aid: i for i, aid in enumerate(self.ids)}
        self.data_end = max(o + s for o, s in self.entries)

    def header(self, i):
        o, s = self.entries[i]
        flags, typ, usize = struct.unpack_from("<HHI", self.d, o)
        return flags, typ, usize

    def get(self, aid):
        i = self.by_id[aid]
        o, s = self.entries[i]
        flags, typ, usize = self.header(i)
        body = decompress(self.d[o + 8:o + s], flags & 0xF)
        return flags, typ, body, usize


def main():
    ver, cmd = sys.argv[1], sys.argv[2]
    a = Assets(f"build/{ver}/extract/files/game/assets.bin")
    if cmd == "list":
        for i, aid in enumerate(a.ids):
            o, s = a.entries[i]
            flags, typ, usize = a.header(i)
            print(f"0x{aid:04x} off=0x{o:07x} size=0x{s:06x} flags=0x{flags:04x} "
                  f"({COMP.get(flags & 0xF, '?')}) type=0x{typ:02x} unpacked=0x{usize:x}")
    elif cmd == "stats":
        st = {}
        bad = 0
        for i, aid in enumerate(a.ids):
            flags, typ, body, usize = a.get(aid)
            if len(body) + 8 != usize:
                bad += 1
            k = typ
            e = st.setdefault(k, [0, 0, {}, aid])
            e[0] += 1
            e[1] += usize
            magic = body[:4]
            key = magic.decode() if all(32 <= c < 127 for c in magic) else magic.hex()
            e[2][key] = e[2].get(key, 0) + 1
        for k in sorted(st):
            n, tot, mags, eg = st[k]
            top = sorted(mags.items(), key=lambda x: -x[1])[:4]
            print(f"type 0x{k:02x}: {n:4} assets, {tot:9} bytes unpacked, e.g. 0x{eg:04x}; first bytes {top}")
        print(f"size mismatches after decompression: {bad}")
        print(f"table covers 0x{a.data_end:x} of 0x{len(a.d):x} bytes "
              f"({len(a.d) - a.data_end} trailing bytes not in the table)")
    elif cmd == "classify":
        import collections
        c = collections.Counter()
        for i, aid in enumerate(a.ids):
            flags, typ, usize = a.header(i)
            if (flags & 0x7FF0) or (flags & 0xF) not in COMP or usize == 0:
                c[("-", "headerless")] += 1
                continue
            _, _, body, _ = a.get(aid)
            c[(f"0x{typ:02x}", classify(typ, body))] += 1
        for (t, k), n in sorted(c.items()):
            print(f"type {t:>4}  {k:16} {n:5}")
    elif cmd == "models":
        tri = vtx = n = 0
        for i, aid in enumerate(a.ids):
            flags, typ, usize = a.header(i)
            if typ not in (0x18, 0x63) or (flags & 0x7FF0):
                continue
            _, _, body, _ = a.get(aid)
            if classify(typ, body) != "model":
                continue
            m = model(body)
            nt = sum(len(x["faces"]) for x in m["meshes"])
            nv = sum(len(x["vertices"]) for x in m["meshes"])
            tri, vtx, n = tri + nt, vtx + nv, n + 1
            print(f"0x{aid:04x} meshes={len(m['meshes'])} nodes={m['nodes']} triangles={nt} "
                  f"vertices={nv} textures={len(m['textures'])}")
        print(f"{n} models, {tri} triangles, {vtx} vertices")
    elif cmd == "worlds":
        for i, aid in enumerate(a.ids):
            flags, typ, usize = a.header(i)
            if typ != 0x9A:
                continue
            w = world(a.get(aid)[2])
            nf = sum(len(x["faces"]) for x in w["segments"])
            nv = sum(len(x["vertices"]) for x in w["segments"])
            print(f"0x{aid:04x} segments={len(w['segments'])} triangles={nf} vertices={nv} "
                  f"textures={len(w['textures'])}")
    elif cmd == "dump":
        aid = int(sys.argv[3], 0)
        flags, typ, body, usize = a.get(aid)
        os.makedirs(os.path.dirname(sys.argv[4]) or ".", exist_ok=True)
        open(sys.argv[4], "wb").write(body)
        print(f"0x{aid:04x}: type 0x{typ:02x}, {len(body)} bytes")


if __name__ == "__main__":
    main()


# --- posing skinned models (Anim_SamplePose / Mtx_FromSRT order 0) ---------

def _rot_order0(ax, ay, az):
    """Rotation part of Mtx_FromSRT with order 0 (func_01FFB6B8): 3x3, row
    vectors (v' = v * M), angles in 20-bit units (0x100000 = 360 degrees)."""
    import math
    k = 2 * math.pi / 0x100000
    cx, sx = math.cos(ax * k), math.sin(ax * k)
    cy, sy = math.cos(ay * k), math.sin(ay * k)
    cz, sz = math.cos(az * k), math.sin(az * k)
    return [[cy * cz, cy * sz, -sy],
            [sx * sy * cz - cx * sz, sx * sy * sz + cx * cz, sx * cy],
            [cx * sy * cz + sx * sz, cx * sy * sz - sx * cz, cx * cy]]


def pose_matrices(anim, frame=0):
    """World matrices (4 rows x 3, row-vector convention) of every node for
    one frame of a decoded animation(): node record = (A translation,
    B rotation, C scale); local = S * R + T, world = local * parent."""
    out = [None] * anim["nodes"]
    pose = anim["poses"][frame]

    def mul(a, b):  # 4x3 * 4x3 (affine, row vectors)
        r = [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
        r.append([sum(a[3][k] * b[k][j] for k in range(3)) + b[3][j] for j in range(3)])
        return r

    def world(n):
        if out[n] is not None:
            return out[n]
        tr, rot, sc = pose[n]
        R = _rot_order0(*rot)
        local = [[R[i][j] * sc[i] / 4096 for j in range(3)] for i in range(3)] + [list(tr)]
        p = anim["parents"][n]
        out[n] = local if p is None else mul(local, world(p))
        return out[n]

    for n in range(anim["nodes"]):
        world(n)
    return out


def skin_vertex(v, mats):
    """Position of a skinned model vertex (x, y, z, node) under pose mats."""
    m = mats[v[3]] if v[3] < len(mats) else None
    if m is None:
        return v[:3]
    return tuple(v[0] * m[0][j] + v[1] * m[1][j] + v[2] * m[2][j] + m[3][j] for j in range(3))
