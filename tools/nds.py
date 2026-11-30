"""Minimal, dependency-free Nintendo DS ROM container parser.

Handles both retail-format ROMs (with FNT/FAT/overlays/banner) and the
early IS-NITRO "NitroDefault" image format used by the May 2004 prototype,
whose header only carries ARM9/ARM7 load info.
"""
import struct
import hashlib

VERSIONS = {
    # name: (baserom path, sha1, format)
    "usa":   ("baserom/baserom_usa.nds",   "bc1c8994e2ae67f7e30c28516dc9717eda790df9", "retail"),
    "eur":   ("baserom/baserom_eur.nds",   "77ff0a8574343d73ba3a09f0e1d9e08b3bfc6ab1", "retail"),
    "demo":  ("baserom/baserom_demo.nds",  "339dbb3713c3abeee5b32a824a6714479664ae26", "retail"),
    "proto": ("baserom/baserom_proto.bin", "0cfe192d23cec4d2d364bf59625e7f8bf00d7f07", "nitrodefault"),
}


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def u32(d, o):
    return struct.unpack_from("<I", d, o)[0]


def u16(d, o):
    return struct.unpack_from("<H", d, o)[0]


class Header:
    def __init__(self, d, fmt):
        self.fmt = fmt
        if fmt == "nitrodefault":
            # IS-NITRO image: [0x20]=arm9 rom start, [0x24]=arm9 rom end,
            # [0x28]=arm9 ram addr, [0x2C]=arm9 size; same for arm7 at 0x30.
            self.title = d[0:12]
            self.code = b""
            self.arm9_off, a9end, self.arm9_ram, self.arm9_size = struct.unpack_from("<4I", d, 0x20)
            self.arm7_off, a7end, self.arm7_ram, self.arm7_code_size = struct.unpack_from("<4I", d, 0x30)
            # the size field only covers the arm7 code; the stub's data runs up to "end"
            self.arm7_size = a7end - self.arm7_off
            self.arm9_entry = self.arm9_ram
            self.arm7_entry = self.arm7_ram
            self.fnt_off = self.fnt_size = self.fat_off = self.fat_size = 0
            self.ov9_off = self.ov9_size = self.ov7_off = self.ov7_size = 0
            self.banner_off = 0
            self.rom_size = len(d)
            self.header_size = 0x200
            return
        self.title = d[0:12]
        self.code = d[12:16]
        (self.arm9_off, self.arm9_entry, self.arm9_ram, self.arm9_size,
         self.arm7_off, self.arm7_entry, self.arm7_ram, self.arm7_size,
         self.fnt_off, self.fnt_size, self.fat_off, self.fat_size,
         self.ov9_off, self.ov9_size, self.ov7_off, self.ov7_size) = struct.unpack_from("<16I", d, 0x20)
        self.banner_off = u32(d, 0x68)
        self.rom_size = u32(d, 0x80)
        self.header_size = u32(d, 0x84)


class Overlay:
    def __init__(self, d, o):
        (self.id, self.ram, self.size, self.bss_size, self.sinit_start,
         self.sinit_end, self.file_id, self.comp) = struct.unpack_from("<8I", d, o)
        self.flags = self.comp >> 24
        self.compressed_size = self.comp & 0xFFFFFF


def parse_fnt(fnt):
    """Return {file_id: path} and list of directory paths."""
    files, dirs = {}, []

    def walk(dir_id, path):
        o = (dir_id & 0xFFF) * 8
        sub_off, first_id, _ = struct.unpack_from("<IHH", fnt, o)
        p = sub_off
        fid = first_id
        while True:
            t = fnt[p]
            p += 1
            if t == 0:
                break
            n = t & 0x7F
            name = fnt[p:p + n].decode("ascii")
            p += n
            if t & 0x80:
                sub = u16(fnt, p)
                p += 2
                dirs.append(path + name)
                walk(sub, path + name + "/")
            else:
                files[fid] = path + name
                fid += 1

    if fnt:
        walk(0xF000, "")
    return files, dirs


class Rom:
    def __init__(self, data, fmt="retail"):
        self.data = data
        self.fmt = fmt
        self.h = Header(data, fmt)
        h = self.h
        self.arm9 = data[h.arm9_off:h.arm9_off + h.arm9_size]
        self.arm7 = data[h.arm7_off:h.arm7_off + h.arm7_size]
        self.ov9 = [Overlay(data, h.ov9_off + i * 32) for i in range(h.ov9_size // 32)]
        self.ov7 = [Overlay(data, h.ov7_off + i * 32) for i in range(h.ov7_size // 32)]
        self.fat = [struct.unpack_from("<II", data, h.fat_off + i * 8) for i in range(h.fat_size // 8)]
        self.fnt = data[h.fnt_off:h.fnt_off + h.fnt_size]
        self.names, self.dirs = parse_fnt(self.fnt)

    def file(self, fid):
        s, e = self.fat[fid]
        return self.data[s:e]

    def arm9_footer(self):
        """SDK 'nitrocode' footer that follows the ARM9 binary (retail only)."""
        o = self.h.arm9_off + self.h.arm9_size
        if self.fmt == "retail" and u32(self.data, o) == 0xDEC00621:
            return self.data[o:o + 12]
        return b""

    def banner_size(self):
        if not self.h.banner_off:
            return 0
        ver = u16(self.data, self.h.banner_off)
        return {1: 0x840, 2: 0x940, 3: 0xA40, 0x103: 0x23C0}.get(ver, 0x840)


def module_params(arm9, ram=0x02000000):
    """Locate the NitroSDK module-params block (autoload / bss / sdk version)."""
    i = arm9.find(struct.pack("<II", 0xDEC00621, 0x2106C0DE))
    if i < 0x1C:
        return None
    keys = ["autoload_list", "autoload_list_end", "autoload_start", "static_bss_start",
            "static_bss_end", "compressed_static_end", "sdk_version"]
    p = dict(zip(keys, struct.unpack_from("<7I", arm9, i - 0x1C)))
    p["offset"] = i - 0x1C
    lst = p["autoload_list"] - ram
    p["autoloads"] = [struct.unpack_from("<3I", arm9, lst + k * 12)
                      for k in range((p["autoload_list_end"] - p["autoload_list"]) // 12)]
    return p
