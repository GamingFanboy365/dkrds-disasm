"""Describe the code modules (ARM9 static + autoloads, ARM9 overlays, ARM7
static + autoloads) of one version, from build/<ver>/extract/info.json."""
import json
import struct


class Segment:
    def __init__(self, name, vaddr, file_off, size, bss=0):
        self.name, self.vaddr, self.file_off, self.size, self.bss = name, vaddr, file_off, size, bss

    @property
    def end(self):
        return self.vaddr + self.size

    def __repr__(self):
        return f"<{self.name} {self.vaddr:08x}-{self.end:08x} @{self.file_off:x}>"


class Module:
    def __init__(self, name, prefix, file, data, segments, seeds, cpu):
        self.name = name          # e.g. arm9, ov05, arm7
        self.prefix = prefix      # symbol prefix ("", "ov05_", "arm7_")
        self.file = file          # extracted file relative to build/<ver>/extract
        self.data = data
        self.segments = segments
        self.seeds = seeds        # [(addr, thumb)]
        self.cpu = cpu            # 9 or 7
        self.region = None        # overlay load region (for overlays)

    def seg_of(self, addr):
        for s in self.segments:
            if s.vaddr <= addr < s.end:
                return s
        return None

    def read(self, addr, n):
        s = self.seg_of(addr)
        if s is None or addr + n > s.end:
            return None
        o = s.file_off + (addr - s.vaddr)
        return self.data[o:o + n]

    def u32(self, addr):
        b = self.read(addr, 4)
        return None if b is None else struct.unpack("<I", b)[0]


def _static(name, prefix, file, data, ram, entry, params, cpu):
    """Static module with autoloads (NitroSDK crt0 layout)."""
    segs = []
    if params:
        auto_off = params["autoload_start"] - ram
        segs.append(Segment("main", ram, 0, auto_off, params["static_bss_end"] - params["static_bss_start"]))
        off = auto_off
        for i, (addr, size, bss) in enumerate(params["autoloads"]):
            nm = {0x01FF8000: "itcm", 0x027E0000: "dtcm", 0x037F8000: "wram"}.get(addr, f"autoload{i}")
            if cpu == 7 and addr == 0x027E0000:
                nm = "mainmem"
            segs.append(Segment(nm, addr, off, size, bss))
            off += size
        tail = len(data) - off
        if tail:
            segs.append(Segment("autoload_list", ram + off, off, tail))
    else:
        segs.append(Segment("main", ram, 0, len(data)))
    return Module(name, prefix, file, data, segs, [(entry, False)], cpu)


def arm7_params(arm7, ram):
    """ARM7 crt0 keeps a pointer to its module params at a fixed spot in the
    literal pool (the word loaded just before the BSS clear loop)."""
    # SDK3 ARM7 crt0: params are referenced as [autoload_list, end, autoload_start, bss_start, bss_end]
    # Find a 5-word block whose first two words bracket a list of 12-byte records at the end of the binary.
    end = ram + len(arm7)
    for o in range(0, min(len(arm7), 0x400), 4):
        lst, lst_end, a_start, b0, b1 = struct.unpack_from("<5I", arm7, o)
        if lst_end == end and ram < lst < lst_end and (lst_end - lst) % 12 == 0 and ram <= a_start <= lst:
            autos = [struct.unpack_from("<3I", arm7, lst - ram + k * 12) for k in range((lst_end - lst) // 12)]
            return {"autoload_list": lst, "autoload_list_end": lst_end, "autoload_start": a_start,
                    "static_bss_start": b0, "static_bss_end": b1, "autoloads": autos, "offset": o}
    return None


def load(ver):
    base = f"build/{ver}/extract"
    info = json.load(open(f"{base}/info.json"))
    mods = []
    arm9 = open(f"{base}/arm9.bin", "rb").read()
    a9 = info["arm9"]
    mods.append(_static("arm9", "", "arm9.bin", arm9, a9["ram"], a9["entry"], info.get("arm9_module_params"), 9))
    for o in info["overlays9"]:
        n = o["id"]
        data = open(f"{base}/overlay9/ov{n:03d}.bin", "rb").read()
        seeds = []
        for p in range(o["sinit_start"], o["sinit_end"], 4):
            off = p - o["ram"]
            if 0 <= off < len(data) - 3:
                v = struct.unpack_from("<I", data, off)[0]
                seeds.append((v & ~1, bool(v & 1)))
        m = Module(f"ov{n:02d}", f"ov{n:02d}_", f"overlay9/ov{n:03d}.bin", data,
                   [Segment("text", o["ram"], 0, len(data), o["bss_size"])], seeds, 9)
        m.region = o["ram"]
        m.overlay = o
        mods.append(m)
    arm7 = open(f"{base}/arm7.bin", "rb").read()
    a7 = info["arm7"]
    p7 = arm7_params(arm7, a7["ram"]) if a7["ram"] == 0x02380000 else None
    mods.append(_static("arm7", "arm7_", "arm7.bin", arm7, a7["ram"], a7["entry"], p7, 7))
    return mods, info
