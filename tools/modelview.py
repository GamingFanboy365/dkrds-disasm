#!/usr/bin/env python3
"""Software renderer for extracted models: textured, vertex-coloured,
depth-buffered, the way the DS draws them (texture x vertex colour, alpha
test). Used by tools/extract_assets.py for the PNG previews.

    render(tris, size=512, yaw=0, pitch=0) -> PIL.Image (RGBA)
    turnaround(tris, size=256) -> PIL.Image with five views

`tris` is a list of ((p0, p1, p2), (uv0, uv1, uv2), (c0, c1, c2), tex[, decal])
with positions as (x, y, z) floats, UVs normalised (0..1, v down) or None,
colours as (r, g, b) 0..255 and tex a PIL RGBA image or None. Decal
triangles (eyes, mouths: model meshes with flag 0x2) lie on top of other
polygons; like the DS's decal mode they pass the depth test when level
with what is already drawn and blend by texel alpha. Models face +Z in
their own space; the front view looks at them from +Z.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

VIEWS = [("front", 180, 0), ("three-quarter", 135, 0), ("side", 90, 0), ("back", 0, 0),
         ("above", 150, -30)]


def _rotate(P, yaw, pitch):
    cy, sy = math.cos(yaw), math.sin(yaw)
    x = P[..., 0] * cy + P[..., 2] * sy
    z = -P[..., 0] * sy + P[..., 2] * cy
    cp, sp = math.cos(pitch), math.sin(pitch)
    y = P[..., 1] * cp - z * sp
    z = P[..., 1] * sp + z * cp
    return np.stack([x, y, z], axis=-1)


def _wrap(i, n, mode):
    """Texel index wrap: DS clamp / repeat / mirrored repeat (flip)."""
    if mode == "clamp":
        return np.clip(i, 0, n - 1)
    if mode == "mirror":
        m = i % (2 * n)
        return np.where(m < n, m, 2 * n - 1 - m)
    return i % n


def view_bounds(tris_list, yaw=0.0, pitch=0.0):
    """(min, max) over several triangle lists in view space, so the frames
    of an animation can share one camera (pass as render(bounds=...))."""
    P = np.concatenate([_rotate(np.array([t[0] for t in ts], dtype=np.float64), yaw, pitch).reshape(-1, 3)
                        for ts in tris_list if ts])
    return P.min(axis=0), P.max(axis=0)


def render(tris, size=512, yaw=0.0, pitch=0.0, background=(0, 0, 0, 0), margin=0.06, ss=2, bounds=None):
    """Orthographic render; yaw/pitch in radians (yaw 0 looks from -Z)."""
    W = size * ss
    if not tris:
        return Image.new("RGBA", (size, size), background)
    P = _rotate(np.array([t[0] for t in tris], dtype=np.float64), yaw, pitch)  # n,3,3
    mn, mx = bounds if bounds is not None else (P.reshape(-1, 3).min(axis=0), P.reshape(-1, 3).max(axis=0))
    span = max(mx[0] - mn[0], mx[1] - mn[1]) or 1.0
    scale = W * (1 - 2 * margin) / span
    SX = W / 2 + (P[..., 0] - (mn[0] + mx[0]) / 2) * scale
    SY = W / 2 - (P[..., 1] - (mn[1] + mx[1]) / 2) * scale
    SZ = P[..., 2]
    zbuf = np.full((W, W), -np.inf)
    cbuf = np.zeros((W, W, 4), dtype=np.float64)
    cbuf[:] = background
    texarr = {}
    eps = 0.003 * max(span, mx[2] - mn[2])
    for k, t in enumerate(tris):
        _, uvs, cols, tex = t[:4]
        decal = len(t) > 4 and t[4]
        sx, sy, sz = SX[k], SY[k], SZ[k]
        x0, x1 = max(int(sx.min()), 0), min(int(sx.max()) + 1, W - 1)
        y0, y1 = max(int(sy.min()), 0), min(int(sy.max()) + 1, W - 1)
        if x1 < x0 or y1 < y0:
            continue
        den = (sy[1] - sy[2]) * (sx[0] - sx[2]) + (sx[2] - sx[1]) * (sy[0] - sy[2])
        if abs(den) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((sy[1] - sy[2]) * (gx - sx[2]) + (sx[2] - sx[1]) * (gy - sy[2])) / den
        w1 = ((sy[2] - sy[0]) * (gx - sx[2]) + (sx[0] - sx[2]) * (gy - sy[2])) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any():
            continue
        z = w0 * sz[0] + w1 * sz[1] + w2 * sz[2]
        zb = zbuf[y0:y1 + 1, x0:x1 + 1]
        m = inside & ((z >= zb - eps) if decal else (z > zb))
        if not m.any():
            continue
        c = np.array(cols, dtype=np.float64)
        rgb = (w0[..., None] * c[0] + w1[..., None] * c[1] + w2[..., None] * c[2])
        alpha = None
        if tex is not None and uvs is not None:
            key = id(tex)
            if key not in texarr:
                texarr[key] = np.asarray(tex.convert("RGBA"), dtype=np.float64)
            ta = texarr[key]
            th, tw = ta.shape[0], ta.shape[1]
            u = w0 * uvs[0][0] + w1 * uvs[1][0] + w2 * uvs[2][0]
            v = w0 * uvs[0][1] + w1 * uvs[1][1] + w2 * uvs[2][1]
            ws, wt = tex.info.get("wrap", ("repeat", "repeat"))
            tx = _wrap(np.floor(u * tw).astype(np.int64), tw, ws)
            ty = _wrap(np.floor(v * th).astype(np.int64), th, wt)
            s = ta[ty, tx]
            rgb = rgb * s[..., :3] / 255
            if decal:
                m &= s[..., 3] > 0
                alpha = s[..., 3:4] / 255
            else:
                m &= s[..., 3] >= 128  # alpha test for cut-out textures
        cb = cbuf[y0:y1 + 1, x0:x1 + 1]
        if alpha is not None:  # blended decal: keep the depth of the surface below
            cb[m, :3] = rgb[m] * alpha[m] + cb[m, :3] * (1 - alpha[m])
            cb[m, 3] = np.maximum(cb[m, 3], alpha[m, 0] * 255)
        else:
            zb[m] = z[m]
            cb[m, :3] = rgb[m]
            cb[m, 3] = 255
    img = Image.fromarray(np.clip(cbuf, 0, 255).astype(np.uint8), "RGBA")
    return img.resize((size, size), Image.LANCZOS) if ss > 1 else img


def turnaround(tris, size=256, background=(48, 48, 48, 255), label=None):
    """Five views side by side (front, 3/4, side, back, from above)."""
    sheet = Image.new("RGBA", (size * len(VIEWS), size + 18), background)
    d = ImageDraw.Draw(sheet)
    for i, (name, yaw, pitch) in enumerate(VIEWS):
        img = render(tris, size=size, yaw=math.radians(yaw), pitch=math.radians(pitch))
        sheet.alpha_composite(img, (i * size, 18))
        d.text((i * size + 4, 3), name, fill=(220, 220, 220, 255))
    if label:
        d.text((size * len(VIEWS) - 8 * len(label) - 4, 3), label, fill=(160, 160, 160, 255))
    return sheet
