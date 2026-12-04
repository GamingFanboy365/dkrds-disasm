#!/usr/bin/env python3
"""Asset extractor: unpack your own Diddy Kong Racing DS ROM into usable files.

usage: tools/extract_assets.py <ver> [out_dir] [--only kinds]

Needs `make extract` first (reads build/<ver>/extract/). Writes to
`out_dir` (default `build/<ver>/assets/`):

  raw/<id>_<kind>.bin        every assets.bin entry, decompressed
  index.csv                  id, type, kind, stored/unpacked size, manifests
  textures/<id>_<n>.png      textures of texture bundles, models and worlds
  models/<id>.gltf           models (type 0x18/0x63): textures, the game's baked
                             vertex colours, skinned models posed with frame 0
                             of one of their animation clips; also .obj/.mtl
  models/<id>_animated.gltf  skinned models rigged (one joint per skeleton node)
                             with every animation clip that fits the rig as
                             glTF animations (played back at an assumed 30 fps)
  previews/<id>_front.png    model seen from the front (512x512)
  previews/<id>_views.png    front, three-quarter, side, back, from above
  previews/<id>_anim.gif     skinned models: the main clip, animated
  previews/<id>_anim.png     the same clip as a static sheet of 8 frames
  worlds/<id>.gltf           level geometry (type 0x9A) with vertex colours;
                             also .obj/.mtl, one group per segment
  text/<lang>.txt / .json    the language tables (0x030A-0x030F)
  placements/<id>.json       object placement lists (type, flags, position)
  palettes/<id>.png          palettes as colour swatches
  tiles/<id>.png             8bpp tile sets (grey ramp: palettes are chosen
                             at run time)
  sound/<bank>/<n>.wav       every sample of every wave archive
  sound/seq/<name>.sseq      music sequences (raw NitroSDK SSEQ)
  sprites/<id>.png           2D sprite cell sets (HUD, menus, title), every cell
                             side by side; <id>_<n>.png per cell; index.csv says
                             which palette was used and whether it came from
                             the code or is a guess
  metasprites/<id>.json      each sprite set as meta-sprites: every frame's
                             OBJs (hardware sprite pieces) with position,
                             shape/size and tile range, plus the frame's
                             bounding box
  metasprites/<id>/NN.png    each frame on one canvas shared by all frames
                             of the set, so they line up; the cross-hair
                             position is in the JSON (origin)
  metasprites/<id>.gif       the frames in order (the code steps them; the
                             data holds no timing: 100 ms per frame here)
  metasprites/<id>_layout.png  every frame at 4x with each OBJ outlined
  backgrounds/screenNN_bgL.png  every background layer of the game's BG
                             table (menus, T.T.'s screens, track overview
                             maps, title/ESRB, and the full scrolling map of
                             every course); <id>.png for tilemaps the table
                             does not list (sets guessed); index.csv
  files/                     the loose game files (2264/2265 as a PNG icon)

Formats are described in docs/formats.md. Nothing extracted here is
meant to be committed; it comes from your ROM.
"""
import csv
import json
import os
import struct
import sys
import math
import wave

sys.path.insert(0, os.path.dirname(__file__))
import assets as A  # noqa: E402
import modelview as MV  # noqa: E402

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    sys.exit("needs Pillow (pip install pillow)")

LANGS = {0x30A: "english", 0x30B: "french", 0x30C: "german", 0x30D: "italian",
         0x30E: "spanish", 0x30F: "japanese"}


# --- colours / textures -----------------------------------------------------

def bgr555(c):
    return ((c & 31) * 255 // 31, ((c >> 5) & 31) * 255 // 31, ((c >> 10) & 31) * 255 // 31)


def palette_rgb(data):
    return [bgr555(c) for c in struct.unpack_from(f"<{len(data) // 2}H", data)]


def render_sprite_cell(objs, bpp, pal):
    """One sprite cell as an RGBA image (colour 0 transparent, the first
    OBJ on top) plus its origin (the cell's (0, 0) inside the image)."""
    import numpy as np
    if not objs:
        return None, (0, 0)
    x0 = min(o[0] for o in objs)
    y0 = min(o[1] for o in objs)
    W = max(o[0] + o[2] for o in objs) - x0
    H = max(o[1] + o[3] for o in objs) - y0
    lut = np.zeros((256, 4), dtype=np.uint8)
    for i, c in enumerate(pal[:256]):
        lut[i] = (*c, 255)
    lut[0, 3] = 0
    out = np.zeros((H, W, 4), dtype=np.uint8)
    for x, y, w, h, d in reversed(objs):
        raw = np.frombuffer(d, dtype=np.uint8)
        if bpp == 4:
            raw = np.stack([raw & 15, raw >> 4], axis=-1).reshape(-1)
        need = w * h
        if len(raw) < need:
            raw = np.concatenate([raw, np.zeros(need - len(raw), dtype=np.uint8)])
        tiles = raw[:need].reshape(h // 8, w // 8, 8, 8).transpose(0, 2, 1, 3).reshape(h, w)
        rgba = lut[tiles]
        sub = out[y - y0:y - y0 + h, x - x0:x - x0 + w]
        m = rgba[..., 3] > 0
        sub[m] = rgba[m]
    return Image.fromarray(out, "RGBA"), (-x0, -y0)


SHAPES = {(8, 8): (0, 0), (16, 16): (0, 1), (32, 32): (0, 2), (64, 64): (0, 3),
          (16, 8): (1, 0), (32, 8): (1, 1), (32, 16): (1, 2), (64, 32): (1, 3),
          (8, 16): (2, 0), (8, 32): (2, 1), (16, 32): (2, 2), (32, 64): (2, 3)}


def export_metasprites(aid, sc, pal, palinfo, out):
    """One sprite set as meta-sprites: JSON layout, aligned frames, GIF and
    an outlined 4x layout sheet."""
    frames = [c["objs"] for c in sc["cells"]]
    allobjs = [o for f in frames for o in f]
    if not allobjs:
        return
    X0 = min(o[0] for o in allobjs)
    Y0 = min(o[1] for o in allobjs)
    X1 = max(o[0] + o[2] for o in allobjs)
    Y1 = max(o[1] + o[3] for o in allobjs)
    W, H = X1 - X0, Y1 - Y0
    meta = {"id": f"0x{aid:04X}", "bpp": sc["bpp"], "palette": palinfo, "frame_count": len(frames),
            "canvas": {"width": W, "height": H, "origin": [-X0, -Y0]}, "frames": []}
    d = os.path.join(out, f"{aid:04x}")
    os.makedirs(d, exist_ok=True)
    canv, sheets = [], []
    for k, objs in enumerate(frames):
        tile, olist = 0, []
        for x, y, w, h, data in objs:
            shape, size = SHAPES.get((w, h), (None, None))
            ntiles = w * h // 64
            olist.append({"x": x, "y": y, "w": w, "h": h, "shape": shape, "size": size,
                          "first_tile": tile, "tiles": ntiles})
            tile += ntiles
        fr = {"index": k, "objs": olist}
        img, org = render_sprite_cell(objs, sc["bpp"], pal)
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if img is not None:
            fx, fy = min(o[0] for o in objs), min(o[1] for o in objs)
            fr["bbox"] = [fx, fy, fx + img.width, fy + img.height]
            c.paste(img, (fx - X0, fy - Y0))
        meta["frames"].append(fr)
        c.save(os.path.join(d, f"{k:02d}.png"))
        canv.append(c)
        big = c.resize((W * 4, H * 4), Image.NEAREST)
        bg = Image.new("RGBA", big.size, (64, 64, 64, 255))
        bg.alpha_composite(big)
        dr = ImageDraw.Draw(bg)
        for o in olist:
            x, y = (o["x"] - X0) * 4, (o["y"] - Y0) * 4
            dr.rectangle([x, y, x + o["w"] * 4 - 1, y + o["h"] * 4 - 1], outline=(255, 64, 64, 255))
        ox, oy = -X0 * 4, -Y0 * 4
        dr.line([ox - 6, oy, ox + 6, oy], fill=(64, 255, 64, 255))
        dr.line([ox, oy - 6, ox, oy + 6], fill=(64, 255, 64, 255))
        dr.text((2, 1), str(k), fill=(255, 255, 255, 255))
        sheets.append(bg)
    sw = sum(b.width + 4 for b in sheets)
    sheet = Image.new("RGBA", (sw, H * 4), (24, 24, 24, 255))
    x = 0
    for b in sheets:
        sheet.paste(b, (x, 0))
        x += b.width + 4
    sheet.save(os.path.join(out, f"{aid:04x}_layout.png"))
    if len(canv) > 1:
        bgc = (255, 0, 255, 0)
        gif = []
        for c in canv:
            f = Image.new("RGBA", c.size, bgc)
            f.alpha_composite(c)
            gif.append(f)
        gif[0].save(os.path.join(out, f"{aid:04x}.gif"), save_all=True, append_images=gif[1:],
                    duration=100, loop=0, disposal=2)
    with open(os.path.join(out, f"{aid:04x}.json"), "w") as f:
        json.dump(meta, f, indent=1)


def background_chains(kinds, use):
    """tilemap id -> (metatile set, tile set, palette) for the 256x192-style
    backgrounds: tilemap -> metatiles (4x4 tile entries, 32 px blocks) ->
    4bpp tile set -> 16x16-colour palette. Nothing in the data links them,
    so they are matched by index ranges and shared level manifests: first
    the usual layout (metatiles = id - 1, tiles = id + 1), else the nearest
    sets whose sizes fit. Tilemaps preceded by a 48-byte block set (the
    big per-course maps) are left out: that format is not decoded yet."""
    import numpy as np
    body = {aid: b for aid, k, b in kinds}
    kind = {aid: k for aid, k, b in kinds}
    cnt = {aid: struct.unpack_from("<I", b, 0)[0] for aid, k, b in kinds if k == "metatiles"}
    pal512 = sorted(aid for aid, k, b in kinds if k == "palette" and len(b) == 512)

    def share(x, y):
        return bool(set(use.get(x, [])) & set(use.get(y, []))) or not use.get(x)

    def maxtile(m):
        return int((np.frombuffer(body[m][4:4 + 32 * cnt[m]], dtype=np.uint16) & 0x3FF).max())

    out = {}
    for t in sorted(aid for aid, k, b in kinds if k == "tilemap"):
        if kind.get(t - 1) == "blocks48":
            continue
        W, H = struct.unpack_from("<HH", body[t], 0)
        top = int(np.frombuffer(body[t][4:4 + 2 * W * H], dtype=np.uint16).max())
        found = None
        if t - 1 in cnt and t + 1 in cnt and cnt[t - 1] > top and cnt[t + 1] > maxtile(t - 1):
            found = (t - 1, t + 1, "layout")
        else:
            for _, m in sorted((abs(m - t), m) for m in cnt if cnt[m] > top and share(t, m))[:6]:
                mt = maxtile(m)
                ss = sorted((abs(s - t), s) for s in cnt if s != m and cnt[s] > mt and share(t, s))
                if ss:
                    found = (m, ss[0][1], "nearest")
                    break
        if found and pal512:
            m, s_, how = found
            p = t + 2 if (t + 2) in pal512 else min(pal512, key=lambda q: (not share(t, q), abs(q - s_)))
            out[t] = (m, s_, p, how)
    return out


def render_background(tm, mt, ts, pal, bpp=4):
    """Tilemap of metatile indices -> RGBA image (colour 0 transparent, as
    on the hardware, where it shows the layers below). Metatiles are 4x4 tiles
    (32x32 px). Two metatile formats: 32-byte entries of BG tile entries
    (bits 0-9 tile, 10 h-flip, 11 v-flip, 12-15 palette), or the 48-byte
    split form used by the scrolling course maps (16 u16 tile numbers,
    then 16 attribute bytes that the game shifts left by 10). Tile sets are
    4bpp (32 bytes a tile) or 8bpp (64 bytes, one 256-colour palette)."""
    import numpy as np
    W, H = struct.unpack_from("<HH", tm, 0)
    idx = np.frombuffer(tm[4:4 + 2 * W * H], dtype=np.uint16).reshape(H, W)
    nm = struct.unpack_from("<I", mt, 0)[0]
    if len(mt) == 4 + 48 * nm:
        tnum = np.frombuffer(mt[4:4 + 32 * nm], dtype=np.uint16).reshape(nm, 16).astype(np.int64)
        attr = np.frombuffer(mt[4 + 32 * nm:4 + 48 * nm], dtype=np.uint8).reshape(nm, 16).astype(np.int64) << 10
    else:
        e = np.frombuffer(mt[4:4 + 32 * nm], dtype=np.uint16).reshape(nm, 16).astype(np.int64)
        tnum, attr = e & 0x3FF, e & 0xFC00
    nt = struct.unpack_from("<I", ts, 0)[0]
    if bpp == 8:
        T = np.frombuffer(ts[4:4 + 64 * nt], dtype=np.uint8).reshape(-1, 8, 8)
    else:
        raw = np.frombuffer(ts[4:4 + 32 * nt], dtype=np.uint8)
        T = np.stack([raw & 15, raw >> 4], axis=-1).reshape(-1, 8, 8)
    P = np.zeros((256, 3), dtype=np.uint8)
    P[:min(len(pal), 256)] = pal[:256]
    img = np.zeros((H * 32, W * 32, 4), dtype=np.uint8)
    for y in range(H):
        for x in range(W):
            m = idx[y, x] % nm
            for k in range(16):
                t = T[tnum[m, k] % len(T)]
                a_ = attr[m, k]
                if a_ & 0x400:
                    t = t[:, ::-1]
                if a_ & 0x800:
                    t = t[::-1]
                ty, tx = (y * 4 + k // 4) * 8, (x * 4 + k % 4) * 8
                img[ty:ty + 8, tx:tx + 8, :3] = P[t if bpp == 8 else ((a_ >> 12) & 15) * 16 + t]
                img[ty:ty + 8, tx:tx + 8, 3] = np.where(t == 0, 0, 255)  # colour 0 is transparent
    return Image.fromarray(img, "RGBA")


def bg_table(ver):
    """The game's background table in ARM9 (USA 0x0209BC4C, EUR 0x0209E540;
    looked up by func_0205A530): 0x44-byte records {u16 id, s16 palette
    asset, 4 x layer {u8 flags, u8 ?, s16 metatiles, s16 tiles, s16
    tilemap, u32, s16, s16}}, ending with id 0x5C. Layer flags: bit 0
    enabled, 0x20 8bpp tiles, 0x80 no assets (drawn at run time).
    Returns [(id, palette, [(layer, flags, metatiles, tiles, tilemap)])]."""
    b = open(f"build/{ver}/extract/arm9.bin", "rb").read()
    for s in range(0, len(b) - 0x200, 2):
        if b[s:s + 2] == b"\0\0" and all(struct.unpack_from("<H", b, s + 0x44 * k)[0] == k for k in range(1, 6)):
            break
    else:
        return []
    out = []
    while True:
        rid, pal = struct.unpack_from("<Hh", b, s)
        if rid == 0x5C:
            return out
        layers = []
        for L in range(4):
            f, _, ma, ti, tm = struct.unpack_from("<BBhhh", b, s + 4 + 16 * L)
            if f & 1 and not f & 0x80:
                layers.append((L, f, ma, ti, tm))
        out.append((rid, pal, layers))
        s += 0x44


def sprite_palette_table(ver, a, kinds):
    """sprite id -> (palette id, how): pairs from the code or the data tables
    (config/<ver>/sprite_palettes.txt, tools/sprite_palettes.py), else the
    first palette after the sprite with the right size for its depth
    (16 colours for 4bpp, 256 for 8bpp) -- a guess, right about half the
    time when checked against the known pairs."""
    known = {}
    path = f"config/{ver}/sprite_palettes.txt"
    if os.path.exists(path):
        for ln in open(path):
            if ln.strip() and not ln.startswith("#"):
                f = ln.split()
                known.setdefault(int(f[0], 16), (int(f[1], 16), f[2] if len(f) > 2 else "code"))
    pals = sorted((aid, len(body)) for aid, kind, body in kinds if kind == "palette")
    out = {}
    for aid, kind, body in kinds:
        if kind not in ("sprite-cells", "sprite-cells8"):
            continue
        if aid in known:
            out[aid] = known[aid]
            continue
        want = 512 if body[3] else 32
        out[aid] = next(((p, "guess") for p, n in pals if p > aid and n == want), (None, "none"))
    return out


def decode_texture(t, pal):
    """DS texture formats 1-4, 6, 7 -> RGBA Image (None if not decodable)."""
    w, h, fmt, d = t["width"], t["height"], t["format"], t["data"]
    if not w or not h or not d:
        return None
    px = []
    if fmt == 7:
        for c in struct.unpack_from(f"<{w * h}H", d):
            px.append(bgr555(c) + (255 if c & 0x8000 else 0,))
        img = Image.new("RGBA", (w, h))
        img.putdata(px)
        return set_wrap(img, t["flags"])
    if pal is None:
        return None
    # bit 4 of the bundle flags = colour 0 transparent (TEXIMAGE_PARAM bit 29);
    # magenta (the artists' key colour) is treated as transparent as well
    key = bool(t["flags"] & 0x10) or pal[0] == (255, 0, 255)
    if fmt in (2, 3, 4):
        bpp = {2: 2, 3: 4, 4: 8}[fmt]
        mask = (1 << bpp) - 1
        for i in range(w * h):
            bit = i * bpp
            v = (d[bit >> 3] >> (bit & 7)) & mask
            c = pal[v] if v < len(pal) else (255, 0, 255)
            px.append(c + (0 if (v == 0 and key) else 255,))
    elif fmt == 1:  # A3I5
        for v in d[:w * h]:
            c = pal[v & 31] if (v & 31) < len(pal) else (255, 0, 255)
            px.append(c + ((v >> 5) * 255 // 7,))
    elif fmt == 6:  # A5I3
        for v in d[:w * h]:
            c = pal[v & 7] if (v & 7) < len(pal) else (255, 0, 255)
            px.append(c + ((v >> 3) * 255 // 31,))
    else:
        return None
    img = Image.new("RGBA", (w, h))
    img.putdata(px[:w * h])
    return set_wrap(img, t["flags"])


def set_wrap(img, flags):
    """Texture flags bits 0-3 = repeat S, repeat T, flip S, flip T (as the
    hardware's TEXIMAGE_PARAM bits 16-19); without repeat the DS clamps."""
    if img is not None:
        img.info["wrap"] = tuple("mirror" if flags & (4 << k) and flags & (1 << k) else
                                 "repeat" if flags & (1 << k) else "clamp" for k in (0, 1))
    return img


class TexStore:
    """Writes each distinct texture once; palettes looked up by hash."""

    def __init__(self, out):
        self.out = out
        self.pals = {}
        self.done = {}
        os.makedirs(out, exist_ok=True)

    def add_palettes(self, pals):
        for p in pals:
            self.pals.setdefault(p["hash"], palette_rgb(p["data"]))

    def write(self, aid, n, t, local_pals):
        key = (t["hash"], t["palette"])
        if key in self.done:
            return self.done[key]
        pal = None
        for p in local_pals:
            if p["hash"] == t["palette"]:
                pal = palette_rgb(p["data"])
        if pal is None:
            pal = self.pals.get(t["palette"])
        img = decode_texture(t, pal)
        name = None
        if img is not None:
            name = f"{aid:04x}_{n}_{t['hash']:08x}.png"
            img.save(os.path.join(self.out, name))
        self.done[key] = name
        return name


# --- 3D -----------------------------------------------------------------------

def write_mtl(path, texnames, rel):
    with open(path, "w") as f:
        for i, n in enumerate(texnames):
            f.write(f"newmtl tex{i}\n")
            if n:
                f.write(f"map_Kd {rel}/{n}\n")
        f.write("newmtl untextured\nKd 1 1 1\n")


def export_model(aid, m, store, out, mats=None):
    names = [store.write(aid, i, t, m["palettes"]) for i, t in enumerate(m["textures"])]
    for i, an in enumerate(m.get("texanims", [])):  # eye-blink etc. frames
        for k, t in enumerate(an["frames"]):
            store.write(aid, f"anim{i}f{k}", t, m["palettes"])
    base = os.path.join(out, f"{aid:04x}")
    write_mtl(base + ".mtl", names, "../textures")
    sizes = [(t["width"] or 1, t["height"] or 1) for t in m["textures"]]
    with open(base + ".obj", "w") as f:
        f.write(f"# Diddy Kong Racing DS model 0x{aid:04X} ({m['nodes']} skeleton nodes)\n")
        f.write(f"mtllib {aid:04x}.mtl\n")
        vbase = 1
        vtn = 1
        posed = [[A.skin_vertex(v, mats) if (mats and len(v) > 3) else v[:3] for v in mesh["vertices"]]
                 for mesh in m["meshes"]]
        allp = [p for ps in posed for p in ps] or [(0, 0, 0)]
        ctr = [sum(p[k] for p in allp) / len(allp) for k in range(3)]
        span = max(max(p[k] for p in allp) - min(p[k] for p in allp) for k in range(3)) or 1
        for k, mesh in enumerate(m["meshes"]):
            f.write(f"o mesh{k}" + (" (decal)" if mesh["flags"] & 2 else "") + "\n")
            for v in posed[k]:
                if mesh["flags"] & 2:  # lift decals (eyes) off the coplanar face so they don't z-fight
                    d = [v[j] - ctr[j] for j in range(3)]
                    ln = sum(x * x for x in d) ** 0.5 or 1
                    v = [v[j] + d[j] / ln * 0.004 * span for j in range(3)]
                f.write(f"v {v[0] / 4096:.5f} {v[1] / 4096:.5f} {v[2] / 4096:.5f}\n")
            cur = None
            for tex, idx, _col, uv in mesh["faces"]:
                mat = f"tex{tex}" if tex is not None and tex < len(names) else "untextured"
                if mat != cur:
                    f.write(f"usemtl {mat}\n")
                    cur = mat
                for u, v in uv:
                    f.write(f"vt {u / 4096:.5f} {1 - v / 4096:.5f}\n")
                a, b, c = (vbase + i for i in idx)
                f.write(f"f {a}/{vtn} {b}/{vtn + 1} {c}/{vtn + 2}\n")
                vtn += 3
            vbase += len(mesh["vertices"])


def export_world(aid, w, store, out):
    names = [store.write(aid, i, t, w["palettes"]) for i, t in enumerate(w["textures"])]
    sizes = [(t["width"] or 1, t["height"] or 1) for t in w["textures"]]
    base = os.path.join(out, f"{aid:04x}")
    write_mtl(base + ".mtl", names, "../textures")
    with open(base + ".obj", "w") as f:
        f.write(f"# Diddy Kong Racing DS level geometry 0x{aid:04X}, {len(w['segments'])} segments\n")
        f.write(f"mtllib {aid:04x}.mtl\n")
        vbase = 1
        vtbase = 1
        for k, s in enumerate(w["segments"]):
            f.write(f"g segment{k}\n")
            for v in s["vertices"]:
                f.write(f"v {v[0] / 4096:.5f} {v[1] / 4096:.5f} {v[2] / 4096:.5f}\n")
            # UVs are in texels x 16 (the hardware's 12.4 format); scale per face texture
            cur = None
            for fc in s["faces"]:
                tex = fc["texture"]
                tw, th = sizes[tex] if tex is not None and tex < len(sizes) else (1, 1)
                mat = f"tex{tex}" if tex is not None and tex < len(names) else "untextured"
                if mat != cur:
                    f.write(f"usemtl {mat}\n")
                    cur = mat
                vt = []
                for i in fc["uv"]:
                    u, v = s["uvs"][i] if i < len(s["uvs"]) else (0, 0)
                    f.write(f"vt {u / (16 * tw):.5f} {1 - v / (16 * th):.5f}\n")
                    vt.append(vtbase)
                    vtbase += 1
                a, b, c = (vbase + i for i in fc["v"])
                f.write(f"f {a}/{vt[0]} {b}/{vt[1]} {c}/{vt[2]}\n")
            vbase += len(s["vertices"])


# --- sound ----------------------------------------------------------------

IMA_STEP = [7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45,
            50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230,
            253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963,
            1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327,
            3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487,
            12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767]
IMA_IDX = [-1, -1, -1, -1, 2, 4, 6, 8]


def ima_decode(d):
    s, idx = struct.unpack_from("<hB", d, 0)
    out = []
    for byte in d[4:]:
        for nib in (byte & 15, byte >> 4):
            step = IMA_STEP[idx]
            diff = step >> 3
            if nib & 1:
                diff += step >> 2
            if nib & 2:
                diff += step >> 1
            if nib & 4:
                diff += step
            s = max(-32768, min(32767, s - diff if nib & 8 else s + diff))
            idx = max(0, min(88, idx + IMA_IDX[nib & 7]))
            out.append(s)
    return out


def export_sound(ver, out):
    sys.path.insert(0, os.path.dirname(__file__))
    import sdat as S
    s = S.Sdat(f"build/{ver}/extract/files/game/sound_data.sdat")
    n_wav = 0
    for wi, wname in enumerate(s.names["wavearc"]):
        fid = struct.unpack_from("<H", s.d, s.info_recs["wavearc"][wi])[0]
        off, size = s.files[fid]
        b = s.d[off:off + size]
        cnt = struct.unpack_from("<I", b, 0x38)[0]
        offs = struct.unpack_from(f"<{cnt}I", b, 0x3C)
        d = os.path.join(out, wname or f"wavearc{wi}")
        os.makedirs(d, exist_ok=True)
        for i, o in enumerate(offs):
            end = offs[i + 1] if i + 1 < cnt else len(b)
            typ, loop, rate, _time, _ls, _ll = struct.unpack_from("<BBHHHI", b, o)
            data = b[o + 12:end]
            if typ == 0:
                pcm = [((x ^ 0x80) - 128) * 256 for x in data]
            elif typ == 1:
                pcm = list(struct.unpack_from(f"<{len(data) // 2}h", data))
            elif typ == 2:
                pcm = ima_decode(data)
            else:
                continue
            with wave.open(os.path.join(d, f"{i:03d}.wav"), "wb") as wv:
                wv.setnchannels(1)
                wv.setsampwidth(2)
                wv.setframerate(rate)
                wv.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
            n_wav += 1
    sd = os.path.join(out, "seq")
    os.makedirs(sd, exist_ok=True)
    for i, nm in enumerate(s.names["seq"]):
        info = s.seq(i)
        off, size = s.files[info["file"]]
        open(os.path.join(sd, f"{nm or i}.sseq"), "wb").write(s.d[off:off + size])
    return n_wav, len(s.names["seq"])



# --- posing, previews and glTF ----------------------------------------------

def model_textures(m, store):
    out = []
    for t in m["textures"]:
        pal = None
        for p in m["palettes"]:
            if p["hash"] == t["palette"]:
                pal = palette_rgb(p["data"])
        if pal is None:
            pal = store.pals.get(t["palette"])
        out.append(decode_texture(t, pal))
    return out


def model_tris(m, texs, mats=None):
    """Triangles for modelview/glTF: posed positions (/4096), UVs, colours."""
    out = []
    for mesh in m["meshes"]:
        P = [(A.skin_vertex(v, mats) if (mats and len(v) > 3) else v[:3]) for v in mesh["vertices"]]
        decal = bool(mesh["flags"] & 2)  # eyes etc.: drawn on top of coplanar base polys
        for tex, idx, col, uv in mesh["faces"]:
            T = texs[tex] if tex is not None and tex < len(texs) else None
            out.append((tuple(tuple(c / 4096 for c in P[i]) for i in idx),
                        tuple((x / 4096, y / 4096) for x, y in uv) if T is not None else None,
                        tuple(bgr555(c) for c in col), T, decal))
    return out


def lift_decals(tris, amount=0.004):
    """Copy of `tris` with decal triangles nudged off the surface they sit
    on (away from the model centre), so viewers without the DS's decal
    depth mode don't z-fight them away. For glTF/OBJ export only."""
    pts = [p for t in tris for p in t[0]]
    if not pts:
        return tris
    ctr = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
    span = max(max(p[k] for p in pts) - min(p[k] for p in pts) for k in range(3)) or 1.0
    out = []
    for t in tris:
        if len(t) < 5 or not t[4]:
            out.append(t)
            continue
        a, b, c = t[0]
        u = [b[k] - a[k] for k in range(3)]
        v = [c[k] - a[k] for k in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        ln = sum(x * x for x in n) ** 0.5 or 1.0
        mid = [(a[k] + b[k] + c[k]) / 3 for k in range(3)]
        if sum(n[k] * (mid[k] - ctr[k]) for k in range(3)) < 0:
            ln = -ln
        d = [n[k] / ln * amount * span for k in range(3)]
        out.append((tuple(tuple(p[k] + d[k] for k in range(3)) for p in t[0]),) + tuple(t[1:]))
    return out


def world_tris(w, texs):
    out = []
    for s in w["segments"]:
        for fc in s["faces"]:
            tex = fc["texture"]
            T = texs[tex] if tex is not None and tex < len(texs) else None
            uv = None
            if T is not None:
                uv = tuple((s["uvs"][i][0] / (16 * T.width), s["uvs"][i][1] / (16 * T.height))
                           if i < len(s["uvs"]) else (0, 0) for i in fc["uv"])
            cols = tuple(bgr555(s["colours"][i]) if i < len(s["colours"]) else (255, 255, 255)
                         for i in fc["c"])
            out.append((tuple(tuple(c / 4096 for c in s["vertices"][i]) for i in fc["v"]), uv, cols, T))
    return out


def write_gltf(path, tris):
    """Self-contained glTF 2.0: one primitive per texture, per-corner
    vertices with COLOR_0 (the game's baked lighting) and alpha-masked
    textures embedded as PNG."""
    import base64
    import io
    groups = {}
    for t in tris:
        groups.setdefault(id(t[3]) if t[3] is not None else None, []).append(t)
    buf = bytearray()
    accessors, views, meshes_prims, images, textures, materials, samplers = [], [], [], [], [], [], []

    def add_view(data, target):
        while len(buf) % 4:
            buf.append(0)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(data), "target": target})
        buf.extend(data)
        return len(views) - 1

    for key, ts in groups.items():
        pos, uv, col = [], [], []
        for p, u, c, *_ in ts:
            for k in range(3):
                pos.extend(p[k])
                uv.extend(u[k] if u else (0.0, 0.0))
                col.extend(x / 255 for x in c[k])
        n = len(pos) // 3
        vp = add_view(struct.pack(f"<{len(pos)}f", *pos), 34962)
        mnp = [min(pos[i::3]) for i in range(3)]
        mxp = [max(pos[i::3]) for i in range(3)]
        accessors.append({"bufferView": vp, "componentType": 5126, "count": n, "type": "VEC3",
                          "min": mnp, "max": mxp})
        ap = len(accessors) - 1
        vc = add_view(struct.pack(f"<{len(col)}f", *col), 34962)
        accessors.append({"bufferView": vc, "componentType": 5126, "count": n, "type": "VEC3"})
        ac = len(accessors) - 1
        attrs = {"POSITION": ap, "COLOR_0": ac}
        mat = {"pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1},
               "doubleSided": True, "extensions": {"KHR_materials_unlit": {}}}
        tex = ts[0][3]
        if tex is not None:
            vu = add_view(struct.pack(f"<{len(uv)}f", *uv), 34962)
            accessors.append({"bufferView": vu, "componentType": 5126, "count": n, "type": "VEC2"})
            attrs["TEXCOORD_0"] = len(accessors) - 1
            png = io.BytesIO()
            tex.save(png, "PNG")
            images.append({"uri": "data:image/png;base64," + base64.b64encode(png.getvalue()).decode()})
            wrapc = {"repeat": 10497, "mirror": 33648, "clamp": 33071}
            ws, wt = tex.info.get("wrap", ("repeat", "repeat"))
            samplers.append({"magFilter": 9728, "minFilter": 9728, "wrapS": wrapc[ws], "wrapT": wrapc[wt]})
            textures.append({"source": len(images) - 1, "sampler": len(samplers) - 1})
            mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(textures) - 1}
            mat["alphaMode"] = "BLEND" if all(len(t) > 4 and t[4] for t in ts) else "MASK"
        materials.append(mat)
        meshes_prims.append({"attributes": attrs, "material": len(materials) - 1})
    g = {"asset": {"version": "2.0", "generator": "dkrds-disasm extract_assets.py"},
         "extensionsUsed": ["KHR_materials_unlit"],
         "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
         "meshes": [{"primitives": meshes_prims}],
         "buffers": [{"byteLength": len(buf),
                      "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(buf)).decode()}],
         "bufferViews": views, "accessors": accessors, "materials": materials,
         "samplers": samplers or [{"magFilter": 9728, "minFilter": 9728}]}
    if images:
        g["images"], g["textures"] = images, textures
    json.dump(g, open(path, "w"))


def _mat3_to_quat(m):
    """Quaternion (x, y, z, w) of a 3x3 rotation matrix (column vectors)."""
    t = m[0][0] + m[1][1] + m[2][2]
    if t > 0:
        r = (1 + t) ** 0.5 * 2
        return ((m[2][1] - m[1][2]) / r, (m[0][2] - m[2][0]) / r, (m[1][0] - m[0][1]) / r, r / 4)
    if m[0][0] > m[1][1] and m[0][0] > m[2][2]:
        r = (1 + m[0][0] - m[1][1] - m[2][2]) ** 0.5 * 2
        return (r / 4, (m[0][1] + m[1][0]) / r, (m[0][2] + m[2][0]) / r, (m[2][1] - m[1][2]) / r)
    if m[1][1] > m[2][2]:
        r = (1 + m[1][1] - m[0][0] - m[2][2]) ** 0.5 * 2
        return ((m[0][1] + m[1][0]) / r, r / 4, (m[1][2] + m[2][1]) / r, (m[0][2] - m[2][0]) / r)
    r = (1 + m[2][2] - m[0][0] - m[1][1]) ** 0.5 * 2
    return ((m[0][2] + m[2][0]) / r, (m[1][2] + m[2][1]) / r, r / 4, (m[1][0] - m[0][1]) / r)


def node_trs(anim, frame):
    """glTF translation / rotation / scale of every node for one frame.
    The game's local matrix is S * R (row vectors) plus a translation row;
    in column-vector form that is T * R^T * S, i.e. glTF TRS with the
    rotation R^T."""
    out = []
    for tr, rot, sc in anim["poses"][frame]:
        R = A._rot_order0(*rot)
        Rt = [[R[j][i] for j in range(3)] for i in range(3)]
        out.append((tuple(x / 4096 for x in tr), _mat3_to_quat(Rt), tuple(x / 4096 for x in sc)))
    return out


FPS = 30  # assumed playback rate (one clip frame per game frame at 30 fps)


def write_gltf_skinned(path, m, texs, clips):
    """Rigged glTF: one joint per skeleton node (hierarchy from the clip),
    every vertex bound to its node with weight 1 (the game's vertices are
    stored in node space, so the inverse bind matrices are identity), and
    one glTF animation per clip in `clips` [(name, animation())]. The rest
    pose is frame 0 of the first clip. Decal meshes are lifted along their
    face normals in node space, as in the static export."""
    import base64
    import io
    first = clips[0][1]
    nn = first["nodes"]
    buf = bytearray()
    accessors, views, prims, images, textures, materials, samplers = [], [], [], [], [], [], []

    def add_view(data, target=None):
        while len(buf) % 4:
            buf.append(0)
        v = {"buffer": 0, "byteOffset": len(buf), "byteLength": len(data)}
        if target:
            v["target"] = target
        views.append(v)
        buf.extend(data)
        return len(views) - 1

    def add_acc(fmt, vals, ctype, typ, count, minmax=False):
        a = {"bufferView": add_view(struct.pack(f"<{len(vals)}{fmt}", *vals), None if minmax == "anim" else 34962),
             "componentType": ctype, "count": count, "type": typ}
        if minmax is True or minmax == "anim":
            w = {"SCALAR": 1, "VEC3": 3}.get(typ)
            if w:
                a["min"] = [min(vals[i::w]) for i in range(w)]
                a["max"] = [max(vals[i::w]) for i in range(w)]
        accessors.append(a)
        return len(accessors) - 1

    groups = {}
    for mesh in m["meshes"]:
        V = mesh["vertices"]
        decal = bool(mesh["flags"] & 2)
        for tex, idx, col, uv in mesh["faces"]:
            T = texs[tex] if tex is not None and tex < len(texs) else None
            P = [list(V[i][:3]) for i in idx]
            if decal:
                u = [P[1][k] - P[0][k] for k in range(3)]
                v = [P[2][k] - P[0][k] for k in range(3)]
                nrm = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
                ln = sum(x * x for x in nrm) ** 0.5 or 1
                node = V[idx[0]][3]
                pts = [w[:3] for w in V if w[3] == node] or [(0, 0, 0)]
                ctr = [sum(q[k] for q in pts) / len(pts) for k in range(3)]
                mid = [sum(q[k] for q in P) / 3 for k in range(3)]
                if sum(nrm[k] * (mid[k] - ctr[k]) for k in range(3)) < 0:
                    ln = -ln
                P = [[q[k] + nrm[k] / ln * 6 for k in range(3)] for q in P]
            groups.setdefault(id(T) if T is not None else None, (T, decal, []))[2].append(
                (P, uv if T is not None else None, col, [min(V[i][3], nn - 1) for i in idx]))
    for T, decal, fs in groups.values():
        pos, uvs, cols, joints = [], [], [], []
        for P, uv, col, nodes in fs:
            for k in range(3):
                pos.extend(x / 4096 for x in P[k])
                uvs.extend((uv[k][0] / 4096, uv[k][1] / 4096) if uv else (0.0, 0.0))
                cols.extend(x / 255 for x in bgr555(col[k]))
                joints.extend((nodes[k], 0, 0, 0))
        n = len(pos) // 3
        attrs = {"POSITION": add_acc("f", pos, 5126, "VEC3", n, True),
                 "COLOR_0": add_acc("f", cols, 5126, "VEC3", n),
                 "JOINTS_0": add_acc("H", joints, 5123, "VEC4", n),
                 "WEIGHTS_0": add_acc("f", [1.0, 0.0, 0.0, 0.0] * n, 5126, "VEC4", n)}
        mat = {"pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1},
               "doubleSided": True, "extensions": {"KHR_materials_unlit": {}}}
        if T is not None:
            attrs["TEXCOORD_0"] = add_acc("f", uvs, 5126, "VEC2", n)
            png = io.BytesIO()
            T.save(png, "PNG")
            images.append({"uri": "data:image/png;base64," + base64.b64encode(png.getvalue()).decode()})
            wrapc = {"repeat": 10497, "mirror": 33648, "clamp": 33071}
            ws, wt = T.info.get("wrap", ("repeat", "repeat"))
            samplers.append({"magFilter": 9728, "minFilter": 9728, "wrapS": wrapc[ws], "wrapT": wrapc[wt]})
            textures.append({"source": len(images) - 1, "sampler": len(samplers) - 1})
            mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(textures) - 1}
            mat["alphaMode"] = "BLEND" if decal else "MASK"
        materials.append(mat)
        prims.append({"attributes": attrs, "material": len(materials) - 1})
    rest = node_trs(first, 0)
    nodes = []
    for i in range(nn):
        t, r, sc = rest[i]
        nodes.append({"name": f"node{i}", "translation": list(t), "rotation": list(r), "scale": list(sc)})
    for i, p in enumerate(first["parents"]):
        if p is not None:
            nodes[p].setdefault("children", []).append(i)
    roots = [i for i, p in enumerate(first["parents"]) if p is None]
    nodes.append({"name": "mesh", "mesh": 0, "skin": 0})
    anims = []
    for name, an in clips:
        times = [f / FPS for f in range(an["frames"])]
        tacc = add_acc("f", times, 5126, "SCALAR", len(times), "anim")
        trs = [node_trs(an, f) for f in range(an["frames"])]
        smp, chans = [], []
        for j in range(nn):
            T_, R_, S_ = [], [], []
            prev = None
            for fr in trs:
                q = fr[j][1]
                if prev is not None and sum(a * b for a, b in zip(q, prev)) < 0:
                    q = tuple(-x for x in q)  # keep the quaternion path continuous
                prev = q
                T_.extend(fr[j][0])
                R_.extend(q)
                S_.extend(fr[j][2])
            for path_, vals, typ in (("translation", T_, "VEC3"), ("rotation", R_, "VEC4"), ("scale", S_, "VEC3")):
                o = add_acc("f", vals, 5126, typ, len(times), None)
                views[accessors[o]["bufferView"]].pop("target", None)
                smp.append({"input": tacc, "output": o, "interpolation": "LINEAR"})
                chans.append({"sampler": len(smp) - 1, "target": {"node": j, "path": path_}})
        anims.append({"name": name, "samplers": smp, "channels": chans})
    g = {"asset": {"version": "2.0", "generator": "dkrds-disasm extract_assets.py"},
         "extensionsUsed": ["KHR_materials_unlit"],
         "scene": 0, "scenes": [{"nodes": roots + [nn]}], "nodes": nodes,
         "meshes": [{"primitives": prims}], "skins": [{"joints": list(range(nn))}],
         "animations": anims,
         "buffers": [{"byteLength": len(buf),
                      "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(buf)).decode()}],
         "bufferViews": views, "accessors": accessors, "materials": materials,
         "samplers": samplers or [{"magFilter": 9728, "minFilter": 9728}]}
    if images:
        g["images"], g["textures"] = images, textures
    json.dump(g, open(path, "w"))


def _pose_fit(m, mats):
    """How well a pose holds a skinned mesh together: (mean edge length of
    triangles whose corners belong to different nodes, bounding-box
    diagonal). The right rig keeps those triangles short; a clip made for
    another model with the same node count tears them apart."""
    import numpy as np
    M = np.array([[(r + [0])[:3] for r in mt] if mt is not None else [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]]
                  for mt in mats], dtype=np.float64)  # n,4,3
    edges, pts = [], []
    for mesh in m["meshes"]:
        V = np.array([v[:4] for v in mesh["vertices"]], dtype=np.float64).reshape(-1, 4)
        if not len(V):
            continue
        node = np.minimum(V[:, 3].astype(int), len(M) - 1)
        P = np.einsum("vi,vij->vj", V[:, :3], M[node, :3]) + M[node, 3]
        pts.append(P)
        F = np.array([f[1] for f in mesh["faces"]], dtype=int).reshape(-1, 3)
        if not len(F):
            continue
        cross = ~((node[F[:, 0]] == node[F[:, 1]]) & (node[F[:, 1]] == node[F[:, 2]]))
        for x, y in ((0, 1), (1, 2), (2, 0)):
            edges.append(np.linalg.norm(P[F[cross, x]] - P[F[cross, y]], axis=1))
    e = np.concatenate(edges) if edges else np.zeros(0)
    allp = np.concatenate(pts) if pts else np.zeros((1, 3))
    return (float(e.mean()) if len(e) else 0.0, float(np.linalg.norm(allp.max(0) - allp.min(0))))


# Models whose automatic pick (pair_clips) fits the rig but starts in an
# extreme pose: the 16-node talking-head puppets (head and two hands) have
# many clips that all fit, and frame 0 of their talking/waving clips makes
# a poor still. Each is posed with one of its short neutral clips instead.
POSE_CLIPS = {0x0534: 0x054F,   # Timber head
              0x0D46: 0x0ECA,   # Timber head (second model)
              0x09DA: 0x09D4,   # Dixie head
              0x0D41: 0x0EB5,   # Dixie head (second model)
              0x0F25: 0x0F34,
              0x0F27: 0x0F34}


def pair_clips(entries, use, cands_out=None):
    """Skinned model id -> animation clip id to pose it with (frame 0).

    Candidates are the clips with the same node count. Each is scored by
    _pose_fit(); among the clips that fit within 15% of the best (by torn
    triangles, or by compactness when no triangle spans two nodes) the one
    sharing the most level manifests, then the nearest asset ID, wins."""
    clips, anims, bodies = {}, {}, {}
    for aid, typ, kind, body in entries:
        if kind == "animation":
            bodies[aid] = body
            n = struct.unpack_from("<I", body, 0x0C)[0]
            clips.setdefault(n, []).append(aid)
    out = {}
    for aid, typ, kind, body in entries:
        if kind != "model":
            continue
        n = struct.unpack_from("<H", body, 2)[0]
        if not n or n not in clips:
            continue
        mm = set(use.get(aid, []))

        def pref(c):
            cm = set(use.get(c, []))
            j = len(mm & cm) / len(mm | cm) if (mm or cm) else 0
            return (-j, abs(c - aid), c)
        try:
            m = A.model(body)
            fits = {}
            for c in clips[n]:
                if c not in anims:
                    anims[c] = A.pose_matrices(A.animation(bodies[c]), 0)
                fits[c] = _pose_fit(m, anims[c])
            k = 0 if max(f[0] for f in fits.values()) > 0 else 1
            best = min(f[k] for f in fits.values())
            cand = [c for c, f in fits.items() if f[k] <= best * 1.15 + 1e-9]
        except Exception:
            cand = clips[n]
        out[aid] = min(cand, key=pref)
        if cands_out is not None:  # every clip that fits the rig, best first
            cands_out[aid] = sorted(cand, key=pref)
    return out


# --- main -------------------------------------------------------------------

def manifests(ver):
    use = {}
    d = f"build/{ver}/extract/files/game"
    for fn in sorted(os.listdir(d)):
        if not fn.lower().endswith(".lev"):
            continue
        b = open(os.path.join(d, fn), "rb").read()
        n = struct.unpack_from("<H", b)[0]
        for i in struct.unpack_from(f"<{n}H", b, 2):
            use.setdefault(i, []).append(fn[:-4])
    return use


def main():
    argv = sys.argv[1:]
    only = None
    if "--only" in argv:
        k = argv.index("--only")
        only = set(argv[k + 1].split(","))
        del argv[k:k + 2]
    args = [x for x in argv if not x.startswith("--")]
    ver = args[0]
    out = args[1] if len(args) > 1 else f"build/{ver}/assets"
    want = lambda k: only is None or k in only  # noqa: E731
    a = A.Assets(f"build/{ver}/extract/files/game/assets.bin")
    use = manifests(ver)
    for sub in ("raw", "textures", "models", "worlds", "text", "placements", "palettes", "tiles", "previews", "sprites", "metasprites", "backgrounds"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    store = TexStore(os.path.join(out, "textures"))
    entries = []
    for aid in a.ids:
        flags, typ, body, usize = a.get(aid)
        kind = A.classify(typ, body)
        entries.append((aid, typ, kind, body))
        if kind in ("texture-bundle", "model", "world"):
            try:
                pals = (A.texture_bundle(body)[1] if kind == "texture-bundle"
                        else (A.model(body) if kind == "model" else A.world(body))["palettes"])
                store.add_palettes(pals)
            except Exception:
                pass
    clipcands = {}
    clipmap = pair_clips(entries, use, clipcands)
    for mid, cid in POSE_CLIPS.items():
        if mid in clipmap and cid in clipcands.get(mid, []):
            clipmap[mid] = cid
            clipcands[mid] = [cid] + [c for c in clipcands[mid] if c != cid]
    sprpal = sprite_palette_table(ver, a, [(e[0], e[2], e[3]) for e in entries])
    sprite_rows = []
    counts = {}
    with open(os.path.join(out, "index.csv"), "w", newline="") as fcsv:
        wr = csv.writer(fcsv)
        wr.writerow(["id", "type", "kind", "size", "manifests"])
        for aid, typ, kind, body in entries:
            wr.writerow([f"0x{aid:04X}", f"0x{typ:02X}", kind, len(body), " ".join(use.get(aid, []))])
            if want("raw"):
                open(os.path.join(out, "raw", f"{aid:04x}_{kind}.bin"), "wb").write(body)
            try:
                if kind == "texture-bundle" and want("textures"):
                    texs, pals, _ = A.texture_bundle(body)
                    for i, t in enumerate(texs):
                        store.write(aid, i, t, pals)
                elif kind == "model" and want("models"):
                    m = A.model(body)
                    mats, clip = None, clipmap.get(aid)
                    if clip is not None:
                        mats = A.pose_matrices(A.animation(a.get(clip)[2]), 0)
                    export_model(aid, m, store, os.path.join(out, "models"), mats)
                    tris = model_tris(m, model_textures(m, store), mats)
                    write_gltf(os.path.join(out, "models", f"{aid:04x}.gltf"), lift_decals(tris))
                    if want("previews"):
                        lab = f"0x{aid:04X}" + (f" posed by clip 0x{clip:04X}" if clip is not None else "")
                        MV.render(tris, size=512, yaw=math.pi).save(os.path.join(out, "previews", f"{aid:04x}_front.png"))
                        MV.turnaround(tris, size=256, label=lab).save(os.path.join(out, "previews", f"{aid:04x}_views.png"))
                    if clip is not None and want("animations"):
                        texs = model_textures(m, store)
                        clips = [(f"clip_{c:04x}", A.animation(a.get(c)[2])) for c in clipcands.get(aid, [clip])]
                        write_gltf_skinned(os.path.join(out, "models", f"{aid:04x}_animated.gltf"), m, texs, clips)
                        if want("previews"):
                            an = clips[0][1]
                            step = max(1, an["frames"] // 48)
                            ft = [model_tris(m, texs, A.pose_matrices(an, f)) for f in range(0, an["frames"], step)]
                            yaw, pitch = math.radians(150), math.radians(-10)
                            bnd = MV.view_bounds(ft, yaw, pitch)
                            frames = [MV.render(t, size=200, yaw=yaw, pitch=pitch, ss=1, bounds=bnd,
                                                background=(48, 48, 48, 255)).convert("P", palette=Image.ADAPTIVE)
                                      for t in ft]
                            sel = [ft[i] for i in sorted({int(k * (len(ft) - 1) / 7) for k in range(8)})]  # up to 8 distinct frames
                            sheet = Image.new("RGBA", (200 * len(sel), 218), (48, 48, 48, 255))
                            ImageDraw.Draw(sheet).text((4, 3), f"0x{aid:04X} clip 0x{clipcands.get(aid, [clip])[0]:04X}, "
                                                       f"{an['frames']} frames", fill=(220, 220, 220, 255))
                            for k, t in enumerate(sel):
                                sheet.alpha_composite(MV.render(t, size=200, yaw=yaw, pitch=pitch, ss=2, bounds=bnd),
                                                      (200 * k, 18))
                            sheet.save(os.path.join(out, "previews", f"{aid:04x}_anim.png"))
                            frames[0].save(os.path.join(out, "previews", f"{aid:04x}_anim.gif"), save_all=True,
                                           append_images=frames[1:], duration=int(1000 / FPS * step),
                                           loop=0)
                elif kind == "world" and want("worlds"):
                    w = A.world(body)
                    export_world(aid, w, store, os.path.join(out, "worlds"))
                    write_gltf(os.path.join(out, "worlds", f"{aid:04x}.gltf"), world_tris(w, model_textures(w, store)))
                elif kind in ("sprite-cells", "sprite-cells8") and want("sprites"):
                    sc = A.sprite_cells(body)
                    pid, how = sprpal.get(aid, (None, "none"))
                    pal = palette_rgb(a.get(pid)[2]) if pid is not None else [(k, k, k) for k in range(0, 256, 16)] * 16
                    imgs = [render_sprite_cell(c["objs"], sc["bpp"], pal) for c in sc["cells"]]
                    imgs = [(k, im, o) for k, (im, o) in enumerate(imgs) if im is not None]
                    if imgs:
                        sheet = Image.new("RGBA", (sum(im.width + 4 for _, im, _ in imgs), max(im.height for _, im, _ in imgs)))
                        x = 0
                        for k, im, o in imgs:
                            sheet.paste(im, (x, 0))
                            x += im.width + 4
                            if len(imgs) > 1:
                                im.save(os.path.join(out, "sprites", f"{aid:04x}_{k}.png"))
                        sheet.save(os.path.join(out, "sprites", f"{aid:04x}.png"))
                    if want("metasprites"):
                        export_metasprites(aid, sc, pal, {"id": f"0x{pid:04X}" if pid is not None else None,
                                                          "source": how}, os.path.join(out, "metasprites"))
                    sprite_rows.append((f"0x{aid:04X}", sc["bpp"], len(sc["cells"]),
                                        f"0x{pid:04X}" if pid is not None else "", how))
                elif kind == "text" and want("text"):
                    tab = A.parse_text(body)
                    lang = LANGS.get(aid, f"{aid:04x}")
                    json.dump({f"0x{k:04X}": v for k, v in tab.items()},
                              open(os.path.join(out, "text", lang + ".json"), "w"), ensure_ascii=False, indent=0)
                    with open(os.path.join(out, "text", lang + ".txt"), "w", encoding="utf-8") as f:
                        for k, v in tab.items():
                            f.write(f"0x{k:04X}\t{v.replace(chr(10), ' / ')}\n")
                elif kind == "placements" and want("placements"):
                    recs, tail = A.parse_placements(body)
                    js = []
                    for t, r in recs:
                        flag4, flag6 = struct.unpack_from("<hh", r, 4)
                        x, y, z = struct.unpack_from("<iii", r, 8)
                        js.append({"type": t, "flag4": flag4, "list": flag6,
                                   "pos": [x / 4096, y / 4096, z / 4096], "extra": r[20:].hex()})
                    json.dump({"records": js, "trailer_bytes": len(tail)},
                              open(os.path.join(out, "placements", f"{aid:04x}.json"), "w"), indent=1)
                elif kind == "palette" and want("palettes"):
                    pal = palette_rgb(body)
                    img = Image.new("RGB", (16 * 8, ((len(pal) + 15) // 16) * 8))
                    for i, c in enumerate(pal):
                        img.paste(c, ((i % 16) * 8, (i // 16) * 8, (i % 16) * 8 + 8, (i // 16) * 8 + 8))
                    img.save(os.path.join(out, "palettes", f"{aid:04x}.png"))
                elif kind == "tiles8" and want("tiles"):
                    n = struct.unpack_from("<I", body)[0]
                    cols = 16
                    img = Image.new("L", (cols * 8, ((n + cols - 1) // cols) * 8))
                    for t in range(n):
                        tile = Image.frombytes("L", (8, 8), body[4 + 64 * t:4 + 64 * t + 64])
                        img.paste(tile, ((t % cols) * 8, (t // cols) * 8))
                    img.save(os.path.join(out, "tiles", f"{aid:04x}.png"))
                else:
                    continue
                counts[kind] = counts.get(kind, 0) + 1
            except Exception as e:  # keep going; the raw dump is still there
                print(f"0x{aid:04X} {kind}: {e}", file=sys.stderr)
    if want("sound"):
        nw, ns = export_sound(ver, os.path.join(out, "sound"))
        counts["wav"], counts["sseq"] = nw, ns
    if want("backgrounds"):
        rows, done = [], set()

        def bg_out(name, t, m, ts, p, bpp, how):
            try:
                render_background(a.get(t)[2], a.get(m)[2], a.get(ts)[2], palette_rgb(a.get(p)[2]), bpp).save(
                    os.path.join(out, "backgrounds", name + ".png"))
                rows.append((name, f"0x{t:04X}", f"0x{m:04X}", f"0x{ts:04X}", f"0x{p:04X}", bpp, how))
                done.add(t)
            except Exception as e:  # pragma: no cover
                print(f"{name} background: {e}", file=sys.stderr)
        missing = []
        for rid, pal, layers in bg_table(ver):
            for L, f, m, ts, t in layers:
                if not all(x in a.by_id for x in (m, ts, t, pal)):
                    missing.append((rid, L, m, ts, t, pal))
                    continue
                bg_out(f"screen{rid:02d}_bg{L}", t, m, ts, pal, 8 if f & 0x20 else 4, "bg table")
        for t, (m, ts, p, how) in background_chains([(e[0], e[2], e[3]) for e in entries], use).items():
            if t not in done:
                bg_out(f"{t:04x}", t, m, ts, p, 4, "guessed: " + how)
        with open(os.path.join(out, "backgrounds", "index.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["file", "tilemap", "metatiles", "tiles", "palette", "bpp", "source"])
            w.writerows(rows)
            for rid, L, m, ts, t, pal in missing:
                w.writerow([f"screen{rid:02d}_bg{L}", f"0x{t:04X}", f"0x{m:04X}", f"0x{ts:04X}", f"0x{pal:04X}", "",
                            "assets not in assets.bin"])
    if sprite_rows:
        with open(os.path.join(out, "sprites", "index.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "bpp", "cells", "palette", "palette_source"])
            w.writerows(sprite_rows)
    if want("files"):
        fd = os.path.join(out, "files")
        os.makedirs(fd, exist_ok=True)
        g = f"build/{ver}/extract/files/game"
        icon, pal = open(f"{g}/2264.bin", "rb").read(), palette_rgb(open(f"{g}/2265.bin", "rb").read())
        img = Image.new("RGB", (32, 32))
        for t in range(16):
            for y in range(8):
                for x in range(8):
                    byte = icon[t * 32 + y * 4 + x // 2]
                    img.putpixel(((t % 4) * 8 + x, (t // 4) * 8 + y), pal[(byte >> 4) if x & 1 else (byte & 15)])
        img.save(os.path.join(fd, "2264_2265_icon.png"))
    n_tex = sum(1 for v in store.done.values() if v)
    print(f"{out}: {len(entries)} assets, {n_tex} textures, " +
          ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()
