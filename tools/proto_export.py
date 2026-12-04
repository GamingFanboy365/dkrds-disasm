#!/usr/bin/env python3
"""Export the car and test track embedded in the May 2004 "TEST CAR"
prototype's ARM9 image (docs/formats.md, "Prototype: embedded car/track
data").

    proto_export.py build/proto/extract/arm9.bin <out_dir>

Writes into <out_dir> (nothing here is meant to be committed; it comes from
your ROM):

  textures/<scene>_tNN_<material>.png  every texture, decoded the way the
                     game uploads it: all textures and palettes are copied
                     into emulated texture / palette VRAM in the order
                     CarTest_LoadTextures uses, and each texture is read back
                     at its VRAM offset with its material's palette. Colour 0
                     is transparent unless the texture's color0_opaque flag
                     is set. Textures whose data the linker put in .bss
                     (all zero) get no PNG; index.json marks them in_bss and
                     gives the flat colour the hardware shows (palette colour 0).
  car.gltf / track.gltf  node tree (TRS from the node records) with one
                     primitive per mesh part: positions (VTX_16 4.12 -> 1.0),
                     NORMAL, TEXCOORD_0, COLOR_0 (the display list's DIF_AMB
                     diffuse colour, i.e. the vertex colour fed into the DS
                     lighting) and a material per part (texture, wrap, alpha,
                     culling). The scene's matrix shift is a scale node
                     between the scene node and its mesh, so both files are in
                     the game's world units (track = model units x 16).
  car.obj / track.obj (+ .mtl)  the same, transformed to world units, with
                     vertex colours as "v x y z r g b".
  collision.obj      the 1464 collision triangles (world units, same frame
                     as track.obj).
  previews/          <scene>_front.png and <scene>_views.png (turnaround),
                     track_top.png, collision_top.png. Back faces are culled
                     as the materials say; lighting is an approximation of
                     the game's (see README.txt).
  index.json, README.txt
"""
import base64
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelview as MV  # noqa: E402
from proto_models import PROTO_BASE, parse_proto_models  # noqa: E402

try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    sys.exit("needs numpy and Pillow")

FX = 4096.0
GX_FMT = {"a3i5": 1, "pltt4": 2, "pltt16": 3, "pltt256": 4, "comp4x4": 5, "a5i3": 6, "direct": 7}
GX_BPP = {1: 8, 2: 2, 3: 4, 4: 8, 5: 2, 6: 8, 7: 16}
SCENE_ORDER = ("car", "track")      # upload order in CarTest_LoadTextures
# NitroMain: LIGHT_VECTOR 0x20080200 / 0x6007FE00 (light 0 (-1,-1,-1), light 1
# (-1,+1,0), 1.9 fixed, not normalised), both white. Car parts enable light 0,
# track parts lights 0 and 1 (material +0x40 -> POLYGON_ATTR light mask).
DS_LIGHTS = {"car": [(-1.0, -1.0, -1.0)], "track": [(-1.0, -1.0, -1.0), (-1.0, 511 / 512, 0.0)]}


def c5(c):
    """BGR555 -> (r, g, b) 0..31."""
    return (c & 31, (c >> 5) & 31, (c >> 10) & 31)


def to8(rgb5):
    return tuple(v * 255 // 31 for v in rgb5)


def s10(v):
    v &= 0x3FF
    return (v - 0x400 if v & 0x200 else v) / 512.0


def s16(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


# --- VRAM / textures --------------------------------------------------------

def build_vram(d):
    """Texture and palette VRAM as CarTest_LoadTextures leaves it: textures
    from 0x1000 in table order (car, then track), palettes likewise, with
    4- and 8-byte palettes padded to 16. Fills in each record's VRAM offset."""
    tex = bytearray(0x80000)
    pltt = bytearray(0x18000)
    tcur = pcur = 0x1000
    for s in SCENE_ORDER:
        for t in d[s]["textures"]:
            t["vram"] = tcur
            tex[tcur:tcur + len(t["data"])] = t["data"]
            # format 3 (4x4) would also load its index data to slot 1; none use it
            tcur += t["size"]
        for p in d[s]["palettes"]:
            p["vram"] = pcur
            raw = struct.pack("<%dH" % len(p["colors"]), *p["colors"])
            pltt[pcur:pcur + len(raw)] = raw
            pcur += len(raw) + {4: 12, 8: 8}.get(len(raw), 0)
    return tex, pltt, tcur, pcur


def decode_gx(fmt, w, h, tex, toff, pltt, poff, color0_transparent, pidx=None):
    """Decode a GX texture from emulated VRAM -> RGBA numpy array (h, w, 4)."""
    def pal(i):
        a = poff + 2 * i
        return struct.unpack_from("<H", pltt, a)[0] if a + 2 <= len(pltt) else 0

    n = w * h
    out = np.zeros((h, w, 4), dtype=np.uint8)
    if fmt == 7:  # direct, bit 15 = alpha
        px = np.frombuffer(bytes(tex[toff:toff + 2 * n]), dtype="<u2").reshape(h, w).astype(np.int64)
        for k in range(3):
            out[..., k] = ((px >> (5 * k)) & 31) * 255 // 31
        out[..., 3] = np.where(px & 0x8000, 255, 0)
        return out
    if fmt == 5:  # 4x4 compressed; index data at slot 1 (vram/2 + 0x20000)
        idx = pidx if pidx is not None else bytes(tex[0x20000 + toff // 2:0x20000 + toff // 2 + n // 8])
        for by in range(h // 4):
            for bx in range(w // 4):
                b = by * (w // 4) + bx
                word = struct.unpack_from("<I", tex, toff + 4 * b)[0]
                pi = struct.unpack_from("<H", idx, 2 * b)[0]
                mode, base = pi >> 14, (pi & 0x3FFF) * 2     # in colours (4 bytes = 2 colours)
                cols = [np.array(c5(pal(base + k)), dtype=np.float64) for k in range(4)]
                a = [255] * 4
                if mode == 0:
                    a[3] = 0
                elif mode == 1:
                    cols[2] = (cols[0] + cols[1]) / 2
                    a[3] = 0
                elif mode == 3:
                    cols[2] = (cols[0] * 5 + cols[1] * 3) / 8
                    cols[3] = (cols[0] * 3 + cols[1] * 5) / 8
                for y in range(4):
                    for x in range(4):
                        v = (word >> (2 * (4 * y + x))) & 3
                        out[by * 4 + y, bx * 4 + x] = tuple(int(c) * 255 // 31 for c in cols[v]) + (a[v],)
        return out
    bpp = GX_BPP[fmt]
    raw = np.frombuffer(bytes(tex[toff:toff + n * bpp // 8]), dtype=np.uint8)
    if bpp == 8:
        v = raw.astype(np.int64)
    else:
        per = 8 // bpp
        v = np.stack([(raw >> (bpp * k)) & ((1 << bpp) - 1) for k in range(per)], axis=1).reshape(-1).astype(np.int64)
    alpha = np.full(n, 255, dtype=np.int64)
    if fmt == 1:    # A3I5
        alpha = ((v >> 5) * 4 + (v >> 6)) * 255 // 31
        v = v & 31
    elif fmt == 6:  # A5I3
        alpha = (v >> 3) * 255 // 31
        v = v & 7
    elif color0_transparent:
        alpha = np.where(v == 0, 0, 255)
    lut = np.array([to8(c5(pal(i))) for i in range(int(v.max()) + 1 if n else 1)], dtype=np.int64)
    out[..., :3] = lut[v].reshape(h, w, 3)
    out[..., 3] = alpha.reshape(h, w)
    return out


def wrap_mode(flag):
    return "clamp" if flag == 0 else "mirror" if flag == 2 else "repeat"


# --- display lists -> vertices ------------------------------------------------

def dl_mesh(cmds, mat):
    """Run a display list's vertex commands with the GX vertex state. Returns
    triangles as [(v0, v1, v2)], each v = dict(p=(x,y,z) model units,
    st=(s,t) texels, dif=(r,g,b) 0..31, n=(x,y,z) or None), wound
    counter-clockwise for the polygon's front face."""
    st = (0.0, 0.0)
    dif = tuple(mat["diffuse"])
    nrm = None
    pos = [0, 0, 0]
    prim, run, tris = 0, [], []

    def emit():
        if prim == 0:      # separate triangles
            q = [(run[i], run[i + 1], run[i + 2]) for i in range(0, len(run) - 2, 3)]
        elif prim == 1:    # quads
            q = []
            for i in range(0, len(run) - 3, 4):
                q += [(run[i], run[i + 1], run[i + 2]), (run[i], run[i + 2], run[i + 3])]
        elif prim == 2:    # triangle strip: odd triangles swap to keep the winding
            q = [(run[i], run[i + 1], run[i + 2]) if i % 2 == 0 else (run[i + 1], run[i], run[i + 2])
                 for i in range(len(run) - 2)]
        else:              # quad strip: 0 1 3 2, 2 3 5 4, ...
            q = []
            for i in range(0, len(run) - 3, 2):
                a, b, c, e = run[i], run[i + 1], run[i + 3], run[i + 2]
                q += [(a, b, c), (a, c, e)]
        tris.extend(q)

    for c, p in cmds:
        if c == 0x40:
            prim, run = p[0] & 3, []
        elif c == 0x41:
            emit()
            run = []
        elif c == 0x22:
            st = (s16(p[0]) / 16.0, s16(p[0] >> 16) / 16.0)
        elif c == 0x30:
            dif = c5(p[0])
        elif c == 0x20:
            dif = c5(p[0])
        elif c == 0x21:
            nrm = (s10(p[0]), s10(p[0] >> 10), s10(p[0] >> 20))
        elif c in (0x23, 0x24, 0x25, 0x26, 0x27, 0x28):
            if c == 0x23:
                pos = [s16(p[0]), s16(p[0] >> 16), s16(p[1])]
            elif c == 0x24:  # VTX_10: 4.6 -> 4.12
                pos = [round(s10(p[0] >> (10 * k)) * 512) * 64 for k in range(3)]
            elif c == 0x25:
                pos[0], pos[1] = s16(p[0]), s16(p[0] >> 16)
            elif c == 0x26:
                pos[0], pos[2] = s16(p[0]), s16(p[0] >> 16)
            elif c == 0x27:
                pos[1], pos[2] = s16(p[0]), s16(p[0] >> 16)
            else:  # VTX_DIFF: 0.10 signed offsets in 1/8 units
                for k in range(3):
                    pos[k] += round(s10(p[0] >> (10 * k)) * 512)
            run.append(dict(p=tuple(pos), st=st, dif=dif, n=nrm))
    if run:
        emit()
    return tris


def face_normal(a, b, c):
    u = [b[k] - a[k] for k in range(3)]
    v = [c[k] - a[k] for k in range(3)]
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def winding_check(tris):
    """How many triangles' CCW face normal agrees with their vertex normals."""
    agree = disagree = 0
    for t in tris:
        fn = face_normal(*(v["p"] for v in t))
        if not any(fn) or any(v["n"] is None for v in t):
            continue
        s = sum(sum(fn[k] * v["n"][k] for k in range(3)) for v in t)
        if s > 0:
            agree += 1
        elif s < 0:
            disagree += 1
    return agree, disagree


# --- node transforms ----------------------------------------------------------

def rot_matrix(rx, ry, rz):
    """Column-vector rotation applied X, then Y, then Z (u16 angles)."""
    def ang(a):
        return (a & 0xFFFF) * 2 * math.pi / 0x10000
    ax, ay, az = ang(rx), ang(ry), ang(rz)
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


def quat_xyz(rx, ry, rz):
    def q(axis, a):
        a = (a & 0xFFFF) * math.pi / 0x10000   # half angle
        v = [0.0, 0.0, 0.0]
        v[axis] = math.sin(a)
        return v + [math.cos(a)]

    def mul(a, b):
        ax, ay, az, aw = a
        bx, by, bz, bw = b
        return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]
    return mul(mul(q(2, rz), q(1, ry)), q(0, rx))


def node_world(sc):
    """{node index: (4x4 world matrix of the node, 3x3 normal matrix)}, as
    *_SetupNodeMatrices composes them: scale, rotX, rotY, rotZ, translate,
    then the parent; the scene's ShiftRotLeft scales the 3x3 by 2^shift
    (translation untouched), i.e. a scale applied to the vertices first."""
    by = {n["index"]: n for n in sc["nodes"]}
    out = {}

    def walk(i, parent):
        while i >= 0:
            n = by[i]
            M = np.eye(4)
            M[:3, :3] = rot_matrix(*n["rot"]) @ np.diag([s / FX for s in n["scale"]])
            M[:3, 3] = [t / FX for t in n["trans"]]
            W = parent @ M
            out[i] = W
            walk(n["child"], W)
            i = n["sibling"]
    walk(0, np.eye(4))
    shift = np.diag([2.0 ** sc["mtx_shift"]] * 3 + [1.0])
    return {i: (W @ shift, W[:3, :3]) for i, W in out.items()}


# --- glTF ----------------------------------------------------------------------

def write_gltf(path, scene, sc, parts, mats, texinfo):
    buf = bytearray()
    views, accessors, materials, images, textures, samplers = [], [], [], [], [], []
    wrapc = {"repeat": 10497, "mirror": 33648, "clamp": 33071}
    img_ix = {}

    def add(fmt, vals, typ, minmax=False):
        while len(buf) % 4:
            buf.append(0)
        data = struct.pack("<%d%s" % (len(vals), fmt), *vals)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(data), "target": 34962})
        buf.extend(data)
        ncomp = {"VEC2": 2, "VEC3": 3, "VEC4": 4}[typ]
        acc = {"bufferView": len(views) - 1, "componentType": 5126, "count": len(vals) // ncomp, "type": typ}
        if minmax:
            acc["min"] = [min(vals[k::ncomp]) for k in range(ncomp)]
            acc["max"] = [max(vals[k::ncomp]) for k in range(ncomp)]
        accessors.append(acc)
        return len(accessors) - 1

    for mi, m in enumerate(mats):
        ti = texinfo.get(mi)
        mat = {"name": m["name"],
               "pbrMetallicRoughness": {"baseColorFactor": [1.0, 1.0, 1.0, m["alpha"] / 31],
                                        "metallicFactor": 0.0, "roughnessFactor": 1.0},
               "doubleSided": m["cull"] != 2,
               "extras": {k: (list(v) if isinstance(v, tuple) else v) for k, v in m.items()}}
        if m["cull"] == 1:
            mat["extras"]["note"] = "DS draws back faces only; exported double-sided"
        alpha = "BLEND" if m["alpha"] < 31 else "OPAQUE"
        if ti and ti.get("png"):
            if ti["png"] not in img_ix:
                images.append({"uri": "textures/" + ti["png"], "name": ti["png"][:-4]})
                img_ix[ti["png"]] = len(images) - 1
            samplers.append({"magFilter": 9728, "minFilter": 9728,
                             "wrapS": wrapc[wrap_mode(m["repeat_s"])], "wrapT": wrapc[wrap_mode(m["repeat_t"])]})
            textures.append({"source": img_ix[ti["png"]], "sampler": len(samplers) - 1})
            mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(textures) - 1}
            if alpha == "OPAQUE" and ti["has_transparency"]:
                alpha = "MASK"
                mat["alphaCutoff"] = 0.5
        elif ti and ti.get("flat_rgb"):   # .bss texture: every texel is palette colour 0
            mat["pbrMetallicRoughness"]["baseColorFactor"][:3] = [c / 255 for c in ti["flat_rgb"]]
        mat["alphaMode"] = alpha
        materials.append(mat)

    nodes, meshes = [], []
    by = {n["index"]: n for n in sc["nodes"]}
    gl_of = {}
    for n in sc["nodes"]:
        gl_of[n["index"]] = len(nodes)
        nodes.append(None)
    for n in sc["nodes"]:
        prims = []
        for pi in range(n["first_part"], n["first_part"] + n["part_count"]):
            part, tris = parts[pi]
            m = mats[part["material"]]
            ti = texinfo.get(part["material"])
            tw, th = (ti["width"], ti["height"]) if ti and ti.get("png") else (0, 0)
            pos, nor, uv, col = [], [], [], []
            for t in tris:
                fn = face_normal(*(v["p"] for v in t))
                for v in t:
                    pos.extend(x / FX for x in v["p"])
                    nv = v["n"] or fn
                    ln = math.sqrt(sum(x * x for x in nv)) or 1.0
                    nor.extend(x / ln for x in nv)
                    if tw:
                        uv.extend((v["st"][0] / tw, v["st"][1] / th))
                    col.extend(x / 31 for x in v["dif"])
            attrs = {"POSITION": add("f", pos, "VEC3", True), "NORMAL": add("f", nor, "VEC3"),
                     "COLOR_0": add("f", col, "VEC3")}
            if tw:
                attrs["TEXCOORD_0"] = add("f", uv, "VEC2")
            prims.append({"attributes": attrs, "material": part["material"],
                          "extras": {"part": pi, "display_list": part["dl"], "material_name": m["name"]}})
        children = []
        c = n["child"]
        while c >= 0:
            children.append(gl_of[c])
            c = by[c]["sibling"]
        node = {"name": n["name"], "scale": [s / FX for s in n["scale"]],
                "rotation": quat_xyz(*n["rot"]), "translation": [t / FX for t in n["trans"]],
                "extras": {"kind": n["kind"], "raw_scale": list(n["scale"]), "raw_rot_u16": list(n["rot"]),
                           "raw_trans": list(n["trans"])}}
        if prims:
            meshes.append({"name": n["name"], "primitives": prims})
            nodes.append({"name": n["name"] + "_mesh", "scale": [2.0 ** sc["mtx_shift"]] * 3,
                          "mesh": len(meshes) - 1,
                          "extras": {"note": "scene matrix shift (Mtx43_ShiftRotLeft %d)" % sc["mtx_shift"]}})
            children.append(len(nodes) - 1)
        if children:
            node["children"] = children
        nodes[gl_of[n["index"]]] = node
    g = {"asset": {"version": "2.0", "generator": "dkrds-disasm proto_export.py"},
         "scene": 0, "scenes": [{"name": scene, "nodes": [gl_of[0]],
                                 "extras": {"mtx_shift": sc["mtx_shift"], "mtx_slots": sc["mtx_slots"]}}],
         "nodes": nodes, "meshes": meshes, "materials": materials,
         "buffers": [{"byteLength": len(buf),
                      "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(buf)).decode()}],
         "bufferViews": views, "accessors": accessors}
    if images:
        g["images"], g["textures"], g["samplers"] = images, textures, samplers
    with open(path, "w") as f:
        json.dump(g, f)


# --- OBJ -----------------------------------------------------------------------

def write_obj(out, scene, sc, parts, mats, texinfo, world):
    with open(os.path.join(out, scene + ".mtl"), "w") as f:
        for mi, m in enumerate(mats):
            ti = texinfo.get(mi) or {}
            kd = [c / 255 for c in ti["flat_rgb"]] if ti.get("flat_rgb") else [1.0, 1.0, 1.0]
            f.write("newmtl %s\nKd %.4f %.4f %.4f\nKa 0 0 0\nd %.4f\nillum 1\n" % (m["name"], *kd, m["alpha"] / 31))
            if ti.get("png"):
                f.write("map_Kd textures/%s\n" % ti["png"])
                if ti["has_transparency"]:
                    f.write("map_d -imfchan m textures/%s\n" % ti["png"])
            f.write("\n")
    with open(os.path.join(out, scene + ".obj"), "w") as f:
        f.write("# DKR DS prototype (May 2004) %s scene, world units (1.0 = fx32 0x1000)\n" % scene)
        f.write("# vertex colour = display-list diffuse (DIF_AMB), 0..1\nmtllib %s.mtl\n" % scene)
        vi = vti = vni = 1
        for n in sc["nodes"]:
            W, Nm = world[n["index"]]
            for pi in range(n["first_part"], n["first_part"] + n["part_count"]):
                part, tris = parts[pi]
                m = mats[part["material"]]
                ti = texinfo.get(part["material"]) or {}
                tw = ti["width"] if ti.get("png") else 0
                th = ti["height"] if ti.get("png") else 0
                f.write("o %s_part%02d_%s\nusemtl %s\n" % (n["name"], pi, m["name"], m["name"]))
                for t in tris:
                    fn = face_normal(*(v["p"] for v in t))
                    for v in t:
                        p = W @ np.array([x / FX for x in v["p"]] + [1.0])
                        f.write("v %.5f %.5f %.5f %.4f %.4f %.4f\n" % (*p[:3], *(x / 31 for x in v["dif"])))
                        nv = Nm @ np.array(v["n"] or fn, dtype=np.float64)
                        nv /= np.linalg.norm(nv) or 1.0
                        f.write("vn %.4f %.4f %.4f\n" % tuple(nv))
                        if tw:
                            f.write("vt %.5f %.5f\n" % (v["st"][0] / tw, 1 - v["st"][1] / th))
                    if tw:
                        f.write("f %d/%d/%d %d/%d/%d %d/%d/%d\n" % (vi, vti, vni, vi + 1, vti + 1, vni + 1,
                                                                    vi + 2, vti + 2, vni + 2))
                        vti += 3
                    else:
                        f.write("f %d//%d %d//%d %d//%d\n" % (vi, vni, vi + 1, vni + 1, vi + 2, vni + 2))
                    vi += 3
                    vni += 3


def write_collision(path, coll, shift):
    k = 2.0 ** shift / FX
    vidx = {}
    lines, faces = [], []
    for c in coll:
        f = []
        for v in c["v"]:
            if v not in vidx:
                vidx[v] = len(vidx) + 1
                lines.append("v %.5f %.5f %.5f" % tuple(x * k for x in v))
            f.append(vidx[v])
        faces.append(f)
    with open(path, "w") as fh:
        fh.write("# DKR DS prototype collision table 0x0203405C: %d triangles, world units "
                 "(model units << %d, same frame as track.obj); winding as stored (not consistent)\n"
                 % (len(coll), shift))
        fh.write("o collision\n" + "\n".join(lines) + "\n")
        fh.write("\n".join("f %d %d %d" % tuple(f) for f in faces) + "\n")


# --- previews --------------------------------------------------------------------

def preview_tris(parts, mats, texinfo, texmap, world):
    """Per-triangle records for previews: (P, uv, dif8, tex, cull, N, lights)."""
    out = []
    for pi, (part, tris) in enumerate(parts):
        m = mats[part["material"]]
        if m["alpha"] == 0 and m["wire"] == 0:
            continue
        ti = texinfo.get(part["material"]) or {}
        T = texmap.get(part["material"])
        flat = ti.get("flat_rgb")
        W, Nm = world[part["node"]]
        for t in tris:
            fn = face_normal(*(v["p"] for v in t))
            P = tuple(tuple((W @ np.array([x / FX for x in v["p"]] + [1.0]))[:3]) for v in t)
            Ns = []
            for v in t:
                nv = Nm @ np.array(v["n"] or fn, dtype=np.float64)
                Ns.append(nv / (np.linalg.norm(nv) or 1.0))
            uv = tuple((v["st"][0] / T.width, v["st"][1] / T.height) for v in t) if T is not None else None
            dif = []
            for v in t:
                c = [x / 31 for x in v["dif"]]
                if flat:
                    c = [c[k] * flat[k] / 255 for k in range(3)]
                dif.append(c)
            out.append((P, uv, dif, T, m["cull"], Ns, m["lit"]))
    return out


def lit_view(recs, yaw, pitch, lights):
    """modelview triangles for one view: back faces culled per material, colours
    lit in view space. The DS lights are fixed in camera space; with its zero
    ambient the unlit side would be black, so previews add an ambient floor of
    0.35 and clamp the (unnormalised, as on the DS) diffuse level to 1."""
    tris = []
    L = [np.array(l, dtype=np.float64) for l in lights]
    for P, uv, dif, T, cull, Ns, lit in recs:
        S = MV._rotate(np.array(P, dtype=np.float64), yaw, pitch)
        z = (S[1, 0] - S[0, 0]) * (S[2, 1] - S[0, 1]) - (S[1, 1] - S[0, 1]) * (S[2, 0] - S[0, 0])
        if (cull == 2 and z <= 0) or (cull == 1 and z >= 0):
            continue
        cols = []
        for k in range(3):
            c = np.array(dif[k])
            if lit:
                n = MV._rotate(np.array(Ns[k]), yaw, pitch)
                lvl = min(1.0, sum(max(0.0, -float(l @ n)) for l in L))
                c = c * (0.35 + 0.65 * lvl)
            # the DS colour range: diffuse 25/31 lit at full strength saturates
            # towards white; scale so a fully lit 25/31 surface shows the texel
            cols.append(tuple(int(min(255, x * 255 * 31 / 25)) for x in c))
        tris.append((tuple(tuple(p) for p in P), uv, tuple(cols), T))
    return tris


def render_views(recs, lights, size, views, label=None, background=(48, 48, 48, 255)):
    sheet = Image.new("RGBA", (size * len(views), size + 18), background)
    d = ImageDraw.Draw(sheet)
    for i, (name, yaw, pitch) in enumerate(views):
        y, p = math.radians(yaw), math.radians(pitch)
        img = MV.render(lit_view(recs, y, p, lights), size=size, yaw=y, pitch=p)
        sheet.alpha_composite(img, (i * size, 18))
        d.text((i * size + 4, 3), name, fill=(220, 220, 220, 255))
    if label:
        d.text((size * len(views) - 7 * len(label) - 4, 3), label, fill=(160, 160, 160, 255))
    return sheet


def single_view(recs, lights, size, yaw, pitch, background=(48, 48, 48, 255)):
    y, p = math.radians(yaw), math.radians(pitch)
    img = Image.new("RGBA", (size, size), background)
    img.alpha_composite(MV.render(lit_view(recs, y, p, lights), size=size, yaw=y, pitch=p))
    return img


# --- main ------------------------------------------------------------------------

def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    arm9 = open(sys.argv[1], "rb").read()
    out = sys.argv[2]
    d = parse_proto_models(arm9)
    tex, pltt, tex_end, pltt_end = build_vram(d)
    for sub in ("textures", "previews"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    index = {"source": os.path.basename(sys.argv[1]), "load_address": "0x%08X" % PROTO_BASE,
             "vram": {"texture_end": "0x%X" % tex_end, "palette_end": "0x%X" % pltt_end},
             "scenes": {}, "files": []}
    written = index["files"]
    notes = []
    # (yaw, pitch) in modelview terms: yaw 0 looks at the model from +Z, which is
    # the car's front (NitroMain puts the chase camera on the -Z side and draws
    # the car with RotY(yaw), so +Z is forward); positive pitch looks down on it
    views = [("front", 0, 0), ("three-quarter", 35, 15), ("side", 90, 0), ("back", 180, 0),
             ("above", 210, 35)]
    all_recs = {}
    for scene in SCENE_ORDER:
        sc = d[scene]
        mats = sc["materials"]
        world = node_world(sc)
        # textures (one PNG per texture/palette pair the materials use)
        texinfo, texmap, tex_rows, done = {}, {}, [], {}
        for mi, m in enumerate(mats):
            if m["texture"] < 0:
                continue
            ti_ = m["texture"]
            t = sc["textures"][ti_]
            fmt = GX_FMT[t["format"]]
            pal = sc["palettes"][m["palette"]] if (m["palette"] >= 0 and fmt != 7) else None
            key = (ti_, m["palette"] if pal else -1)
            if key in done:
                texinfo[mi] = done[key][0]
                texmap[mi] = done[key][1]
                continue
            shift = 3 if fmt == 2 else 4
            poff = ((pal["vram"] >> shift) << shift) if pal else 0
            need = t["width"] * t["height"] * GX_BPP[fmt] // 8
            row = {"scene": scene, "texture": ti_, "material": m["name"], "format": t["format"],
                   "width": t["width"], "height": t["height"], "addr": "0x%08X" % t["addr"],
                   "size": t["size"], "vram": "0x%X" % t["vram"], "palette": m["palette"] if pal else None,
                   "palette_vram": ("0x%X" % pal["vram"]) if pal else None,
                   "palette_colors": len(pal["colors"]) if pal else None,
                   "color0_opaque": t["color0_opaque"], "in_bss": t["in_bss"],
                   "wrap": [wrap_mode(m["repeat_s"]), wrap_mode(m["repeat_t"])]}
            if need != t["size"]:
                row["note"] = ("data is 0x%X bytes but %dx%d %s needs 0x%X; the rest is read from the "
                               "VRAM that follows (the next texture uploaded)" % (t["size"], t["width"], t["height"],
                                                                                   t["format"], need))
                notes.append("%s texture %d (%s): %s" % (scene, ti_, m["name"], row["note"]))
            arr = decode_gx(fmt, t["width"], t["height"], tex, t["vram"], pltt, poff,
                            fmt in (2, 3, 4) and not t["color0_opaque"])
            img = Image.fromarray(arr, "RGBA")
            img.info["wrap"] = (wrap_mode(m["repeat_s"]), wrap_mode(m["repeat_t"]))
            row["has_transparency"] = bool((arr[..., 3] < 255).any())
            if t["in_bss"]:
                row["png"] = None
                row["flat_rgb"] = list(int(x) for x in arr[0, 0, :3])
                row["note"] = ("texel data is in .bss (all zero): every texel is palette colour 0, "
                               "drawn as a flat colour; no PNG written")
                T = None
            else:
                row["png"] = "%s_t%02d_%s.png" % (scene, ti_, m["name"])
                img.save(os.path.join(out, "textures", row["png"]))
                written.append("textures/" + row["png"])
                T = img
            done[key] = (row, T)
            texinfo[mi], texmap[mi] = row, T
            tex_rows.append(row)
        # meshes
        parts = []
        for pi, part in enumerate(sc["parts"]):
            node = next(n["index"] for n in sc["nodes"]
                        if n["first_part"] <= pi < n["first_part"] + n["part_count"])
            part = dict(part, node=node)
            tris = dl_mesh(sc["dls"][part["dl"]]["commands"], mats[part["material"]])
            parts.append((part, tris))
        alltris = [t for _, ts in parts for t in ts]
        agree, disagree = winding_check(alltris)
        write_gltf(os.path.join(out, scene + ".gltf"), scene, sc, parts, mats, texinfo)
        write_obj(out, scene, sc, parts, mats, texinfo, world)
        written += [scene + ".gltf", scene + ".obj", scene + ".mtl"]
        # the sky (SkySimple) is a backdrop around the whole track: leave it out
        recs = preview_tris([pt for pt in parts if not mats[pt[0]["material"]]["name"].startswith("Sky")],
                            mats, texinfo, texmap, world)
        all_recs[scene] = recs
        lights = DS_LIGHTS[scene]
        single_view(recs, lights, 512, 0, 0).save(os.path.join(out, "previews", scene + "_front.png"))
        render_views(recs, lights, 256, views, label=scene).save(os.path.join(out, "previews", scene + "_views.png"))
        written += ["previews/%s_front.png" % scene, "previews/%s_views.png" % scene]
        if scene == "track":
            single_view(recs, lights, 768, 0, 90).save(os.path.join(out, "previews", "track_top.png"))
            written.append("previews/track_top.png")
        P = np.array([v["p"] for t in alltris for v in t], dtype=np.float64)
        index["scenes"][scene] = {
            "mtx_shift": sc["mtx_shift"], "world_units_per_model_unit": 2.0 ** sc["mtx_shift"] / FX,
            "nodes": [{k: (list(v) if isinstance(v, tuple) else v) for k, v in n.items()} for n in sc["nodes"]],
            "triangles": len(alltris),
            "vertices": sum(sum(1 for c, _ in dl["commands"] if c == 0x23) for dl in sc["dls"]),
            "bbox_model_units": [P.min(axis=0).tolist(), P.max(axis=0).tolist()],
            "winding_ccw_matches_normals": [agree, disagree],
            "parts": [{"part": pi, "material": mats[p["material"]]["name"], "material_index": p["material"],
                       "display_list": p["dl"], "dl_addr": "0x%08X" % sc["dls"][p["dl"]]["addr"],
                       "triangles": len(ts), "texture": (texinfo.get(p["material"]) or {}).get("png"),
                       "alpha": mats[p["material"]]["alpha"], "cull": mats[p["material"]]["cull"]}
                      for pi, (p, ts) in enumerate(parts)],
            "materials": [{k: (list(v) if isinstance(v, tuple) else v) for k, v in m.items()} for m in mats],
            "textures": tex_rows}
    # collision
    tsc = d["track"]
    write_collision(os.path.join(out, "collision.obj"), d["collision"], tsc["mtx_shift"])
    written.append("collision.obj")
    crecs = []
    k = 2.0 ** tsc["mtx_shift"] / FX
    for c in d["collision"]:
        P = tuple(tuple(x * k for x in v) for v in c["v"])
        n = np.array(face_normal(*P))
        n = n / (np.linalg.norm(n) or 1.0)
        g = int(90 + 140 * abs(n[1]))
        crecs.append((P, None, [(g / 255 * 25 / 31,) * 3] * 3, None, 0, [n, n, n], 0))
    single_view(crecs, [], 768, 0, 90).save(os.path.join(out, "previews", "collision_top.png"))
    written.append("previews/collision_top.png")
    index["collision"] = {"addr": "0x0203405C", "triangles": len(d["collision"]),
                          "world_units_per_model_unit": k}
    index["notes"] = notes
    written += ["index.json", "README.txt"]
    with open(os.path.join(out, "index.json"), "w") as f:
        json.dump(index, f, indent=1)
    write_readme(out, index, d)
    print("wrote %d files to %s" % (len(written), out))


def write_readme(out, index, d):
    L = ["DKR DS May 2004 \"TEST CAR\" prototype: car and track exported from the ARM9 image",
         "(tools/proto_export.py; format: docs/formats.md, \"Prototype: embedded car/track data\").",
         "Nothing here is meant to be committed; it comes from your ROM.", ""]
    for s in SCENE_ORDER:
        sc = index["scenes"][s]
        L.append("%s: %d parts, %d triangles, matrix shift %d (world = model units x %g / 4096)"
                 % (s, len(sc["parts"]), sc["triangles"], sc["mtx_shift"], 2 ** sc["mtx_shift"]))
        for p in sc["parts"]:
            L.append("  part %2d  dl %2d  %-14s %4d tris  alpha %2d  %s" % (
                p["part"], p["display_list"], p["material"], p["triangles"], p["alpha"], p["texture"] or "-"))
        for t in sc["textures"]:
            if t["in_bss"]:
                L.append("  texture %d (%s): in .bss, no PNG; flat colour %s" % (t["texture"], t["material"],
                                                                                 t["flat_rgb"]))
        L.append("")
    L += ["collision.obj: %d triangles, same world frame as track.obj" % index["collision"]["triangles"], ""]
    L += ["Units and frames:",
          "  glTF positions are VTX_16 / 4096 under a node scaled by 2^shift (car 1, track 16);",
          "  OBJ files are already in world units. The car is modelled about its own origin; the",
          "  game draws it at the vehicle position, rotated by its yaw. Models face +Z.",
          "  UVs: TEXCOORD (s.12.4 texels) / texture size; glTF v runs down, OBJ v is flipped.",
          "Colours: COLOR_0 / OBJ vertex colour is the display list's per-vertex DIF_AMB diffuse",
          "  (start value: the material diffuse). The DS lights every part (ambient 0, white",
          "  lights in camera space: car light 0 (-1,-1,-1), track also light 1 (-1,1,0));",
          "  previews approximate that with a 0.35 ambient floor. Texture = texel x lighting.",
          "Materials: faces=2 (front only) is exported single-sided (CCW front). alpha < 31 -> BLEND.",
          "  Colour-0-transparent textures and direct textures with clear bit 15 -> MASK.",
          ""]
    if index["notes"]:
        L += ["Notes:"] + ["  " + n for n in index["notes"]] + [""]
    L += ["Files:"] + ["  " + f for f in index["files"]]
    with open(os.path.join(out, "README.txt"), "w") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
