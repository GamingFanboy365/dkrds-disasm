"""Actimagine VX (VXDS) stream parser for the Download Station demo (docs/formats.md,
"Demo: embedded video"). Usage: vx.py build/demo/extract/arm9.bin"""
import struct

AUDIO_BLOCK_SIZE = (20, 14, 12, 10)          # by 2-bit excitation mode (table 0x01FFEA0E)
CBP_TABLE = bytes.fromhex('000804020' '11f0f0a050c03100e0d0b0709061e1b1a1d17151812111c14131619')
LEVEL_THRESH = (2, 5, 11, 23, 47, 0x8000)    # table 0x01FFD5D4
MODES = ('splitLR', 'copy0', 'splitTB', 'copy0dc', 'mv0', 'mv1', 'mv2', 'bilinear',
         'splitLR+res', 'copy1', 'copy0dc+res', 'intra', 'copy0+res', 'splitTB+res', 'copy2',
         'intra4x4', 'mv0+res', 'mv1+res', 'mv2+res', 'intra4x4+res', 'copy1+res', 'copy2+res',
         'intra+res', 'bilinear+res')

def parse_vx(data, dtcm):
    """data: one VXDS stream (header .. end of seek table).
    dtcm: the 0x1040-byte DTCM autoload image of the demo ARM9 (arm9.bin
    0x2470A0..0x2480E0), which holds the residual VLC tables.
    Returns plain dicts/lists; parses the full video syntax (no pixels)
    to find where the audio blocks start in each frame."""
    DT = 0x027E0000
    def tb(addr): return dtcm[addr - DT]
    def tw(addr): return struct.unpack_from('<I', dtcm, addr - DT)[0]
    keys = ('magic frames width height fps_16_16 qp sample_rate channels '
            'max_read codebook_offset seek_offset seek_count').split()
    hdr = dict(zip(keys, struct.unpack_from('<4s11I', data, 0)))
    if hdr['magic'] != b'VXDS': raise ValueError('not a VXDS stream')
    seek = [dict(frame=f, offset=o) for f, o in
            struct.iter_unpack('<II', data[hdr['seek_offset']:hdr['seek_offset'] + 8 * hdr['seek_count']])]
    cb = []
    for ch in range(hdr['channels']):
        b = hdr['codebook_offset'] + ch * 0xC34
        cb.append(dict(
            vectors=[list(struct.unpack_from('<8h', data, b + 0x400 * k + 16 * i))
                     for k in range(3) for i in range(64)],
            gain_steps=list(struct.unpack_from('<8h', data, b + 0xC00)),
            key_params=list(struct.unpack_from('<8i', data, b + 0xC10)),
            initial_gain=struct.unpack_from('<I', data, b + 0xC30)[0]))

    class Bits:
        def __init__(s, pos): s.pos, s.bit = pos, 0
        def peek(s, n):
            v = 0
            for i in range(n):
                b = s.bit + i
                w = struct.unpack_from('<H', data, s.pos + (b >> 4) * 2)[0]
                v = (v << 1) | ((w >> (15 - (b & 15))) & 1)
            return v
        def read(s, n):
            v = s.peek(n); s.bit += n; return v
        def ue(s):
            n = 0
            while s.read(1) == 0: n += 1
            return (1 << n) - 1 + s.read(n)
        def se(s):
            k = s.ue(); return (k + 1) // 2 if k & 1 else -(k // 2)

    def coeffs(bs, nc):                      # VxResidual_Decode4x4, returns total coefficients
        if nc >= 8:
            v = bs.read(6); t1, tot = v & 3, (v >> 2) + 1
            if t1 > tot: return 0
        else:
            sub, lens, k = tb(0x027E00CC + nc), 0x027E00CC + tb(0x027E00D4 + nc), 0
            while True:
                v = struct.unpack('b', bytes([tb(0x027E01A8 + 16 * sub + (bs.peek(4 * k + 4) & 15))]))[0]
                if v >= 0: break
                sub, k = -v, k + 1
            bs.read(tb(lens + v)); tot, t1 = v >> 2, v & 3
            if tot == 0: return 0
        if tot < 16:
            t = tw(0x027E0060 + 4 * (tot + 3))
            zl = tb(t + 16 + bs.peek(tb(0x027E0060 + tot - 1))); bs.read(tb(t + zl))
        else: zl = 0
        sl = 0
        for i in range(tot):
            if i < t1: bs.read(1)
            else:
                pre = 0
                while bs.read(1) == 0: pre += 1
                v = (bs.read(11) + (15 << sl)) if pre == 15 else (bs.read(sl) + (pre << sl))
                bs.read(1)
                if v > LEVEL_THRESH[sl]: sl += 1
            if i == tot - 1 or zl <= 0: continue
            if zl > 6:
                if bs.peek(3): run = 7 - bs.read(3)
                else:
                    n = 3
                    while bs.peek(n + 1) == 0: n += 1
                    bs.read(n + 1); run = n + 4
            else:
                t = tw(0x027E00AC + 4 * (zl + 1))
                run = tb(t + 16 + bs.peek(tb(0x027E00AC + zl - 1))); bs.read(tb(t + run))
            zl -= run
        return tot

    def frame(pos):
        bs, nc, ncc, used = Bits(pos), {}, {}, {}
        def residual(w, h, x, y):
            for yy in range(y, y + h, 8):
                for xx in range(x, x + w, 8):
                    cbp = CBP_TABLE[bs.ue()]
                    for b, (dx, dy) in enumerate(((0, 0), (4, 0), (0, 4), (4, 4))):
                        bx, by = (xx + dx) >> 2, (yy + dy) >> 2
                        p = (nc.get((bx - 1, by), 0) + nc.get((bx, by - 1), 0) + 1) >> 1
                        nc[bx, by] = coeffs(bs, p) if cbp >> b & 1 else 0
                    cx, cy = xx >> 3, yy >> 3
                    p = (ncc.get((cx - 1, cy), 0) + ncc.get((cx, cy - 1), 0) + 1) >> 1
                    ncc[cx, cy] = ((coeffs(bs, p) + coeffs(bs, p) + 1) >> 1) if cbp & 16 else 0
        def block(w, h, x, y):
            t = bs.ue()
            big = w >= 8 and h >= 8
            m = MODES[t] if t < (24 if big else 16) else None
            if m is None or (not big and t in (8, 10, 12, 13)) or (m == 'splitLR' and w == 2) \
                    or (m == 'splitTB' and h == 2): raise ValueError('bad block mode %d (%dx%d)' % (t, w, h))
            used[m] = used.get(m, 0) + 1
            b = m.split('+')[0]
            if b == 'splitLR': block(w // 2, h, x, y); block(w // 2, h, x + w // 2, y)
            elif b == 'splitTB': block(w, h // 2, x, y); block(w, h // 2, x, y + h // 2)
            elif b == 'copy0dc': [bs.se() for _ in range(5)]
            elif b.startswith('mv'): bs.se(); bs.se()
            elif b == 'bilinear': [bs.se() for _ in range(3)]
            elif b == 'intra' and w > 2 and h > 2: bs.ue(); bs.ue()
            elif b == 'intra4x4' and w > 2 and h > 2:
                for _ in range((w // 4) * (h // 4)):
                    if bs.read(1) == 0: bs.read(3)
                bs.ue()
            if big:
                if m.endswith('+res'): residual(w, h, x, y)
                elif (b == 'splitLR' and w >= 16) or (b == 'splitTB' and h >= 16): pass
                else:
                    for by in range(y >> 2, (y + h) >> 2):
                        for bx in range(x >> 2, (x + w) >> 2): nc[bx, by] = 0
                    for cy in range(y >> 3, (y + h) >> 3):
                        for cx in range(x >> 3, (x + w) >> 3): ncc[cx, cy] = 0
        for y in range(0, hdr['height'], 16):
            for x in range(0, hdr['width'], 16): block(16, 16, x, y)
        return ((bs.bit + 15) >> 4) * 2, used

    frames, pos = [], seek[0]['offset']
    for i in range(hdr['frames']):
        size, nblk = struct.unpack_from('<HH', data, pos)
        end = pos + 2 + size
        vlen, used = frame(pos + 4)
        p, audio = pos + 4 + vlen, []
        for k in range(nblk * hdr['channels']):
            h0, h1 = struct.unpack_from('<HH', data, p)
            mode = (h1 >> 12) & 3
            audio.append(dict(channel=k % hdr['channels'], lag=h0 >> 9, gain_index=(h0 >> 6) & 7,
                              lpc_index=(h0 & 63, (h1 >> 6) & 63, h1 & 63), phase=h1 >> 14,
                              mode=mode, size=AUDIO_BLOCK_SIZE[mode]))
            p += AUDIO_BLOCK_SIZE[mode]
        frames.append(dict(offset=pos, size=size, audio_blocks_per_channel=nblk,
                           video_bytes=vlen, block_modes=used, audio=audio, padding=end - p))
        pos = end
    return dict(header=hdr, seek=seek, codebooks=cb, frames=frames, end=pos)


def find_streams(arm9, base=0x02000000):
    """The two VXDS streams (0x02008DE4, 0x0216F770) and the DTCM image in the demo's arm9.bin."""
    out = []
    for addr in (0x02008DE4, 0x0216F770):
        s = addr - base
        hdr = struct.unpack_from("<4s11I", arm9, s)
        assert hdr[0] == b"VXDS"
        out.append(arm9[s:s + hdr[10] + 8 * hdr[11]])
    return out, arm9[0x2470A0:0x2480E0]


if __name__ == "__main__":
    import sys
    arm9 = open(sys.argv[1], "rb").read()
    streams, dtcm = find_streams(arm9)
    for i, s in enumerate(streams):
        r = parse_vx(s, dtcm)
        h = r["header"] if "header" in r else None
        print(f"stream {i}: {len(s)} bytes", {k: v for k, v in (h or {}).items() if k != "magic"} if h else "",
              "frames parsed:", len(r.get("frames", [])))
