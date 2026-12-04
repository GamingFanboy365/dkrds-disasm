"""dwc/utility.bin (Wi-Fi setup utility data) parser: docs/formats.md "dwc/utility.bin".
Usage: dwcutil.py build/usa/extract/files/dwc/utility.bin"""
import struct

LANG_LETTERS = "jefgis"   # utility language index -> file prefix (ov05 0x0213E314)
BMG_NAMES = ["jap", "eng", "fre", "ger", "ita", "spa"]  # ov05 0x02141F74


def lz10(src):
    """BIOS LZ77 (type 0x10). Returns (data, bytes_consumed)."""
    if src[0] != 0x10:
        raise ValueError("not LZ77 type 0x10")
    size = src[1] | src[2] << 8 | src[3] << 16
    out = bytearray()
    p = 4
    while len(out) < size:
        flags = src[p]
        p += 1
        for _ in range(8):
            if len(out) >= size:
                break
            if flags & 0x80:
                b, b2 = src[p], src[p + 1]
                p += 2
                n = (b >> 4) + 3
                dist = ((b & 0xF) << 8 | b2) + 1
                for _ in range(n):
                    out.append(out[-dist])
            else:
                out.append(src[p])
                p += 1
            flags <<= 1
    return bytes(out), p


def parse_utility(body):
    """dwc/utility.bin: mini NitroROM file system. Returns a list of
    {id, path, offset, size, data} with .l files LZ77-decompressed."""
    fnt_off, fnt_size, fat_off, fat_size = struct.unpack_from("<4I", body, 0)
    files = []

    def walk(dir_id, prefix):
        o = fnt_off + (dir_id & 0xFFF) * 8
        sub, fid = struct.unpack_from("<IH", body, o)
        p = fnt_off + sub
        while body[p]:
            b = body[p]
            p += 1
            name = body[p:p + (b & 0x7F)].decode("ascii")
            p += b & 0x7F
            if b & 0x80:
                child = struct.unpack_from("<H", body, p)[0]
                p += 2
                walk(child, prefix + name + "/")
            else:
                start, end = struct.unpack_from("<II", body, fat_off + fid * 8)
                raw = body[start:end]
                if name.endswith(".l"):
                    data, used = lz10(raw)
                    assert used == len(raw)
                else:
                    data = raw
                files.append({"id": fid, "path": prefix + name,
                              "offset": start, "size": end - start, "data": data})
                fid += 1

    walk(0xF000, "")
    assert len(files) == fat_size // 8
    return sorted(files, key=lambda f: f["id"])


def resolve(path, lang):
    """The path DWCi_Char (0x02118F3C) makes of a char/ path for utility language 0-5."""
    if not path.startswith("char/"):
        return path
    c = path[5]
    if c == "x" or (c == "y" and lang != 0):
        return path
    return path[:5] + LANG_LETTERS[lang] + path[6:]


def parse_bmg(d):
    """MESGbmg1 with INF1 (u32 offsets) + DAT1 (UTF-16LE, NUL-terminated)."""
    assert d[:8] == b"MESGbmg1"
    inf = 0x20
    assert d[inf:inf + 4] == b"INF1"
    inf_size, count, entry_size = struct.unpack_from("<IHH", d, inf + 4)
    dat = inf + inf_size
    assert d[dat:dat + 4] == b"DAT1"
    msgs = []
    for i in range(count):
        o = struct.unpack_from("<I", d, inf + 0x10 + entry_size * i)[0]
        q = e = dat + 8 + o
        while struct.unpack_from("<H", d, e)[0]:
            e += 2
        msgs.append(d[q:e].decode("utf-16le"))
    return msgs


def parse_nce(d):
    """Cell table: n x {u16 count, u16 unknown, u32 offset}; each cell is
    `count` OAM attribute triples (attr0, attr1, attr2)."""
    n = struct.unpack_from("<I", d, 4)[0] // 8
    cells = []
    for i in range(n):
        count, unk, off = struct.unpack_from("<HHI", d, i * 8)
        objs = [struct.unpack_from("<3H", d, off + 6 * k) for k in range(count)]
        cells.append({"unknown": unk, "objs": objs})
    return cells


if __name__ == "__main__":
    import sys
    files = parse_utility(open(sys.argv[1], "rb").read())
    print(type(files).__name__, len(files), "entries")
