#!/usr/bin/env python3
"""List the contents of game/sound_data.sdat (NitroSDK sound archive).

usage: tools/sdat.py <ver> [kind]
  kind: seq | seqarc | bank | wavearc | player | group | strm (default: summary)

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
    else:
        for i, nm in enumerate(s.names[kind]):
            print(f"{i:4} {nm}")


if __name__ == "__main__":
    main()
