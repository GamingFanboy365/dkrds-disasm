#!/usr/bin/env python3
"""List the contents of game/sound_data.sdat (NitroSDK sound archive).

usage: tools/sdat.py <ver> [kind]
  kind: seq | seqarc | bank | wavearc | player | group | strm | unused
        (default: summary)

Uses the SYMB (names), INFO and FAT blocks. Format: standard NitroSDK SDAT.
"""
import struct
import sys

KINDS = ["seq", "seqarc", "bank", "wavearc", "player", "group", "player2", "strm"]


class Sdat:
    def __init__(self, path):
        d = self.d = open(path, "rb").read()
        assert d[:4] == b"SDAT"
        (self.symb, _, self.info, _, self.fat, _, self.file, _) = struct.unpack_from("<8I", d, 0x10)
        self.names = {k: [] for k in KINDS}
        self.seqarc_names = []
        if self.symb:
            recs = struct.unpack_from("<8I", d, self.symb + 8)
            for k, off in zip(KINDS, recs):
                if not off:
                    continue
                base = self.symb + off
                n = struct.unpack_from("<I", d, base)[0]
                if k == "seqarc":
                    for i in range(n):
                        no, sub = struct.unpack_from("<II", d, base + 4 + 8 * i)
                        sub_names = []
                        if sub:
                            sn = struct.unpack_from("<I", d, self.symb + sub)[0]
                            sub_names = [self.cstr(self.symb + x) if x else None for x in
                                         struct.unpack_from(f"<{sn}I", d, self.symb + sub + 4)]
                        self.names[k].append(self.cstr(self.symb + no) if no else None)
                        self.seqarc_names.append(sub_names)
                else:
                    self.names[k] = [self.cstr(self.symb + x) if x else None
                                     for x in struct.unpack_from(f"<{n}I", d, base + 4)]
        recs = struct.unpack_from("<8I", d, self.info + 8)
        self.info_recs = {}
        for k, off in zip(KINDS, recs):
            base = self.info + off
            n = struct.unpack_from("<I", d, base)[0]
            self.info_recs[k] = [(self.info + x if x else None)
                                 for x in struct.unpack_from(f"<{n}I", d, base + 4)]
        nf = struct.unpack_from("<I", d, self.fat + 8)[0]
        self.files = [struct.unpack_from("<II", d, self.fat + 12 + 16 * i) for i in range(nf)]

    def cstr(self, o):
        return self.d[o:self.d.index(b"\0", o)].decode("latin1")

    def seq(self, i):
        o = self.info_recs["seq"][i]
        if o is None:
            return None
        fid, unk, bank, vol, cpr, ppr, ply = struct.unpack_from("<HHHBBBB", self.d, o)
        return {"file": fid, "bank": bank, "volume": vol, "player": ply,
                "size": self.files[fid][1] if fid < len(self.files) else None}


def bank_samples(s, bank):
    """(wave archive, sample) pairs used by bank `bank` (all instrument kinds)."""
    o = s.info_recs["bank"][bank]
    fid, _unk, *wars = struct.unpack_from("<HH4H", s.d, o)
    off, size = s.files[fid]
    b = s.d[off:off + size]
    n = struct.unpack_from("<I", b, 0x38)[0]
    refs = set()
    for i in range(n):
        typ, ioff, _ = struct.unpack_from("<BHB", b, 0x3C + 4 * i)
        if typ == 1:
            swav, swar = struct.unpack_from("<HH", b, ioff)
            refs.add((wars[swar], swav))
        elif typ == 16:
            lo, hi = b[ioff], b[ioff + 1]
            for k in range(hi - lo + 1):
                t2, swav, swar = struct.unpack_from("<HHH", b, ioff + 2 + 12 * k)
                if t2 == 1:
                    refs.add((wars[swar], swav))
        elif typ == 17:
            nr = sum(1 for x in b[ioff:ioff + 8] if x)
            for k in range(nr):
                t2, swav, swar = struct.unpack_from("<HHH", b, ioff + 8 + 12 * k)
                if t2 == 1:
                    refs.add((wars[swar], swav))
    return refs


# --- sound-effect loading (docs/sound.md "How a scene picks its sound data") ---
def lev_sound_ids(lev):
    """Second list of a .lev manifest: the sound-effect IDs Sound_LoadScene loads."""
    n = struct.unpack_from("<H", lev, 0)[0]
    o = 2 + 2 * n
    m = struct.unpack_from("<H", lev, o)[0]
    return list(struct.unpack_from(f"<{m}H", lev, o + 2))

def ssar_programs(ssar, index):
    """Program numbers (0x81) used by sequence `index` of an SSAR file,
    following open-track/jump/call like Seq_ScanPrograms (0x0201CCDC)."""
    data_off, count = struct.unpack_from("<II", ssar, 0x18)
    offs = [struct.unpack_from("<I", ssar, 0x20 + 12 * i)[0] for i in range(count)]
    b, base = ssar[data_off:], min(offs)
    progs, seen = set(), set()

    def varint(p):
        v = n = 0
        while True:
            c = b[p + n]; n += 1; v = v << 7 | c & 0x7F
            if not c & 0x80:
                return v, n

    def u24(p):
        return b[p] | b[p + 1] << 8 | b[p + 2] << 16

    def scan(p):
        if p in seen:
            return 0
        seen.add(p)
        while True:
            c = b[p]; p += 1
            if 0x0C <= c <= 0x7F:                    # note: velocity, length
                p += 1 + varint(p + 1)[1]
            elif c in (0x80, 0x81):                  # rest / program change
                v, n = varint(p); p += n
                if c == 0x81:
                    progs.add(v)
            elif c == 0x93:                          # open track
                scan(u24(p + 1)); p += 4
            elif c == 0x94:                          # jump
                return scan(u24(p))
            elif c == 0x95:                          # call
                if scan(u24(p)):
                    return 1
                p += 3
            elif c in (0xC0, 0xC1) or c in range(0xC7, 0xD5) and c not in (0xC9, 0xCD):
                p += 1
            elif c in (0xE1, 0xE3, 0xFE):
                p += 2
            elif c == 0xFD:                          # return
                return 0
            elif c == 0xFF:                          # end of track
                return 1

    scan(offs[index] - base)
    return sorted(progs)


def main():
    s = Sdat(f"build/{sys.argv[1]}/extract/files/game/sound_data.sdat")
    kind = sys.argv[2] if len(sys.argv) > 2 else None
    if kind is None:
        for k in KINDS:
            print(f"{k:8} {len(s.info_recs.get(k, [])):4} entries, {sum(1 for x in s.names[k] if x)} named")
        print(f"files    {len(s.files)}")
        return
    if kind == "seq":
        for i, nm in enumerate(s.names["seq"]):
            info = s.seq(i)
            print(f"{i:4} {nm} {info}")
    elif kind == "seqarc":
        for i, nm in enumerate(s.names["seqarc"]):
            print(f"{i:4} {nm}: {len(s.seqarc_names[i])} entries")
            for j, sub in enumerate(s.seqarc_names[i]):
                print(f"       {j:4} {sub}")
    elif kind == "unused":
        used_banks = {s.seq(i)["bank"] for i in range(len(s.names["seq"]))}
        o = s.info_recs["seqarc"][0]
        fid = struct.unpack_from("<H", s.d, o)[0]
        off, _ = s.files[fid]
        for i in range(struct.unpack_from("<I", s.d, off + 0x1C)[0]):
            used_banks.add(struct.unpack_from("<H", s.d, off + 0x20 + 12 * i + 4)[0])
        dead = [b for b in range(len(s.names["bank"])) if b not in used_banks]
        print("banks used by no sequence / sound effect:", [s.names["bank"][b] for b in dead])
        live = set()
        for b in used_banks:
            live |= bank_samples(s, b)
        anyref = set()
        for b in range(len(s.names["bank"])):
            anyref |= bank_samples(s, b)
        for wi, nm in enumerate(s.names["wavearc"]):
            fid = struct.unpack_from("<H", s.d, s.info_recs["wavearc"][wi])[0]
            off, _ = s.files[fid]
            n = struct.unpack_from("<I", s.d, off + 0x38)[0]
            none = [i for i in range(n) if (wi, i) not in anyref]
            only_dead = [i for i in range(n) if (wi, i) in anyref and (wi, i) not in live]
            print(f"{nm}: {n} samples; in no bank: {none}; only in unused banks: {only_dead}")
    else:
        for i, nm in enumerate(s.names[kind]):
            print(f"{i:4} {nm}")


if __name__ == "__main__":
    main()
