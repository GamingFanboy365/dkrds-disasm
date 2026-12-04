"""Pure-Python decoder for the Actimagine VX (VXDS) streams of the DKR DS Download Station demo.
Written from the demo's ARM9 disassembly (ITCM VxFrame_DecodeMacroblocks / VxAudio_* and the
main-RAM VxPlayer_*), see docs/formats.md "Demo: embedded video (VX stream)".

API
  header(stream)                       -> dict of the 0x30-byte header
  packets(stream)                      -> list of (frame, offset, size, audio_blocks_per_channel)
  decode_audio(stream, dtcm, n=None)   -> [left, right]: lists of s16 samples (128 per block)
  decode_frames(stream, dtcm, n)       -> list of n frames, each array('H') of 256*192 RGB555
                                          words (bit 15 set), as VxVideo_YuvToRgb555 writes them
  decode_yuv(stream, dtcm, n)          -> list of n (Y, UV) plane pairs (UV interleaved)
stream = the VXDS bytes (arm9.bin 0x008DE4.. / 0x16F770..), dtcm = arm9.bin[0x2470A0:0x2480E0].

Verified against
the real player code (main-RAM VxPlayer_* + ITCM decoder + DTCM tables) run under unicorn,
called exactly as VxPlayer_PlayVideo calls it:
  audio: all 8225 blocks per channel of stream 1 (16450 blocks, 1,052,800 samples per channel)
         identical, sample for sample;
  video: all 493 frames of both streams identical (Y and UV planes, byte for byte);
  colour: yuv_to_rgb555 identical to the emulated VxVideo_YuvToRgb555 on random planes.
"""
import struct
from array import array


def s32(v):
    v &= 0xFFFFFFFF
    return v - (1 << 32) if v & 0x80000000 else v


# ---------------------------------------------------------------- audio

BLOCK_SIZE = (20, 14, 12, 10)
PULSE_GEOM = {1: (5, 3), 2: (4, 4), 3: (3, 5)}      # halfwords, spacing (table 0x01FFEA08)

class AudioChannel:
    def __init__(self, cb):
        """cb: the 0xC34-byte codebook block of this channel (stream header +0x24)."""
        self.vq = [[struct.unpack_from('<8h', cb, 0x400 * k + 16 * i) for i in range(64)] for k in range(3)]
        self.gain_step = struct.unpack_from('<8h', cb, 0xC00)
        self.base = struct.unpack_from('<8i', cb, 0xC10)
        self.gain0 = struct.unpack_from('<i', cb, 0xC30)[0]
        self.gain = self.gain0
        self.refl = [0] * 8          # state +0x08: the 8 Q15 parameters (reflection coefficients)
        self.taps_old = [0] * 8      # previous block's Q14 taps (+0x28/+0x48 ping-pong)
        self.mem = [0] * 8           # synthesis memory, mem[-1] = newest output
        self.exc = [0] * 256         # excitation history: two blocks (older, newer)

    def _taps(self, base, idx):
        k = [base[j] + self.vq[0][idx[0]][j] + self.vq[1][idx[1]][j] + self.vq[2][idx[2]][j] for j in range(8)]
        self.refl = k
        a = []
        for i in range(8):                       # step-up recursion, Q15 products
            ki = k[i]
            a = [s32(a[j] + (s32(a[i - 1 - j] * ki) >> 15)) for j in range(i)] + [ki]
        return [-(x >> 1) for x in a]            # Q14 taps, negated

    def _synth(self, e, taps):
        m = self.mem; out = []
        for x in e:
            acc = s32(x << 14)
            for j in range(8):
                acc = s32(acc + taps[j] * m[-1 - j])
            y = acc >> 14
            m.append(y); del m[0]
            out.append(y)
        return out

    def decode(self, data, pos):
        """decodes one block at data[pos:]; returns (128 s16 samples, block size)."""
        h0, h1 = struct.unpack_from('<HH', data, pos)
        lag = h0 >> 9
        key = lag == 0x7F
        if key:
            self.gain = self.gain0
            self.mem = [0] * 8
            cur = [0] * 128
        elif lag == 0x7E:
            cur = [0] * 128
        else:
            s = 127 - lag                        # source = exc[s + n]: delay lag + 129
            src = self.exc[s:s + 128]
            ramp = list(range(1, 8)) + [8] * 114 + list(range(7, 0, -1))
            cur = [(v >> 1) if r == 8 else (s32(v * r) >> 4) for v, r in zip(src, ramp)]
        self.gain = s32(self.gain_step[(h0 >> 6) & 7] * self.gain) >> 13
        phase, mode = h1 >> 14, (h1 >> 12) & 3
        idx = (h0 & 63, (h1 >> 6) & 63, h1 & 63)
        g = self.gain
        p = pos + 4
        if mode == 0:
            vals, low = [], 0
            for i in range(8):
                w = struct.unpack_from('<H', data, p + 2 * i)[0]
                vals += [(w >> sh) & 7 for sh in (13, 10, 7, 4, 1)]
                low = (low << 1) | (w & 1)
            vals += [(low >> 5) & 7, (low >> 2) & 7]
            for i, v in enumerate(vals):
                cur[phase + 3 * i] = s32(cur[phase + 3 * i] + (2 * v - 7) * g)
        else:
            nh, sp = PULSE_GEOM[mode]
            i = 0
            for hw in range(nh):
                w = struct.unpack_from('<H', data, p + 2 * hw)[0]
                for sh in range(14, -1, -2):
                    v = (w >> sh) & 3
                    cur[phase + sp * i] = s32(cur[phase + sp * i] + (2 * v - 3) * g)
                    i += 1
        if key:
            taps = self._taps(self.base, idx)
            out = self._synth(cur, taps)
            self.exc = [0] * 128 + cur           # older half: stale memory on hardware (see doc)
        else:
            taps = self._taps(self.refl, idx)
            old = self.taps_old
            mid = [(a + b) >> 1 for a, b in zip(taps, old)]
            q1 = [(a + b) >> 1 for a, b in zip(mid, old)]
            q3 = [(a + b) >> 1 for a, b in zip(mid, taps)]
            out = self._synth(cur[0:32], q1) + self._synth(cur[32:64], mid) + \
                  self._synth(cur[64:96], q3) + self._synth(cur[96:128], taps)
            self.exc = self.exc[128:] + cur
        self.taps_old = taps
        return [max(-32768, min(32767, y)) for y in out], BLOCK_SIZE[mode]


# ---------------------------------------------------------------- video
W, H = 256, 192
YSZ, UVSZ = W * H, W * H // 2
CBP = bytes.fromhex('000804020' '11f0f0a050c03100e0d0b0709061e1b1a1d17151812111c14131619')
LEVEL_THRESH = (2, 5, 11, 23, 47, 0x8000)
ZIGZAG = ((0, 0), (0, 1), (1, 0), (2, 0), (1, 1), (0, 2), (0, 3), (1, 2),
          (2, 1), (3, 0), (3, 1), (2, 2), (1, 3), (2, 3), (3, 2), (3, 3))   # (row, col)
DQ_ROWS = ((10, 13, 10, 13, 13, 16, 13, 16), (11, 14, 11, 14, 14, 18, 14, 18),
           (13, 16, 13, 16, 16, 20, 16, 20), (14, 18, 14, 18, 18, 23, 18, 23),
           (16, 20, 16, 20, 20, 25, 20, 25), (18, 23, 18, 23, 23, 29, 23, 29))   # 0x02008CBC
DT = 0x027E0000


def s16(v):
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def s32(v):
    v &= 0xFFFFFFFF
    return v - (1 << 32) if v & 0x80000000 else v


class Bits:
    """LE halfwords, MSB first (VxBits_*)."""
    def __init__(self, data, pos):
        n = (len(data) - pos) // 2
        hw = struct.unpack_from('<%dH' % n, data, pos)
        self.s = ''.join(format(h, '016b') for h in hw)
        self.p = 0

    def peek(self, n):
        return int(self.s[self.p:self.p + n] or '0', 2) if n else 0

    def read(self, n):
        v = self.peek(n); self.p += n; return v

    def ue(self):
        z = self.s.index('1', self.p) - self.p
        self.p += z + 1
        return (1 << z) - 1 + self.read(z)

    def se(self):
        k = self.ue()
        return (k + 1) >> 1 if k & 1 else -(k >> 1)

    def clz(self):
        return self.s.index('1', self.p) - self.p


class VideoDecoder:
    def __init__(self, dtcm, qp=31, slots=5, pixels=True):
        self.pixels = pixels         # False: syntax only (bit positions, no pixel work)
        self.dt = dtcm
        self.dq = [v << (qp // 6) for v in DQ_ROWS[qp % 6]]
        self.nslots = slots
        self.mem = bytearray()
        self.Y, self.UV = [], []
        for i in range(slots):
            self.Y.append(len(self.mem)); self.mem += bytes(YSZ)
            self.UV.append(len(self.mem)); self.mem += b'\x80' * UVSZ
        self.ref_idx = [0, slots - 1, slots - 2, 1]      # ref0, ref1, ref2, dest (player +0x118..+0x124)
        self.oob = []
        self.wrapped_corners = 0     # bilinear corners outside 0..255 (truncation differs per size)
        self.mv = {}            # (mbx, mby) -> packed word x + (y << 8)
        self.ncl, self.ncc = {}, {}

    # ---------- memory helpers ----------
    def rd(self, a):
        return self.mem[a]

    def wr(self, a, v):
        self.mem[a] = v & 0xFF

    # ---------- table helpers ----------
    def tb(self, a): return self.dt[a - DT]
    def tw(self, a): return struct.unpack_from('<I', self.dt, a - DT)[0]

    # ---------- residual ----------
    def coeff4x4(self, nc):
        bs = self.bs
        if nc >= 8:
            v = bs.read(6); t1, tot = v & 3, (v >> 2) + 1
            if t1 > tot: return 0, None
        else:
            sub, lens, k = self.tb(0x027E00CC + nc), 0x027E00CC + self.tb(0x027E00D4 + nc), 0
            while True:
                v = self.tb(0x027E01A8 + 16 * sub + bs.peek(4 * k + 4) % 16)
                if v >= 128: v -= 256
                if v >= 0: break
                sub, k = -v, k + 1
            bs.read(self.tb(lens + v)); tot, t1 = v >> 2, v & 3
            if tot == 0: return 0, None
        if tot < 16:
            t = self.tw(0x027E0060 + 4 * (tot + 3))
            zl = self.tb(t + 16 + bs.peek(self.tb(0x027E0060 + tot - 1)))
            bs.read(self.tb(t + zl))
        else:
            zl = 0
        seq = [0] * (16 - tot - zl)        # written from scan index 15 downwards
        sl = 0
        for i in range(tot):
            if i < t1:
                seq.append(-1 if bs.read(1) else 1)
            else:
                pre = bs.clz(); bs.read(pre + 1)
                if pre == 15:
                    v = bs.read(11) + (15 << sl)
                else:
                    v = bs.read(sl) + (pre << sl)
                if v > LEVEL_THRESH[sl]: nsl = sl + 1
                else: nsl = sl
                sign = bs.read(1)
                v += 1
                seq.append(-v if sign else v)
                sl = nsl
            if i == tot - 1: break
            if zl <= 0: continue
            if zl > 6:
                c = bs.clz() + 1
                if c >= 4: run = c + 3; bs.read(c)
                else: run = 7 - bs.read(3)
            else:
                t = self.tw(0x027E00AC + 4 * (zl + 1))
                run = self.tb(t + 16 + bs.peek(self.tb(0x027E00AC + zl - 1)))
                bs.read(self.tb(t + run))
            seq += [0] * run
            zl -= run
        seq += [0] * zl
        assert len(seq) == 16, len(seq)
        coef = seq[::-1]                    # coef[scan index]
        return tot, coef

    def idct_add(self, coef, addr, step):
        dq = self.dq
        blk = [[0] * 4 for _ in range(4)]
        for i, (r, c) in enumerate(ZIGZAG):
            blk[r][c] = s16(coef[i]) * s16(dq[c + 4 * (r & 1)])
        tmp = [[0] * 4 for _ in range(4)]
        for c in range(4):
            x0, x1, x2, x3 = blk[0][c], blk[1][c], blk[2][c], blk[3][c]
            e0, e1 = x0 + x2, x0 - x2
            e2, e3 = (x1 >> 1) - x3, x1 + (x3 >> 1)
            tmp[0][c], tmp[1][c], tmp[2][c], tmp[3][c] = e0 + e3, e1 + e2, e1 - e2, e0 - e3
        for r in range(4):
            x0, x1, x2, x3 = tmp[r]
            e0, e1 = x0 + x2, x0 - x2
            e2, e3 = (x1 >> 1) - x3, x1 + (x3 >> 1)
            out = (e0 + e3, e1 + e2, e1 - e2, e0 - e3)
            for c in range(4):
                a = addr + r * 0x100 + c * step
                v = self.mem[a] + ((out[c] + 32) >> 6)
                self.mem[a] = 0 if v < 0 else 255 if v > 255 else v

    def residual(self, w, h, x, y):
        dY, dUV = self.Y[self.ref_idx[3]], self.UV[self.ref_idx[3]]
        ncl, ncc = self.ncl, self.ncc
        for yy in range(y, y + h, 8):
            for xx in range(x, x + w, 8):
                cbp = CBP[self.bs.ue()]
                for b, (dx, dy) in enumerate(((0, 0), (4, 0), (0, 4), (4, 4))):
                    bx, by = (xx + dx) >> 2, (yy + dy) >> 2
                    if cbp >> b & 1:
                        p = (ncl.get((bx - 1, by), 0) + ncl.get((bx, by - 1), 0) + 1) >> 1
                        tot, coef = self.coeff4x4(p)
                        ncl[bx, by] = tot
                        if coef and self.pixels: self.idct_add(coef, dY + (yy + dy) * 256 + xx + dx, 1)
                    else:
                        ncl[bx, by] = 0
                cx, cy = xx >> 3, yy >> 3
                if cbp & 16:
                    p = (ncc.get((cx - 1, cy), 0) + ncc.get((cx, cy - 1), 0) + 1) >> 1
                    a = dUV + (yy >> 1) * 256 + xx
                    tu, cu = self.coeff4x4(p)
                    if cu and self.pixels: self.idct_add(cu, a, 2)
                    tv, cv = self.coeff4x4(p)
                    if cv and self.pixels: self.idct_add(cv, a + 1, 2)
                    ncc[cx, cy] = (tu + tv + 1) >> 1
                else:
                    ncc[cx, cy] = 0

    def clear_nc(self, w, h, x, y):
        for by in range(y >> 2, (y + h) >> 2):
            for bx in range(x >> 2, (x + w) >> 2): self.ncl[bx, by] = 0
        for cy in range(y >> 3, (y + h) >> 3):
            for cx in range(x >> 3, (x + w) >> 3): self.ncc[cx, cy] = 0

    # ---------- motion compensation ----------
    def copy(self, ref, w, h, x, y, mvx, mvy, store=True):
        if store:
            self.mv[self.mb] = s32(mvx + (mvy << 8))
        if not self.pixels: return
        m = self.mem
        sY, dY = self.Y[self.ref_idx[ref]], self.Y[self.ref_idx[3]]
        so = sY + y * 256 + x + mvx + mvy * 256
        do = dY + y * 256 + x
        self.chk(sY, YSZ, so, h, w)
        for r in range(h):
            m[do + r * 256:do + r * 256 + w] = m[so + r * 256:so + r * 256 + w]
        sUV, dUV = self.UV[self.ref_idx[ref]], self.UV[self.ref_idx[3]]
        so = sUV + (y >> 1) * 256 + x + (mvx & ~1) + (mvy & ~1) * 128
        do = dUV + (y >> 1) * 256 + x
        self.chk(sUV, UVSZ, so, h // 2, w)
        for r in range(h // 2):
            m[do + r * 256:do + r * 256 + w] = m[so + r * 256:so + r * 256 + w]

    def chk(self, base, size, so, rows, w):
        if so < base or so + (rows - 1) * 256 + w > base + size:
            self.oob.append((self.frame_no, self.mb, base, so - base, rows, w))

    def add_dc(self, w, h, x, y):
        bs = self.bs
        mvx = bs.se(); mvy = bs.se()
        dy = bs.se(); du = bs.se(); dv = bs.se()
        if not self.pixels: return
        m = self.mem
        sY, dY = self.Y[self.ref_idx[0]], self.Y[self.ref_idx[3]]
        so = sY + y * 256 + x + mvx + mvy * 256
        do = dY + y * 256 + x
        self.chk(sY, YSZ, so, h, w)
        for r in range(h):
            for c in range(w):
                v = m[so + r * 256 + c] + 2 * dy
                m[do + r * 256 + c] = 0 if v < 0 else 255 if v > 255 else v
        sUV, dUV = self.UV[self.ref_idx[0]], self.UV[self.ref_idx[3]]
        so = sUV + (y >> 1) * 256 + x + (mvx & ~1) + (mvy & ~1) * 128
        do = dUV + (y >> 1) * 256 + x
        self.chk(sUV, UVSZ, so, h // 2, w)
        for r in range(h // 2):
            for c in range(w):
                v = m[so + r * 256 + c] + 2 * (dv if c & 1 else du)
                m[do + r * 256 + c] = 0 if v < 0 else 255 if v > 255 else v

    # ---------- bilinear / plane fill ----------
    def fill(self, base, w, h, step, creg):
        """corner (h-1, w-1) already stored; creg = value used for the top level
        (the un-truncated register value for the 'regC' fill functions)."""
        m = self.mem
        def P(r, c): return base + r * 256 + c * step
        def avg(a, b): return ((a + b) >> 1) & 0xFF
        def f(x0, y0, w, h, C):
            if w == 1 and h == 1: return
            cr, cc = y0 + h - 1, x0 + w - 1
            if C is None: C = m[P(cr, cc)]
            if w >= 2 and h >= 2:
                b = avg(m[P(cr, x0 - 1)], C); m[P(cr, x0 + w // 2 - 1)] = b
                r = avg(m[P(y0 - 1, cc)], C); m[P(y0 + h // 2 - 1, cc)] = r
                if (w.bit_length() - h.bit_length()) % 2 == 0:
                    m[P(y0 + h // 2 - 1, x0 + w // 2 - 1)] = avg(b, m[P(y0 - 1, x0 + w // 2 - 1)])
                else:
                    m[P(y0 + h // 2 - 1, x0 + w // 2 - 1)] = avg(r, m[P(y0 + h // 2 - 1, x0 - 1)])
                for qy in (0, 1):
                    for qx in (0, 1):
                        f(x0 + qx * w // 2, y0 + qy * h // 2, w // 2, h // 2, None)
            elif w == 1:
                m[P(y0 + h // 2 - 1, x0)] = avg(m[P(y0 - 1, x0)], C)
                f(x0, y0, 1, h // 2, None); f(x0, y0 + h // 2, 1, h // 2, None)
            else:
                m[P(y0, x0 + w // 2 - 1)] = avg(m[P(y0, x0 - 1)], C)
                f(x0, y0, w // 2, 1, None); f(x0 + w // 2, y0, w // 2, 1, None)
        f(0, 0, w, h, creg)

    LUMA_REGC = {(16, 16), (16, 8), (16, 4), (8, 16), (4, 16)}
    CHROMA_REGC = {(8, 8), (8, 4), (8, 2), (4, 8), (2, 8), (2, 2)}

    def bilinear(self, w, h, x, y):
        if not self.pixels:
            for _ in range(3): self.bs.se()
            return
        m = self.mem
        dY, dUV = self.Y[self.ref_idx[3]], self.UV[self.ref_idx[3]]
        a = dY + y * 256 + x
        c = ((m[a - 256 + w - 1] + m[a + (h - 1) * 256 - 1] + 1) >> 1) + 2 * self.bs.se()
        if not 0 <= c <= 255: self.wrapped_corners += 1
        m[a + (h - 1) * 256 + w - 1] = c & 0xFF
        self.fill(a, w, h, 1, c if (w, h) in self.LUMA_REGC else None)
        a = dUV + (y >> 1) * 256 + x
        cw, ch = w // 2, h // 2
        for k in (0, 1):
            b = a + k
            c = ((m[b - 256 + 2 * (cw - 1)] + m[b + (ch - 1) * 256 - 2] + 1) >> 1) + 2 * self.bs.se()
            if not 0 <= c <= 255: self.wrapped_corners += 1
            m[b + (ch - 1) * 256 + 2 * (cw - 1)] = c & 0xFF
            self.fill(b, cw, ch, 2, c if (cw, ch) in self.CHROMA_REGC else None)

    # ---------- intra ----------
    def intra_luma(self, mode, w, h, x, y):
        m = self.mem
        a = self.Y[self.ref_idx[3]] + y * 256 + x
        off = y * 256 + x
        if mode == 0:
            row = m[a - 256:a - 256 + w]
            for r in range(h): m[a + r * 256:a + r * 256 + w] = row
        elif mode == 1:
            for r in range(h):
                m[a + r * 256:a + r * 256 + w] = bytes([m[a + r * 256 - 1]]) * w
        elif mode == 2:
            sh = {4: 2, 8: 3, 16: 4}
            if off == 0: v = 0x80
            elif off & 0xFF == 0:
                v = (sum(m[a - 256:a - 256 + w]) + (w >> 1)) >> sh[w]
            elif off >> 8 == 0:
                v = (sum(m[a + r * 256 - 1] for r in range(h)) + (h >> 1)) >> sh[h]
            else:
                t = (sum(m[a - 256:a - 256 + w]) + (w >> 1)) >> sh[w]
                l = (sum(m[a + r * 256 - 1] for r in range(h)) + (h >> 1)) >> sh[h]
                v = (t + l + 1) >> 1
            for r in range(h): m[a + r * 256:a + r * 256 + w] = bytes([v]) * w
        elif mode == 3:
            c = (m[a - 256 + w - 1] + m[a + (h - 1) * 256 - 1] + 1) >> 1
            m[a + (h - 1) * 256 + w - 1] = c
            self.fill(a, w, h, 1, c)
        else:
            raise ValueError('luma intra mode %d' % mode)

    def intra_chroma(self, mode, w, h, x, y):
        m = self.mem
        a = self.UV[self.ref_idx[3]] + (y >> 1) * 256 + x
        off = (y >> 1) * 256 + x
        cw, ch = w // 2, h // 2
        if mode == 0:
            sh = {2: 1, 4: 2, 8: 3}
            def top(k): return (sum(m[a - 256 + 2 * i + k] for i in range(cw)) + (cw >> 1)) >> sh[cw]
            def left(k): return (sum(m[a + r * 256 - 2 + k] for r in range(ch)) + (ch >> 1)) >> sh[ch]
            if off == 0: u = v = 0x80
            elif off & 0xFF == 0: u, v = top(0), top(1)
            elif off >> 8 == 0: u, v = left(0), left(1)
            else: u, v = (top(0) + left(0) + 1) >> 1, (top(1) + left(1) + 1) >> 1
            for r in range(ch): m[a + r * 256:a + r * 256 + w] = bytes([u, v]) * cw
        elif mode == 1:
            for r in range(ch):
                m[a + r * 256:a + r * 256 + w] = bytes(m[a + r * 256 - 2:a + r * 256]) * cw
        elif mode == 2:
            row = m[a - 256:a - 256 + w]
            for r in range(ch): m[a + r * 256:a + r * 256 + w] = row
        elif mode == 3:
            cs = []
            for k in (0, 1):
                b = a + k
                c = (m[b - 256 + 2 * (cw - 1)] + m[b + (ch - 1) * 256 - 2] + 1) >> 1
                cs.append(c)
            for k in (0, 1):
                b = a + k
                m[b + (ch - 1) * 256 + 2 * (cw - 1)] = cs[k]
            for k in (0, 1):
                self.fill(a + k, cw, ch, 2, cs[k])
        else:
            raise ValueError('chroma intra mode %d' % mode)

    def intra(self, w, h, x, y):
        lm = self.bs.ue(); cm = self.bs.ue()
        if not self.pixels: return
        self.intra_luma(lm, w, h, x, y)
        self.intra_chroma(cm, w, h, x, y)

    def pred4x4(self, mode, a, off):
        m = self.mem
        T = [m[a - 256 + i] for i in range(8)]
        L = [m[a + r * 256 - 1] for r in range(4)]
        Q = m[a - 257]
        def put(r, c, v): m[a + r * 256 + c] = v
        if mode == 0:
            for r in range(4): m[a + r * 256:a + r * 256 + 4] = bytes(T[:4])
        elif mode == 1:
            for r in range(4): m[a + r * 256:a + r * 256 + 4] = bytes([L[r]]) * 4
        elif mode == 2:
            if off == 0: v = 0x80
            else:
                s, n = 0, 1
                if off & 0xFF: s += sum(L) + 2; n += 1
                if off >> 8: s += sum(T[:4]) + 2; n += 1
                v = s >> n
            for r in range(4): m[a + r * 256:a + r * 256 + 4] = bytes([v]) * 4
        elif mode == 3:
            for r in range(4):
                for c in range(4):
                    i = r + c
                    put(r, c, (T[i] + 2 * T[i + 1] + T[min(i + 2, 7)] + 2) >> 2)
        elif mode == 4:
            E = L[::-1] + [Q] + T[:4]          # e[0]=L3 .. e[3]=L0, e[4]=Q, e[5..8]=T0..T3
            for r in range(4):
                for c in range(4):
                    k = 4 + c - r
                    put(r, c, (E[k - 1] + 2 * E[k] + E[k + 1] + 2) >> 2)
        elif mode == 5:   # vertical-right
            for r in range(4):
                for c in range(4):
                    z = 2 * c - r
                    if z >= 0 and z % 2 == 0:
                        i = c - (r >> 1)
                        p0 = Q if i == 0 else T[i - 1]
                        put(r, c, (p0 + T[i] + 1) >> 1)
                    elif z >= 0:
                        i = c - (r >> 1)
                        def p(k): return Q if k == -1 else T[k]
                        put(r, c, (p(i - 2) + 2 * p(i - 1) + p(i) + 2) >> 2)
                    elif z == -1:
                        put(r, c, (L[0] + 2 * Q + T[0] + 2) >> 2)
                    else:
                        # z = -2 or -3: left side
                        k = r - 1
                        def l(j): return Q if j == -1 else L[j]
                        put(r, c, (l(k) + 2 * l(k - 1) + l(k - 2) + 2) >> 2)
        elif mode == 6:   # horizontal-down
            def l(j): return Q if j == -1 else L[j]
            def t(j): return Q if j == -1 else T[j]
            for r in range(4):
                for c in range(4):
                    z = 2 * r - c
                    if z >= 0 and z % 2 == 0:
                        i = r - (c >> 1)
                        put(r, c, (l(i - 1) + l(i) + 1) >> 1)
                    elif z >= 0:
                        i = r - (c >> 1)
                        put(r, c, (l(i - 2) + 2 * l(i - 1) + l(i) + 2) >> 2)
                    elif z == -1:
                        put(r, c, (L[0] + 2 * Q + T[0] + 2) >> 2)
                    else:
                        k = c - 1
                        put(r, c, (t(k) + 2 * t(k - 1) + t(k - 2) + 2) >> 2)
        elif mode == 7:   # vertical-left
            for r in range(4):
                for c in range(4):
                    i = c + (r >> 1)
                    if r % 2 == 0: put(r, c, (T[i] + T[i + 1] + 1) >> 1)
                    else: put(r, c, (T[i] + 2 * T[i + 1] + T[i + 2] + 2) >> 2)
        elif mode == 8:   # horizontal-up
            for r in range(4):
                for c in range(4):
                    z = r * 2 + c
                    if z > 5: put(r, c, L[3])
                    elif z == 5: put(r, c, (L[2] + 3 * L[3] + 2) >> 2)
                    elif z % 2 == 0:
                        i = r + (c >> 1)
                        put(r, c, (L[i] + L[i + 1] + 1) >> 1)
                    else:
                        i = r + (c >> 1)
                        put(r, c, (L[i] + 2 * L[i + 1] + L[i + 2] + 2) >> 2)
        else:
            raise ValueError('4x4 mode %d' % mode)

    def intra4x4(self, w, h, x, y):
        bs = self.bs
        cache = [[9] * 5 for _ in range(5)]    # ctx +0x59.. 5-wide grid, border row/col stay 9
        dY = self.Y[self.ref_idx[3]]
        for r in range(h // 4):
            for c in range(w // 4):
                pm = min(cache[r][c + 1], cache[r + 1][c])
                if pm == 9: pm = 2
                if bs.read(1): mode = pm
                else:
                    rem = bs.read(3)
                    mode = rem + 1 if rem >= pm else rem
                cache[r + 1][c + 1] = mode
                off = (y + 4 * r) * 256 + x + 4 * c
                if self.pixels: self.pred4x4(mode, dY + off, off)
        cm = bs.ue()
        if self.pixels: self.intra_chroma(cm, w, h, x, y)

    # ---------- block tree ----------
    def block(self, w, h, x, y):
        bs = self.bs
        t = bs.ue()
        big = w >= 8 and h >= 8
        if t >= (24 if big else 16): raise ValueError('mode %d %dx%d' % (t, w, h))
        res = t in (8, 10, 12, 13, 16, 17, 18, 19, 20, 21, 22, 23)
        base = {8: 0, 13: 2, 10: 3, 12: 1, 16: 4, 17: 5, 18: 6, 19: 15, 20: 9, 21: 14, 22: 11, 23: 7}.get(t, t)
        if not big and res: raise ValueError('res mode in small block')
        px, py = self.pred
        if base == 0:
            if w == 2: raise ValueError('splitLR in w2')
            self.block(w // 2, h, x, y); self.block(w // 2, h, x + w // 2, y)
        elif base == 2:
            if h == 2: raise ValueError('splitTB in h2')
            self.block(w, h // 2, x, y); self.block(w, h // 2, x, y + h // 2)
        elif base in (1, 9, 14):
            self.copy({1: 0, 9: 1, 14: 2}[base], w, h, x, y, px, py)
        elif base in (4, 5, 6):
            dx = bs.se(); dy = bs.se()
            self.copy(base - 4, w, h, x, y, px + dx, py + dy)
        elif base == 3:
            self.add_dc(w, h, x, y)
        elif base == 7:
            self.bilinear(w, h, x, y)
        elif base == 11:
            if w > 2 and h > 2: self.intra(w, h, x, y)
        elif base == 15:
            if w > 2 and h > 2: self.intra4x4(w, h, x, y)
        if big:
            if res: self.residual(w, h, x, y)
            elif (base == 0 and w >= 16) or (base == 2 and h >= 16): pass
            else: self.clear_nc(w, h, x, y)

    def mvget(self, k):
        v = self.mv.get(k, 0)
        x = v & 0xFF
        if x >= 128: x -= 256
        yv = v >> 8
        if x < 0: yv += 1
        return x, yv

    def decode_frame(self, data, pos, frame_no=0):
        """decodes the video part of one packet (data[pos:] = video bitstream); returns bytes used."""
        self.frame_no = frame_no
        self.bs = Bits(data, pos)
        for mby in range(H // 16):
            for mbx in range(W // 16):
                self.mb = (mbx, mby)
                self.mv[self.mb] = 0
                a = self.mvget((mbx - 1, mby)); b = self.mvget((mbx, mby - 1)); c = self.mvget((mbx + 1, mby - 1))
                if mbx == W // 16 - 1: c = (0, 0)
                med = lambda p, q, r: p + q + r - min(p, q, r) - max(p, q, r)
                self.pred = (med(a[0], b[0], c[0]), med(a[1], b[1], c[1]))
                self.block(16, 16, mbx * 16, mby * 16)
        used = ((self.bs.p + 15) >> 4) * 2
        # rotate ring indices (VxPlayer_DecodeFrame increments all four, mod slot count)
        self.last_dest = self.ref_idx[3]
        self.ref_idx = [(i + 1) % self.nslots for i in self.ref_idx]
        return used

    def planes(self, slot):
        return bytes(self.mem[self.Y[slot]:self.Y[slot] + YSZ]), bytes(self.mem[self.UV[slot]:self.UV[slot] + UVSZ])


# ---------------------------------------------------------------- container / API
HEADER_KEYS = ('magic frames width height fps_16_16 qp sample_rate channels '
               'max_read codebook_offset seek_offset seek_count').split()


def header(stream):
    h = dict(zip(HEADER_KEYS, struct.unpack_from('<4s11I', stream, 0)))
    if h['magic'] != b'VXDS': raise ValueError('not a VXDS stream')
    return h


def packets(stream):
    h = header(stream)
    pos = struct.unpack_from('<II', stream, h['seek_offset'])[1]     # seek entry 0: (0, 0x30)
    out = []
    for f in range(h['frames']):
        size, nblk = struct.unpack_from('<HH', stream, pos)
        out.append((f, pos, size, nblk))
        pos += 2 + size
    return out


def decode_audio(stream, dtcm, n=None):
    """PCM of the first n frames (all by default); the video syntax is parsed (no pixels)
    to find where each packet's audio blocks start."""
    h = header(stream)
    chans = [AudioChannel(stream[h['codebook_offset'] + 0xC34 * c:][:0xC34]) for c in range(h['channels'])]
    out = [[] for _ in chans]
    vd = VideoDecoder(dtcm, h['qp'], pixels=False)
    for f, pos, size, nblk in packets(stream)[:n]:
        p = pos + 4 + vd.decode_frame(stream, pos + 4, f)
        for b in range(nblk):
            for c, ch in enumerate(chans):
                pcm, used = ch.decode(stream, p)
                out[c] += pcm
                p += used
    return out


def decode_yuv(stream, dtcm, n):
    h = header(stream)
    vd = VideoDecoder(dtcm, h['qp'])
    res = []
    for f, pos, size, nblk in packets(stream)[:n]:
        vd.decode_frame(stream, pos + 4, f)
        res.append(vd.planes(vd.last_dest))
    return res


def yuv_to_rgb555(Y, UV, dtcm, w=256, h=192):
    """VxVideo_YuvToRgb555: clamp tables at DTCM 0x027E0B40 (R, G) and +0x300 (B, with 0x20 =
    bit 15 of the word); 2x2 dither: Y - 4 where x + y is odd."""
    T = 0xB40
    out = array('H', bytes(2 * w * h))
    for y in range(h):
        for x in range(w):
            u = UV[(y >> 1) * 256 + (x & ~1)] - 128
            v = UV[(y >> 1) * 256 + (x & ~1) + 1] - 128
            yy = Y[y * 256 + x] - (4 if (x + y) & 1 else 0)
            out[y * w + x] = (dtcm[T + yy + 2 * v] | dtcm[T + yy - (v + (u >> 1))] << 5
                              | dtcm[T + 0x300 + yy + 2 * u] << 10)
    return out


def decode_frames(stream, dtcm, n):
    return [yuv_to_rgb555(Y, UV, dtcm) for Y, UV in decode_yuv(stream, dtcm, n)]


if __name__ == '__main__':
    # usage: python3 tools/vxdecode.py build/demo/extract/arm9.bin out.wav
    import sys, wave
    arm9 = open(sys.argv[1], 'rb').read()
    dt = arm9[0x2470A0:0x2480E0]
    s1 = arm9[0x8DE4:0x16F770]
    L, R = decode_audio(s1, dt)
    with wave.open(sys.argv[2], 'wb') as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(header(s1)['sample_rate'])
        wv.writeframes(b''.join(struct.pack('<hh', a, b) for a, b in zip(L, R)))
    print(len(L), 'samples per channel written to', sys.argv[2])
