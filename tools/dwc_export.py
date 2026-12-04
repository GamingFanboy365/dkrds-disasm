#!/usr/bin/env python3
"""Export the Nintendo Wi-Fi Connection setup utility's data (dwc/utility.bin).

usage: tools/dwc_export.py build/usa/extract/files/dwc/utility.bin <out_dir>
       [--transparent]

Format: docs/formats.md "dwc/utility.bin"; parser in tools/dwcutil.py. Writes
only to <out_dir> (the data comes from your ROM; do not commit it):

  files/<path>              every archive file, LZ77-decompressed (`.l` dropped)
  screens/<name>.png        every .nsc screen with the tile set and palette the
                            overlay-5 code pairs it with (index.csv: source)
  cells/<table>/            each .nce cell table: <table>.json (every OBJ of
                            every cell, decoded), NN.png per cell on a canvas
                            shared by the table (cell coordinates; origin in
                            the JSON), <table>_sheet.png (cells at 2x, OBJs
                            outlined)
  text/<table>.txt/.json    the .bmg message tables
  fonts/<font>.png/.json    the NFTR fonts as glyph sheets + character map
  sound/                    sound_data.sdat, its inner SSAR/SBNK/SWAR, and
                            every SWAR wave as WAV (via tools/sdat.py)
  move/                     child.srl, banner.char/.plt and banner.png (icon)
  index.csv, README.txt

Screens are rendered on their backdrop (colour 0 of BG palette 0, what the DS
shows behind all layers); --transparent leaves colour-0 pixels transparent.
Screen tiles beyond the end of their tile set are drawn blank: clearVram
(0x0212BD60) zeroes VRAM banks A-D when the utility starts and no code loads
BG tiles there (see README.txt).
"""
import csv
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import dwcutil as U  # noqa: E402

LANGS = U.LANG_LETTERS  # "jefgis"; utility language 0-5

# --- screen pairing (from overlay 5, USA addresses) --------------------------
# Paths are written the way the code writes them (`j`/`x`/`y` letters) and go
# through dwcutil.resolve() (DWCi_Char) for the screen's language.
TOP = ("char/jtBgMain.ncg.l", "char/jtBgMain.ncl.l")
STEP1 = ("char/jbBgStep1.ncg.l", "char/jbBgStep1.ncl.l")
STEP2 = ("char/jbBgStep2.ncg.l", "char/ybBgStep2.ncl.l")
STEP3 = ("char/jbBgStep3.ncg.l", "char/ybBgStep3.ncl.l")
OPTION = ("char/jbBgOption.ncg.l", "char/ybBgOption.ncl.l")
HL = "char/jbBgHl.ncg.l"
TOP_SRC = ("DWCi_SceneInit 0x0211C1F8 loads jtBgMain.ncg (GXS_LoadBG1Char) and "
           "jtBgMain.ncl (GXS_LoadBGPltt) once; sub BG0-3 all use char base 0 (initGraph 0x0211B8A4)")

# role (screen name without language letter) -> (tiles, palette, alt palettes, source kind, evidence)
SCREENS = {
    "tTop": TOP + ((), "code", TOP_SRC + "; step table 0x021427AC[4] via DWCi_STEPlChangeScr 0x02126C30, and DWCi_SceneInit"),
    "tStep1": TOP + ((), "code", TOP_SRC + "; step table 0x021427AC[0]"),
    "tStep2": TOP + ((), "code", TOP_SRC + "; step table 0x021427AC[1]"),
    "tStep3": TOP + ((), "code", TOP_SRC + "; step table 0x021427AC[2]"),
    "tOption": TOP + ((), "code", TOP_SRC + "; step table 0x021427AC[3]"),
    "tNull": TOP + ((), "code", "DWCi_COMMENTlDispEx 0x02118D48: GXS_LoadBG0Scr; sub BG0 shares char base 0 with BG1 "
                    "(jtBgMain); rows 0-11 are then remapped to the comment text canvas (tile 0x180+, palette 15)"),
    "b2Menu": STEP1 + (("char/ybBgStep11.ncl.l",), "code", "WFCUtil_ShowMainMenu 0x0211C660 (BG2); ybBgStep11.ncl = pressed-button palettes (DWCi_SCREENlCopyPalette)"),
    "b2Ap": STEP1 + (("char/ybBgStep11.ncl.l",), "code", "WFCUtil_ShowAccessPointMenu 0x021242F8 (BG2); ybBgStep11.ncl = pressed-button palettes"),
    "b3Way": STEP2 + (("char/ybBgStep21.ncl.l",), "code", "WFCUtil_ShowConnectionMethod 0x02124830 (BG2); ybBgStep21.ncl kept as alternate palette"),
    "b3List": STEP2 + ((), "code", "scenesetlist_initGraphics 0x02122734: jbBgStep2.ncg -> BG3 (char base 4), jb3List.nsc -> BG3"),
    "b3ListBack": ("char/jbBgStep21.ncg.l", "char/ybBgStep2.ncl.l", ("char/ybBgStep21.ncl.l",), "code",
                   "scenesetlist_initGraphics 0x02122734: jbBgStep21.ncg -> BG2 (BGCNT 0x0E18, char base 6), "
                   "jb3ListBack.nsc scrolled on BG2 by DWCi_SCREENlInit; ybBgStep21.ncl = highlight palette"),
    "b3Multi": STEP2 + ((), "code", "scenesetusbready_initGraphics 0x021253A8 (BG2)"),
    "b4ApList": STEP3 + (("char/ybBgStep31.ncl.l",), "inherited",
                         "WFCUtil_ShowAccessPointList 0x0211F9D4 loads only the screen (BG3); tiles/palette left by the "
                         "preceding search scene (scenesetsearch_initGraphics 0x021239E4: jbBgStep3/ybBgStep3)"),
    "b4ApListBack": STEP3 + (("char/ybBgStep31.ncl.l",), "inherited",
                             "WFCUtil_ShowAccessPointList 0x0211F9D4: scroll layer (DWCi_SCREENlInit, BG2); tiles/palette "
                             "from the preceding search scene (jbBgStep3/ybBgStep3); ybBgStep31.ncl = highlight palette"),
    "b4Multi": STEP3 + ((), "code", "scenesetsearch_initGraphics 0x021239E4, scenesettest_initGraphics 0x02124BC8 and "
                        "other step-3 scenes (BG2)"),
    "b4None": STEP3 + ((), "code", "scenesetlistsav_initGraphics 0x02122AFC (BG2)"),
    "b4Edit": STEP3 + ((), "code", "WFCUtil_ShowEdit 0x021201AC (BG2)"),
    "b4EditAddr": STEP3 + ((), "code", "WFCUtil_ShowEditAddress 0x02120A58 (BG2)"),
    "b4Usb": STEP3 + ((), "code", "WFCUtil_ShowUsbConnector 0x021257E4 (BG2)"),
    "b4Error": STEP3 + ((), "guess",
                        "WFCUtil_ShowError 0x02121030 loads only the screen (BG2); its tiles are whatever the previous "
                        "scene left (reached from the connection test, scenesettest_endScene2 -> DWCi_SceneSetError, "
                        "which uses jbBgStep3/ybBgStep3); tile range fits jbBgStep3"),
    "b5OptMenu": OPTION + (("char/ybBgOption1.ncl.l",), "code",
                           "WFCUtil_ShowOptions 0x0211D2AC (BG2); ybBgOption1.ncl = pressed-button palettes; "
                           "without stored Wi-Fi settings palettes 6-7 are copied over 2-3 at run time"),
    "b5Info": OPTION + ((), "inherited", "WFCUtil_ShowInfo 0x0211CEB4 loads only the screen; tiles/palette from WFCUtil_ShowOptions"),
    "b5Move": OPTION + ((), "inherited", "WFCUtil_ShowMove 0x0211E218 loads only the screen; tiles/palette from WFCUtil_ShowOptions"),
    "b5Multi": OPTION + ((), "inherited", "sceneopterase_initGraphics 0x0211C9B0 and the other option dialogs load only "
                         "yb5Multi.nsc (BG2); tiles/palette from WFCUtil_ShowOptions"),
}
# headline screens: index in the headline table 0x02141C6C -> (palette of the scene that shows it, note)
HL_SRC = ("DWCi_HLlInit 0x02119188 loads jbBgHl.ncg (GX_LoadBG1Char, BGCNT 0x0D08: char base 2); "
          "DWCi_HLlLoad 0x02119138 loads headline table 0x02141C6C[{i}] to BG1; palette = BG palette of {scene}")
HEADLINES = {
    "b2HlWiFi": (0, "char/jbBgStep1.ncl.l", "DWCi_SceneMenu (also DWCi_HLlInit entry 0)"),
    "b2HlAp": (1, "char/jbBgStep1.ncl.l", "DWCi_SceneSetSelectAp (also DWCi_HLlInit entry 1)"),
    "b3HlList1": (2, "char/ybBgStep2.ncl.l", "DWCi_SceneSetList via DWCi_HLlLoadList (2 + setting)"),
    "b3HlList2": (3, "char/ybBgStep2.ncl.l", "DWCi_SceneSetList via DWCi_HLlLoadList"),
    "b3HlList3": (4, "char/ybBgStep2.ncl.l", "DWCi_SceneSetList via DWCi_HLlLoadList"),
    "b4HlSet1": (5, "char/ybBgStep3.ncl.l", "the step-3 scenes via DWCi_HLlLoadSet (5 + setting; "
                 "DWCi_SceneSetSelectWay shows it over ybBgStep2.ncl)"),
    "b4HlSet2": (6, "char/ybBgStep3.ncl.l", "the step-3 scenes via DWCi_HLlLoadSet (also over ybBgStep2.ncl)"),
    "b4HlSet3": (7, "char/ybBgStep3.ncl.l", "the step-3 scenes via DWCi_HLlLoadSet (also over ybBgStep2.ncl)"),
    "b4HlUsb": (8, "char/ybBgStep3.ncl.l", "DWCi_SceneSetUsbReady1/UsbComplete (DWCi_SceneSetUsbReady: ybBgStep2.ncl)"),
    "b4HlSsid": (9, "char/ybBgStep3.ncl.l", "DWCi_SceneSetEdit32/EditAddress"),
    "b4HlWep": (10, "char/ybBgStep3.ncl.l", "DWCi_SceneSetEdit32/EditAddress"),
    "b4HlIp": (11, "char/ybBgStep3.ncl.l", "DWCi_SceneSetEdit32/EditAddress"),
    "b4HlMask": (12, "char/ybBgStep3.ncl.l", "DWCi_SceneSetEdit32/EditAddress"),
    "b4HlGateway": (13, "char/ybBgStep3.ncl.l", "DWCi_SceneSetEdit32/EditAddress"),
    "b4HlDns0": (14, "char/ybBgStep3.ncl.l", "DWCi_SceneSetEdit32/EditAddress"),
    "b4HlDns1": (15, "char/ybBgStep3.ncl.l", "DWCi_SceneSetEdit32/EditAddress"),
    "b5HlOption": (16, "char/ybBgOption.ncl.l", "DWCi_SceneOptMenu"),
    "b5HlInfo": (17, "char/ybBgOption.ncl.l", "DWCi_SceneOptInfo"),
    "b5HlErase": (18, "char/ybBgOption.ncl.l", "DWCi_SceneOptErase"),
    "b5HlMove": (19, "char/ybBgOption.ncl.l", "DWCi_SceneOptMovConfirm1"),
}
# cell tables: role -> (OBJ tiles, OBJ palette, alt palettes, byte unit of a tile number, evidence)
CELLS = {
    "bMain": ("char/jbObjMain.ncg.l", "char/ybObjMain.ncl.l", ("char/ybObjKb.ncl.l", "char/ybObjWay.ncl.l"), 128,
              "DWCi_SceneInit 0x0211C1F8: jbMain.nce (DWCi_CEINlRead 0), jbObjMain.ncg (GX_LoadOBJ), ybObjMain.ncl "
              "(GX_LoadOBJPltt); initGraph DISPCNT |= 0x00200010 (1D, 128-byte units); ybObjKb.ncl in the keyboard/"
              "list scenes, ybObjWay.ncl in WFCUtil_ShowAccessPointMenu"),
    "tMain": ("char/jtObjMain.ncg.l", "char/xtObjMain.ncl.l", (), 32,
              "DWCi_SceneInit 0x0211C1F8: jtMain.nce (DWCi_CEINlRead 1), jtObjMain.ncg (GXS_LoadOBJ), xtObjMain.ncl "
              "(GXS_LoadOBJPltt); sub DISPCNT |= 0x10 (1D, 32-byte units)"),
}

OBJ_SIZES = [[(8, 8), (16, 16), (32, 32), (64, 64)],
             [(16, 8), (32, 8), (32, 16), (64, 32)],
             [(8, 16), (8, 32), (16, 32), (32, 64)]]


# --- graphics helpers ---------------------------------------------------------

def palette_rgba(b):
    """BGR555 -> (n, 4) uint8 RGBA."""
    c = np.frombuffer(b, dtype="<u2").astype(np.uint32)
    out = np.zeros((len(c), 4), dtype=np.uint8)
    for i, sh in enumerate((0, 5, 10)):
        v = (c >> sh) & 31
        out[:, i] = (v * 255 + 15) // 31
    out[:, 3] = 255
    return out


def tiles_4bpp(b):
    """4bpp tile data -> (n, 8, 8) uint8 indices (low nibble = left pixel)."""
    raw = np.frombuffer(b, dtype=np.uint8)
    pix = np.stack([raw & 15, raw >> 4], axis=-1).reshape(-1)
    return pix[:len(pix) // 64 * 64].reshape(-1, 8, 8)


def render_screen(scr, tiles, pal, w=32, transparent=False):
    """BG text screen (u16 per tile) -> RGBA image. Tiles past the end of the
    set are blank (VRAM cleared). Returns (image, count of such entries)."""
    ent = np.frombuffer(scr, dtype="<u2")
    h = len(ent) // w
    idx = np.zeros((h * 8, w * 8), dtype=np.uint16)
    n = len(tiles)
    beyond = 0
    for k, e in enumerate(ent):
        t, p = e & 0x3FF, e >> 12
        if t >= n:
            beyond += 1
            continue
        px = tiles[t]
        if e & 0x400:
            px = px[:, ::-1]
        if e & 0x800:
            px = px[::-1, :]
        y, x = divmod(k, w)
        idx[y * 8:y * 8 + 8, x * 8:x * 8 + 8] = np.where(px == 0, 0, px + p * 16)
    rgba = pal[idx].copy()
    if transparent:
        rgba[idx == 0] = 0
    return Image.fromarray(rgba, "RGBA"), beyond


def decode_obj(a0, a1, a2):
    shape, size = a0 >> 14, a1 >> 14
    affine = bool(a0 & 0x100)
    if shape == 3:
        w = h = 0
    else:
        w, h = OBJ_SIZES[shape][size]
    x = a1 & 0x1FF
    if x >= 256:
        x -= 512
    y = a0 & 0xFF
    if y >= 192:
        y -= 256
    return {"x": x, "y": y, "w": w, "h": h, "shape": shape, "size": size,
            "tile": a2 & 0x3FF, "palette": a2 >> 12, "priority": (a2 >> 10) & 3,
            "hflip": bool(a1 & 0x1000) and not affine, "vflip": bool(a1 & 0x2000) and not affine,
            "affine": affine, "double_or_disable": bool(a0 & 0x200), "mode": (a0 >> 10) & 3,
            "mosaic": bool(a0 & 0x1000), "colors256": bool(a0 & 0x2000),
            "attr": ["0x%04X" % a0, "0x%04X" % a1, "0x%04X" % a2]}


def obj_pixels(o, objtiles, unit):
    """Palette-index image (h, w) of one OBJ, 1D mapping, 4bpp."""
    w, h = o["w"], o["h"]
    first = o["tile"] * unit // 32
    n = (w // 8) * (h // 8)
    t = objtiles[first:first + n]
    if len(t) < n:
        t = np.concatenate([t, np.zeros((n - len(t), 8, 8), dtype=np.uint8)])
    px = t.reshape(h // 8, w // 8, 8, 8).transpose(0, 2, 1, 3).reshape(h, w)
    if o["hflip"]:
        px = px[:, ::-1]
    if o["vflip"]:
        px = px[::-1, :]
    return px


def render_cell(objs, objtiles, pal, unit, box):
    x0, y0, x1, y1 = box
    out = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    for o in reversed(objs):  # OAM 0 is drawn on top
        if o["hidden"] or not o["w"]:
            continue
        px = obj_pixels(o, objtiles, unit)
        rgba = pal[px + o["palette"] * 16]
        m = px != 0
        sub = out[o["y"] - y0:o["y"] - y0 + o["h"], o["x"] - x0:o["x"] - x0 + o["w"]]
        sub[m] = rgba[m]
    return Image.fromarray(out, "RGBA")


def checker(size, a=(56, 56, 56, 255), b=(72, 72, 72, 255), step=8):
    im = Image.new("RGBA", size, a)
    dr = ImageDraw.Draw(im)
    for y in range(0, size[1], step):
        for x in range((y // step) % 2 * step, size[0], step * 2):
            dr.rectangle([x, y, x + step - 1, y + step - 1], fill=b)
    return im


def sheet_cell(ci, img, vis, bx, X0, Y0, sc=2):
    """One cell cropped to its objects, scaled, OBJs outlined, labelled."""
    crop = img.crop((bx[0] - X0, bx[1] - Y0, bx[2] - X0, bx[3] - Y0))
    big = crop.resize((crop.width * sc, crop.height * sc), Image.NEAREST)
    bg = checker((big.width + 8, big.height + 20))
    bg.alpha_composite(big, (4, 16))
    dr = ImageDraw.Draw(bg)
    for o in vis:
        x, y = (o["x"] - bx[0]) * sc + 4, (o["y"] - bx[1]) * sc + 16
        dr.rectangle([x, y, x + o["w"] * sc - 1, y + o["h"] * sc - 1], outline=(255, 64, 64, 255))
    dr.text((3, 2), f"{ci} ({bx[0]},{bx[1]})", fill=(255, 255, 255, 255))
    return bg


def pack(ims, maxw=1024):
    rows_, cur, cw_ = [], [], 0
    for s in ims:
        if cur and cw_ + s.width > maxw:
            rows_.append(cur)
            cur, cw_ = [], 0
        cur.append(s)
        cw_ += s.width + 4
    if cur:
        rows_.append(cur)
    W = max(sum(s.width + 4 for s in r) for r in rows_)
    H = sum(max(s.height for s in r) + 4 for r in rows_)
    sheet = Image.new("RGBA", (W, H), (24, 24, 24, 255))
    y = 0
    for r in rows_:
        x = 0
        for s in r:
            sheet.paste(s, (x, y))
            x += s.width + 4
        y += max(s.height for s in r) + 4
    return sheet


# --- NFTR ---------------------------------------------------------------------

def parse_nftr(d):
    assert d[:4] == b"RTFN"
    hsize, nblk = struct.unpack_from("<HH", d, 0x0C)
    assert d[hsize:hsize + 4] == b"FNIF"
    finf = hsize + 8
    ftype, linefeed, alt, dl, dgw, dcw, enc, p_glyph, p_width, p_map = struct.unpack_from("<BBHbBBBIII", d, finf)
    cw, ch, csize, base, maxw, bpp, flags = struct.unpack_from("<BBHbBBB", d, p_glyph)
    gdata = p_glyph + 8
    nglyph = (struct.unpack_from("<I", d, p_glyph - 4)[0] - 16) // csize
    widths = {}
    p = p_width
    while p:
        first, last, nxt = struct.unpack_from("<HHI", d, p)
        for i in range(first, last + 1):
            widths[i] = struct.unpack_from("<bBB", d, p + 8 + 3 * (i - first))
        p = nxt
    cmap = {}
    maps = []
    p = p_map
    while p:
        cb, ce, method, _r, nxt = struct.unpack_from("<HHHHI", d, p)
        q = p + 12
        if method == 0:
            off = struct.unpack_from("<H", d, q)[0]
            for c in range(cb, ce + 1):
                cmap[c] = off + c - cb
            maps.append({"type": "direct", "first": cb, "last": ce, "first_glyph": off})
        elif method == 1:
            for i, c in enumerate(range(cb, ce + 1)):
                g = struct.unpack_from("<H", d, q + 2 * i)[0]
                if g != 0xFFFF:
                    cmap[c] = g
            maps.append({"type": "table", "first": cb, "last": ce})
        else:
            n = struct.unpack_from("<H", d, q)[0]
            for i in range(n):
                c, g = struct.unpack_from("<HH", d, q + 2 + 4 * i)
                cmap[c] = g
            maps.append({"type": "scan", "count": n})
        p = nxt
    glyphs = []
    for g in range(nglyph):
        bits = int.from_bytes(d[gdata + g * csize:gdata + (g + 1) * csize], "big")
        total = csize * 8
        px = np.zeros((ch, cw), dtype=np.uint8)
        for k in range(cw * ch):
            px[k // cw, k % cw] = (bits >> (total - (k + 1) * bpp)) & ((1 << bpp) - 1)
        glyphs.append(px)
    return {"type": ftype, "line_feed": linefeed, "alt_glyph": alt, "default_width": [dl, dgw, dcw],
            "encoding": enc, "cell": [cw, ch], "cell_bytes": csize, "baseline": base, "max_width": maxw,
            "bpp": bpp, "flags": flags, "glyph_count": nglyph, "glyphs": glyphs, "widths": widths,
            "cmap": cmap, "maps": maps}


def export_font(name, d, out):
    f = parse_nftr(d)
    cw, ch, bpp = f["cell"][0], f["cell"][1], f["bpp"]
    inv = {}
    for c, g in sorted(f["cmap"].items()):
        inv.setdefault(g, []).append(c)
    cols, sc, pad = 16, 3, 2
    cellw, cellh = (cw + pad) * sc, (ch + pad) * sc + 10
    lab = 44
    rows = (f["glyph_count"] + cols - 1) // cols
    im = Image.new("RGB", (lab + cols * cellw, rows * cellh), (255, 255, 255))
    dr = ImageDraw.Draw(im)
    maxv = (1 << bpp) - 1
    for g, px in enumerate(f["glyphs"]):
        r, c = divmod(g, cols)
        x, y = lab + c * cellw, r * cellh
        dr.rectangle([x, y, x + cw * sc + pad * sc - 1, y + ch * sc + pad * sc - 1], fill=(232, 240, 255))
        left, gw, adv = f["widths"].get(g, f["default_width"])
        gx = x + sc
        dr.rectangle([gx, y + sc, gx + cw * sc - 1, y + sc + ch * sc - 1], fill=(255, 255, 255))
        if gw:
            dr.rectangle([gx + max(left, 0) * sc, y + sc, gx + (max(left, 0) + gw) * sc - 1, y + sc + ch * sc - 1],
                         fill=(255, 248, 220))
        for yy in range(ch):
            for xx in range(cw):
                v = px[yy, xx]
                if v:
                    k = 255 - v * 255 // maxv
                    dr.rectangle([gx + xx * sc, y + sc + yy * sc, gx + xx * sc + sc - 1, y + sc + yy * sc + sc - 1],
                                 fill=(k, k, k))
        dr.line([gx, y + sc + f["baseline"] * sc, gx + cw * sc - 1, y + sc + f["baseline"] * sc], fill=(255, 140, 140))
        codes = inv.get(g, [])
        dr.text((x, y + (ch + pad) * sc), ("%04X" % codes[0]) if codes else "----", fill=(0, 0, 160))
        if c == 0:
            dr.text((2, y + 2), "%03d" % g, fill=(120, 0, 0))
    im.save(os.path.join(out, f"{name}.png"))
    meta = {k: v for k, v in f.items() if k not in ("glyphs", "widths", "cmap")}
    meta["glyphs"] = [{"index": g, "codes": ["U+%04X" % c for c in inv.get(g, [])],
                       "chars": "".join(chr(c) for c in inv.get(g, [])),
                       "left": f["widths"].get(g, f["default_width"])[0],
                       "glyph_width": f["widths"].get(g, f["default_width"])[1],
                       "advance": f["widths"].get(g, f["default_width"])[2]} for g in range(f["glyph_count"])]
    with open(os.path.join(out, f"{name}.json"), "w", encoding="utf-8") as fp:
        json.dump(meta, fp, indent=1, ensure_ascii=False)
    with open(os.path.join(out, f"{name}_charmap.txt"), "w", encoding="utf-8") as fp:
        fp.write("# glyph\tcode\tchar\tleft\twidth\tadvance  (sheet: 16 glyphs per row)\n")
        for gl in meta["glyphs"]:
            for c in gl["codes"] or ["-"]:
                ch_ = chr(int(c[2:], 16)) if c != "-" else ""
                fp.write(f"{gl['index']}\t{c}\t{ch_}\t{gl['left']}\t{gl['glyph_width']}\t{gl['advance']}\n")
    return f["glyph_count"], len(f["cmap"])


# --- sound --------------------------------------------------------------------

def export_sound(sdat_path, out):
    import sdat as S
    s = S.Sdat(sdat_path)
    try:
        from extract_assets import ima_decode
    except Exception:  # noqa: BLE001
        ima_decode = None
    import wave
    kinds = {b"SSAR": "ssar", b"SBNK": "sbnk", b"SWAR": "swar", b"SSEQ": "sseq", b"STRM": "strm"}
    info = {"files": [], "waves": [], "seqarc": []}
    for fid, (off, size) in enumerate(s.files):
        b = s.d[off:off + size]
        ext = kinds.get(b[:4], "bin")
        fn = f"file{fid}.{ext}"
        open(os.path.join(out, fn), "wb").write(b)
        info["files"].append({"id": fid, "type": b[:4].decode("latin1"), "size": size, "file": fn})
    n_wav = 0
    for wi, rec in enumerate(s.info_recs["wavearc"]):
        if rec is None:
            continue
        fid = struct.unpack_from("<H", s.d, rec)[0]
        off, size = s.files[fid]
        b = s.d[off:off + size]
        cnt = struct.unpack_from("<I", b, 0x38)[0]
        offs = struct.unpack_from(f"<{cnt}I", b, 0x3C)
        for i, o in enumerate(offs):
            end = offs[i + 1] if i + 1 < cnt else len(b)
            typ, loop, rate, _time, ls, ll = struct.unpack_from("<BBHHHI", b, o)
            data = b[o + 12:end]
            if typ == 0:
                pcm = [((x ^ 0x80) - 128) * 256 for x in data]
            elif typ == 1:
                pcm = list(struct.unpack_from(f"<{len(data) // 2}h", data))
            elif typ == 2 and ima_decode:
                pcm = ima_decode(data)
            else:
                continue
            fn = f"swar{wi}_{i:02d}.wav"
            with wave.open(os.path.join(out, fn), "wb") as wv:
                wv.setnchannels(1)
                wv.setsampwidth(2)
                wv.setframerate(rate)
                wv.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
            info["waves"].append({"swar": wi, "index": i, "file": fn, "encoding": ["PCM8", "PCM16", "IMA-ADPCM"][typ],
                                  "rate": rate, "loop": bool(loop), "loop_start": ls, "loop_length": ll,
                                  "samples": len(pcm)})
            n_wav += 1
    for ai, rec in enumerate(s.info_recs["seqarc"]):
        if rec is None:
            continue
        fid = struct.unpack_from("<H", s.d, rec)[0]
        off, size = s.files[fid]
        b = s.d[off:off + size]
        n = struct.unpack_from("<I", b, 0x1C)[0]
        seqs = []
        for i in range(n):
            so, bank, vol, cpr, ppr, ply = struct.unpack_from("<IHBBBB", b, 0x20 + 12 * i)
            seqs.append({"index": i, "data_offset": so, "bank": bank, "volume": vol,
                         "channel_priority": cpr, "player_priority": ppr, "player": ply})
        info["seqarc"].append({"id": ai, "file": fid, "sequences": seqs})
    with open(os.path.join(out, "sound.json"), "w") as fp:
        json.dump(info, fp, indent=1)
    return n_wav


# --- main ---------------------------------------------------------------------

def stem(path):
    """char/eb2Menu.nsc.l -> eb2Menu"""
    return os.path.basename(path).split(".")[0]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    transparent = "--transparent" in sys.argv
    if len(args) != 2:
        sys.exit(__doc__)
    src, out = args
    files = U.parse_utility(open(src, "rb").read())
    data = {f["path"]: f["data"] for f in files}
    index = []

    def row(kind, source_file, output, tiles="", palette="", alt="", source="", evidence="", note=""):
        index.append({"kind": kind, "file": source_file, "output": output, "tiles": tiles, "palette": palette,
                      "alt_palettes": alt, "pairing": source, "evidence": evidence, "note": note})

    # files/
    for f in files:
        p = f["path"][:-2] if f["path"].endswith(".l") else f["path"]
        dst = os.path.join(out, "files", p)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, "wb").write(f["data"])
        row("file", f["path"], "files/" + p, note=f"id {f['id']}, stored {f['size']} bytes, {len(f['data'])} unpacked")

    # screens/
    os.makedirs(os.path.join(out, "screens"), exist_ok=True)
    cache_t, cache_p = {}, {}

    def tiles_of(p):
        if p not in cache_t:
            cache_t[p] = tiles_4bpp(data[p])
        return cache_t[p]

    def pal_of(p):
        if p not in cache_p:
            cache_p[p] = palette_rgba(data[p])
        return cache_p[p]

    n_scr = 0
    for f in files:
        p = f["path"]
        if not p.endswith(".nsc.l"):
            continue
        letter, role = p[5], stem(p)[1:]
        lang = LANGS.index(letter) if letter in LANGS else 1  # x/y screens: rendered with the English (USA) sets
        if role in HEADLINES:
            i, palt, scene = HEADLINES[role]
            tl, pl, alts, kind, ev = HL, palt, (), "code", HL_SRC.format(i=i, scene=scene)
        elif role in SCREENS:
            tl, pl, alts, kind, ev = SCREENS[role]
        else:
            raise SystemExit(f"no pairing for {p}")
        tl, pl = U.resolve(tl, lang), U.resolve(pl, lang)
        alts = [U.resolve(a, lang) for a in alts]
        d = f["data"]
        w = 32
        img, beyond = render_screen(d, tiles_of(tl), pal_of(pl), w, transparent)
        name = stem(p)
        img.save(os.path.join(out, "screens", name + ".png"))
        n_scr += 1
        note = f"{w}x{len(d) // 2 // w} tiles; max tile {max(np.frombuffer(d, '<u2') & 0x3FF)} of {len(tiles_of(tl))}"
        ent = np.frombuffer(d, "<u2") & 0x3FF
        if role == "tNull":
            canv = int((ent >= 0x180).sum())
            note += (f"; {beyond} entries beyond the tile set drawn blank (cleared VRAM); rows 0-11 are remapped "
                     f"to the text canvas at run time and with BG0VOFS 0x192 only rows 0-10 and 18-31 show")
            if canv:
                rows_c = sorted({int(i) // 32 for i in np.nonzero(ent >= 0x180)[0]})
                note += (f"; {canv} entries (rows {rows_c}) point into tiles 0x180-0x2FF, the sub-screen text "
                         f"canvas that font_taskLoad (0x0212AD50) writes at run time; those rows are off-screen")
        elif beyond:
            note += f"; {beyond} entries beyond the tile set drawn blank (VRAM cleared, nothing loaded there)"
        if letter in "xy":
            note += "; shared screen, rendered with the English (e) tile set"
        row("screen", p, f"screens/{name}.png", tl, pl, " ".join(alts), kind, ev, note)

    # cells/
    for f in files:
        p = f["path"]
        if not p.endswith(".nce.l"):
            continue
        letter, role = p[5], stem(p)[1:]  # e.g. ebMain -> bMain
        lang = LANGS.index(letter)
        tl, pl, alts, unit, ev = CELLS[role]
        tl, pl = U.resolve(tl, lang), U.resolve(pl, lang)
        alts = [U.resolve(a, lang) for a in alts]
        objtiles, pal = tiles_of(tl), pal_of(pl)
        name = stem(p)
        d = os.path.join(out, "cells", name)
        os.makedirs(d, exist_ok=True)
        cells = U.parse_nce(f["data"])
        allo = []
        meta = {"file": p, "tiles": tl, "palette": pl, "alt_palettes": alts, "tile_unit_bytes": unit,
                "coordinates": "as stored: OBJ x/y relative to the cell origin (0,0); DWCi_CEINlSet "
                               "0x0212A7F8 copies the attributes into OAM and the callers then place the cell "
                               "(e.g. taskAnime 0x02118764 rewrites x/y)", "cells": []}
        decoded = []
        for ci, c in enumerate(cells):
            objs = []
            for a0, a1, a2 in c["objs"]:
                o = decode_obj(a0, a1, a2)
                o["hidden"] = o["double_or_disable"] and not o["affine"]
                o["byte_offset"] = o["tile"] * unit
                objs.append(o)
                if not o["hidden"] and o["w"]:
                    allo.append(o)
            decoded.append(objs)
        X0 = min([0] + [o["x"] for o in allo])
        Y0 = min([0] + [o["y"] for o in allo])
        X1 = max([1] + [o["x"] + o["w"] for o in allo])
        Y1 = max([1] + [o["y"] + o["h"] for o in allo])
        meta["canvas"] = {"x0": X0, "y0": Y0, "width": X1 - X0, "height": Y1 - Y0, "origin": [-X0, -Y0]}
        # palette per cell: the table's default OBJ palette (the one the code
        # loads with the table), unless a row the cell uses is empty there;
        # then the first alternate palette that fills all its rows
        palsets = [pl] + alts
        raw = {q: data[q] for q in palsets}

        def rows_ok(q, used):
            return all(raw[q][r * 32 + 2:r * 32 + 32] != bytes(30) for r in used)

        sheets = {q: [] for q in palsets}
        for ci, objs in enumerate(decoded):
            vis = [o for o in objs if not o["hidden"] and o["w"]]
            used = sorted({o["palette"] for o in vis})
            main = next((q for q in palsets if rows_ok(q, used)), pl)
            ent = {"index": ci, "unknown": cells[ci]["unknown"], "palette_file": main,
                   "palette_reason": "table default" if main == pl else
                   "default palette leaves row(s) %s empty" % [r for r in used if not rows_ok(pl, [r])],
                   "variants": {}, "objs": objs}
            if vis:
                ent["bbox"] = [min(o["x"] for o in vis), min(o["y"] for o in vis),
                               max(o["x"] + o["w"] for o in vis), max(o["y"] + o["h"] for o in vis)]
            for q in palsets:
                differs = any(raw[q][r * 32:r * 32 + 32] != raw[main][r * 32:r * 32 + 32] for r in used)
                if q != main and not differs:
                    continue
                img = render_cell(objs, objtiles, pal_of(q), unit, (X0, Y0, X1, Y1))
                fn = f"{ci:02d}.png" if q == main else f"{ci:02d}_{stem(q)}.png"
                img.save(os.path.join(d, fn))
                if q != main:
                    ent["variants"][stem(q)] = fn
                if vis:
                    sheets[q].append(sheet_cell(ci, img, vis, ent["bbox"], X0, Y0))
            meta["cells"].append(ent)
        with open(os.path.join(d, name + ".json"), "w") as fp:
            json.dump(meta, fp, indent=1)
        for q in palsets:
            if sheets[q]:
                fn = name + "_sheet.png" if q == pl else f"{name}_sheet_{stem(q)}.png"
                pack(sheets[q]).save(os.path.join(d, fn))
        row("cells", p, f"cells/{name}/", tl, pl, " ".join(alts), "code", ev,
            f"{len(cells)} cells, {sum(len(o) for o in decoded)} objects; tile number x {unit} bytes; "
            f"_sheet.png = cells drawn with their palette, _sheet_<alt>.png = cells whose rows differ in <alt>")

    # text/
    os.makedirs(os.path.join(out, "text"), exist_ok=True)
    for f in files:
        p = f["path"]
        if ".bmg" not in p:
            continue
        name = stem(p)
        msgs = U.parse_bmg(f["data"])
        with open(os.path.join(out, "text", name + ".txt"), "w", encoding="utf-8") as fp:
            for i, m in enumerate(msgs):
                fp.write(f"[{i}]\n{m}\n\n")
        with open(os.path.join(out, "text", name + ".json"), "w", encoding="utf-8") as fp:
            json.dump([{"index": i, "text": m} for i, m in enumerate(msgs)], fp, indent=1, ensure_ascii=False)
        row("text", p, f"text/{name}.txt", note=f"{len(msgs)} messages")

    # fonts/
    os.makedirs(os.path.join(out, "fonts"), exist_ok=True)
    for f in files:
        if ".NFTR" in f["path"]:
            name = stem(f["path"])
            ng, nc = export_font(name, f["data"], os.path.join(out, "fonts"))
            row("font", f["path"], f"fonts/{name}.png", note=f"{ng} glyphs, {nc} mapped codes")

    # sound/
    sd = os.path.join(out, "sound")
    os.makedirs(sd, exist_ok=True)
    sp = os.path.join(sd, "sound_data.sdat")
    open(sp, "wb").write(data["sound/sound_data.sdat.l"])
    try:
        n_wav = export_sound(sp, sd)
        row("sound", "sound/sound_data.sdat.l", "sound/", note=f"SDAT, inner files and {n_wav} WAVs (sound.json)")
    except Exception as e:  # noqa: BLE001
        row("sound", "sound/sound_data.sdat.l", "sound/sound_data.sdat", note=f"tools/sdat.py could not read it: {e}")

    # move/
    md = os.path.join(out, "move")
    os.makedirs(md, exist_ok=True)
    for n in ("child.srl", "banner.char", "banner.plt"):
        open(os.path.join(md, n), "wb").write(data["move/" + n])
    t = tiles_4bpp(data["move/banner.char"])
    px = t.reshape(4, 4, 8, 8).transpose(0, 2, 1, 3).reshape(32, 32)
    pal = palette_rgba(data["move/banner.plt"])
    icon = pal[px].copy()
    icon[px == 0, 3] = 0
    Image.fromarray(icon, "RGBA").save(os.path.join(md, "banner.png"))
    Image.fromarray(icon, "RGBA").resize((128, 128), Image.NEAREST).save(os.path.join(md, "banner_4x.png"))
    row("icon", "move/banner.char", "move/banner.png", "move/banner.char", "move/banner.plt",
        source="code", evidence="DWCi_MOVlInit 0x0211BF28 registration 0x02141EF8 (+0x0C char, +0x10 palette)",
        note="32x32, 4x4 tiles, colour 0 transparent")

    with open(os.path.join(out, "index.csv"), "w", newline="", encoding="utf-8") as fp:
        wr = csv.DictWriter(fp, fieldnames=list(index[0].keys()))
        wr.writeheader()
        wr.writerows(index)
    with open(os.path.join(out, "README.txt"), "w", encoding="utf-8") as fp:
        fp.write(README)
    kinds = {}
    for r in index:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(f"{len(files)} files, {n_scr} screens -> {out}", kinds)


README = """Nintendo Wi-Fi Connection setup utility data (dwc/utility.bin)
Exported by tools/dwc_export.py from your own ROM. Do not redistribute.
Format: docs/formats.md, section "dwc/utility.bin".

files/      every file of the mini NitroROM archive, LZ77-decompressed
            (the `.l` suffix of compressed files is dropped).
screens/    every .nsc BG screen (32x24, 32x3 headline bars, 32x32 tNull,
            32x33 b3ListBack, 32x18 xb4ApListBack) with h/v flip and
            per-tile palette, on the backdrop colour (colour 0 of BG
            palette 0; --transparent leaves it transparent). Tile set and
            palette per screen: index.csv (columns tiles, palette,
            alt_palettes, pairing, evidence). pairing = code (the screen's
            own loader names them), inherited (the loader loads only the
            screen; the set is the one the preceding scene left in VRAM),
            guess (chosen by name and tile range). x/y screens are shared by
            languages and drawn with the English sets. alt_palettes are
            palettes the code keeps in RAM and copies over single palette
            rows at run time (pressed buttons, list highlight).
            Headline bars (Hl) use jbBgHl.ncg on BG1 and the BG palette of
            the scene showing them; palette row 0 differs per step, so the
            same bar is drawn in the main scene's colours (index.csv).
            Tiles past the end of a tile set are drawn blank: clearVram
            (ov05 0x0212BD60) zeroes VRAM banks A-D at start, and the only
            BG character loads are the tile sets themselves (offset 0) and
            the font canvases on BG0 (main: tiles 0-767 of char base 0;
            sub: tiles 0x180-0x2FF of char base 0, table 0x0213EDB0), which
            the bottom-screen screens cannot reach (headlines are on BG1,
            char base 2). So those tiles are transparent on hardware too.
            Only the top-screen tNull (comment layer, sub BG0) of the
            Italian and Spanish sets has entries (rows 12-14) pointing into
            the sub canvas, which font_taskLoad writes at run time; those
            rows are outside the window that DWCi_COMMENTlDispEx scrolls to
            (BG0VOFS 0x192 shows rows 18-31 and 0-10; rows 0-11 are
            remapped to the canvas), so they never show.
cells/      each .nce cell table with its ObjMain.ncg and OBJ palette:
            <t>.json lists every cell's OBJs (x, y, w, h, tile, byte
            offset, flips, palette, raw attributes; x/y as stored, relative
            to the cell origin: the callers of DWCi_CEINlSet place the cell
            by rewriting the OAM x/y), NN.png each cell on a canvas shared
            by the whole table (origin offset in the JSON "canvas"),
            <t>_sheet.png
            every non-empty cell cropped, 2x, each OBJ outlined red.
            Tile numbers: bottom 128-byte units, top 32-byte units (1D).
text/       the .bmg message tables (UTF-8 txt and json).
fonts/      lc_m / lc_s NFTR fonts: glyph sheet (16 per row, 3x; yellow =
            glyph width, red line = baseline, blue = code), json and a
            tab-separated character map.
sound/      sound_data.sdat (decompressed), its inner files, and every
            wave of the SWAR as WAV; sound.json lists the SSAR sequences.
move/       child.srl (the Download Play child program), banner.char/.plt
            and banner.png (32x32 icon; banner_4x.png enlarged).
index.csv   one row per output, with the pairing source for graphics.
"""

if __name__ == "__main__":
    main()
