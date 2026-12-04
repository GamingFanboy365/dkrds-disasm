#!/usr/bin/env python3
"""Matching ARM/Thumb disassembler for Diddy Kong Racing DS.

usage: tools/disasm.py <ver> [--raw-file FILE]

Reads build/<ver>/extract/, discovers code by recursive descent (plus a
prologue sweep and pointer scan), and writes GNU-as source to asm/<ver>/:

  asm/<ver>/<module>.s           top-level file per module (includes chunks)
  asm/<ver>/<module>/*.s         code/data, split at function boundaries
  asm/<ver>/<module>.ld          linker script
  asm/<ver>/<module>_ext.inc     absolute symbols for other modules
  config/<ver>/symbols_<module>.txt   discovered functions

Instructions that do not round-trip through GNU as are emitted as raw
`.inst`/`.word` with the disassembly in a comment; tools/verify.py finds
them and writes config/<ver>/raw_<module>.txt.
"""
import json
import math
import os
import re
import struct
import sys

import capstone
from capstone import arm_const as A

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402

BAD_GROUPS = {A.ARM_GRP_V6, A.ARM_GRP_V6T2, A.ARM_GRP_V7, A.ARM_GRP_V8, A.ARM_GRP_V6M,
              A.ARM_GRP_THUMB2, A.ARM_GRP_THUMB2DSP, A.ARM_GRP_NEON, A.ARM_GRP_VFP2,
              A.ARM_GRP_VFP3, A.ARM_GRP_VFP4, A.ARM_GRP_DPVFP, A.ARM_GRP_FPARMV8,
              A.ARM_GRP_CRC, A.ARM_GRP_CRYPTO, A.ARM_GRP_DATABARRIER, A.ARM_GRP_DIVIDE,
              A.ARM_GRP_MCLASS, A.ARM_GRP_TRUSTZONE, A.ARM_GRP_VIRTUALIZATION,
              A.ARM_GRP_T2EXTRACTPACK, A.ARM_GRP_FPVMLX, A.ARM_GRP_MULTPRO}

CS_ARM = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
CS_THUMB = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
for _c in (CS_ARM, CS_THUMB):
    _c.detail = True

PCREL = re.compile(r"\[pc, #(-?0x[0-9a-f]+|-?\d+)\]")
IMM_TARGET = re.compile(r"^#(-?0x[0-9a-f]+|-?\d+)$")


def is_ptr_range(v, cpu):
    # main RAM incl. the 0x027Exxxx mirror used for DTCM (ARM9) and the
    # ARM7's main-memory autoload; ITCM (ARM9); shared/ARM7 WRAM (ARM7)
    if cpu == 9:
        return 0x01FF8000 <= v < 0x02000000 or 0x02000000 <= v < 0x02800000
    return 0x02000000 <= v < 0x02800000 or 0x037F8000 <= v < 0x03810000


class Insn:
    __slots__ = ("addr", "size", "thumb", "mn", "ops", "raw", "target", "pool", "kind", "cs", "adr",
                 "forceraw")

    def __init__(self, i, thumb):
        self.addr, self.size, self.thumb = i.address, i.size, thumb
        self.mn, self.ops, self.raw = i.mnemonic, i.op_str, bytes(i.bytes)
        self.target = None   # branch target
        self.pool = None     # pc-relative literal address
        self.kind = None     # 'call' / 'jump' / None
        self.adr = None      # address computed by adr / add rX, pc, #imm
        self.forceraw = False  # emit as .inst (encoding GNU as will not produce)


class _FakeCs:
    """Minimal stand-in for a capstone instruction (hand-decoded encodings)."""
    def __init__(self, addr, raw, mn, ops):
        self.address, self.size, self.bytes = addr, 4, raw
        self.mnemonic, self.op_str = mn, ops
        self.cc, self.id, self.operands, self.groups = A.ARM_CC_AL, 0, [], []


CONDS = ["eq", "ne", "hs", "lo", "mi", "pl", "vs", "vc", "hi", "ls", "ge", "lt", "gt", "le", "", ""]
REGS = ["r0", "r1", "r2", "r3", "r4", "r5", "r6", "r7", "r8", "sb", "sl", "fp", "ip", "sp", "lr", "pc"]


def decode_long_multiply(addr, b):
    """UMULL/UMLAL/SMULL/SMLAL whose RdHi/RdLo overlap Rm: architecturally
    'unpredictable' before ARMv6 so capstone rejects it, but MWCC emits it
    (e.g. the fixed-point multiply helper) and the ARM946E-S runs it."""
    w = struct.unpack("<I", b)[0]
    if (w & 0x0FC000F0) == 0x00000090 and (w >> 28) != 0xF:
        # MUL/MLA whose Rd overlaps Rm (also 'unpredictable' before ARMv6)
        rd, rn, rs, rm = (w >> 16) & 15, (w >> 12) & 15, (w >> 8) & 15, w & 15
        if 15 in (rd, rs, rm) or (w & (1 << 21) and rn == 15):
            return None
        mn = ("mla" if w & (1 << 21) else "mul") + ("s" if w & (1 << 20) else "") + CONDS[w >> 28]
        ops = f"{REGS[rd]}, {REGS[rm]}, {REGS[rs]}" + (f", {REGS[rn]}" if w & (1 << 21) else "")
        c = _FakeCs(addr, b[:4], mn, ops)
        ins = Insn(c, False)
        ins.cs = c
        return ins
    if (w & 0x0F8000F0) != 0x00800090 or (w >> 28) >= 0xE + 1:
        return None
    cond = w >> 28
    if cond == 0xF:
        return None
    rdhi, rdlo, rs, rm = (w >> 16) & 15, (w >> 12) & 15, (w >> 8) & 15, w & 15
    if 15 in (rdhi, rdlo, rs, rm) or rdhi == rdlo:
        return None
    mn = ["umull", "umlal", "smull", "smlal"][((w >> 22) & 1) << 1 | ((w >> 21) & 1)]
    mn += ("s" if w & (1 << 20) else "") + CONDS[cond]
    c = _FakeCs(addr, b[:4], mn, f"{REGS[rdlo]}, {REGS[rdhi]}, {REGS[rm]}, {REGS[rs]}")
    ins = Insn(c, False)
    ins.cs = c
    return ins   # GNU as accepts these for ARMv5TE with a warning


def decode(mod, addr, thumb):
    b = mod.read(addr, 4) or mod.read(addr, 2)
    if not b:
        return None
    cs = CS_THUMB if thumb else CS_ARM
    if not thumb and len(b) < 4:
        return None
    try:
        i = next(cs.disasm(b, addr, 1))
    except StopIteration:
        return None if thumb else decode_long_multiply(addr, b)
    if any(g in BAD_GROUPS for g in i.groups):
        return None if thumb else decode_long_multiply(addr, b)
    if thumb and i.size == 4 and i.mnemonic not in ("bl", "blx"):
        return None
    if thumb and i.mnemonic == "nop":
        return None
    if i.mnemonic in ("udf", "it", "cbz", "cbnz", "hvc", "smc", "setend", "cps", "cpsid", "cpsie",
                      "srsdb", "srsia", "srsda", "srsib", "rfeia", "rfeda", "rfedb", "rfeib",
                      "yield", "wfe", "wfi", "sev", "dbg", "clrex", "pli", "dmb", "dsb", "isb"):
        return None
    if i.id == A.ARM_INS_SVC:
        n = i.operands[0].imm if i.operands else 0
        if (n if thumb else n >> 16) > 0x3F or (not thumb and n & 0xFFFF):
            return None   # not a DS BIOS call
    ins = Insn(i, thumb)
    ins.cs = i
    if i.id in (A.ARM_INS_B, A.ARM_INS_BL, A.ARM_INS_BLX) and len(i.operands) == 1 \
            and i.operands[0].type == A.ARM_OP_IMM:
        ins.target = i.operands[0].imm
        ins.kind = "jump" if i.id == A.ARM_INS_B else "call"
        if not is_ptr_range(ins.target, mod.cpu):
            return None
        if ins.kind == "jump" and mod.seg_of(ins.target) is not mod.seg_of(addr):
            return None   # local branches never leave their section
    m = PCREL.search(i.op_str)
    if m and i.mnemonic.startswith("ldr") and not i.mnemonic.startswith(("ldrd", "ldrex")):
        if "!" not in i.op_str and "], " not in i.op_str:
            pc = (addr + 4) & ~3 if thumb else addr + 8
            ins.pool = pc + int(m.group(1), 0)
    if thumb and i.mnemonic == "adr":
        m = re.match(r"(\w+), #(0x[0-9a-f]+|\d+)$", i.op_str)
        if m:
            ins.adr = ((addr + 4) & ~3) + int(m.group(2), 0)
    elif not thumb and i.mnemonic in ("add", "sub") and i.cc == A.ARM_CC_AL:
        m = re.match(r"(\w+), pc, #(0x[0-9a-f]+|\d+)$", i.op_str)
        if m:
            v = int(m.group(2), 0)
            ins.adr = addr + 8 + (v if i.mnemonic == "add" else -v)
    return ins


def is_terminator(ins):
    i = ins.cs
    al = i.cc in (A.ARM_CC_AL, A.ARM_CC_INVALID)
    if not al:
        return False
    mn = ins.mn
    if i.id == A.ARM_INS_B:
        return True
    if i.id == A.ARM_INS_BX:
        return True
    if mn in ("pop",) and "pc" in ins.ops:
        return True
    if mn.startswith("ldm") and "pc" in ins.ops:
        return True
    if i.id == A.ARM_INS_BLX and i.operands and i.operands[0].type == A.ARM_OP_REG:
        return False
    # writes to pc
    if i.operands and i.operands[0].type == A.ARM_OP_REG and i.operands[0].reg == A.ARM_REG_PC:
        if mn.split(".")[0] in ("mov", "ldr", "add", "sub", "movs", "adds", "subs", "orr", "bic"):
            return True
    return False


class Disasm:
    def __init__(self, mod, raw=()):
        self.m = mod
        self.code = {}        # addr -> Insn
        self.owner = {}       # byte addr -> insn start addr (for code bytes)
        self.pool = set()     # word addrs used as literal pool
        self.funcs = {}       # addr -> thumb
        self.labels = {}      # addr -> thumb (branch targets)
        self.ext_refs = []    # (target, thumb, kind) pointing outside module
        self.raw = set(raw)
        self.switch_tables = {}  # addr -> (count, kind)
        self.thumb_tables = {}   # table addr -> (count, base address for offsets)
        self.not_funcs = set()   # bl/b targets that are labels inside a function (code_<module>.txt 'label')
        self.data_ranges = []    # [(start, end)] never decoded as code (config/<ver>/data_<module>.txt)

    def forced(self, a):
        for lo, hi, _ in self.data_ranges:
            if lo <= a < hi:
                return True
        return False

    def opaque(self, a):
        """In a data range whose words must not be read as pointers."""
        for lo, hi, ptr in self.data_ranges:
            if lo <= a < hi:
                return not ptr
        return False

    def in_mod(self, a):
        return self.m.seg_of(a) is not None

    _ent_cache = None

    def noisy(self, a):
        """True if the 512 bytes around a look like compressed/random data
        (Shannon entropy >= 7.0 bits/byte; real code here is <= ~6.8)."""
        if self._ent_cache is None:
            self._ent_cache = {}
        s = self.m.seg_of(a)
        if s is None:
            return True
        o = s.file_off + (a - s.vaddr)
        key = o >> 6
        if key not in self._ent_cache:
            lo = max(0, (key << 6) - 256)
            b = self.m.data[lo:lo + 512]
            c = {}
            for x in b:
                c[x] = c.get(x, 0) + 1
            n = len(b)
            self._ent_cache[key] = -sum(v / n * math.log2(v / n) for v in c.values()) >= 7.0
        return self._ent_cache[key]

    # --- discovery -------------------------------------------------------
    def trial(self, addr, thumb, limit=4000):
        """Linear decode until a terminator; True if it looks like real code."""
        a = addr
        n = 0
        while n < limit:
            if a in self.pool or (a in self.owner and self.owner[a] != a) or self.forced(a):
                return False
            if a in self.code:
                return self.code[a].thumb == thumb
            ins = decode(self.m, a, thumb)
            if ins is None:
                return False
            if ins.target is not None and ins.kind == "jump" and not self.in_mod(ins.target):
                return False
            if ins.pool is not None and (not self.in_mod(ins.pool) or ins.pool & 3):
                return False
            n += 1
            if is_terminator(ins):
                return True
            a += ins.size
        return False

    def run(self, seeds):
        work = list(seeds)
        while work:
            addr, thumb = work.pop()
            if thumb is None:
                continue
            a = addr
            while True:
                if not self.in_mod(a) or a in self.pool or self.forced(a):
                    break
                if a in self.code:
                    break
                if a in self.owner:
                    break
                ins = decode(self.m, a, thumb)
                if ins is None:
                    break
                if any((a + k) in self.owner or (a + k) in self.pool for k in range(1, ins.size)):
                    break
                self.code[a] = ins
                for k in range(ins.size):
                    self.owner[a + k] = a
                if ins.pool is not None and self.in_mod(ins.pool):
                    self.mark_pool(ins.pool, ins.cs.mnemonic)
                if ins.target is not None:
                    tthumb = thumb
                    if ins.mn == "blx":
                        tthumb = not thumb
                    if self.in_mod(ins.target):
                        if ins.kind == "call" and self.noisy(ins.target) \
                                and not self.short_stub(ins.target, tthumb):
                            pass  # real code does not call into compressed data
                        else:
                            if ins.kind == "call":
                                self.funcs.setdefault(ins.target, tthumb)
                            else:
                                self.labels[ins.target] = tthumb
                            work.append((ins.target, tthumb))
                    else:
                        self.ext_refs.append((ins.target, tthumb, ins.kind, a))
                sw = self.switch(ins)
                if sw:
                    work.extend(sw)
                if is_terminator(ins):
                    break
                a += ins.size

    def mark_pool(self, p, mn):
        size = 4
        if mn.startswith(("ldrh", "ldrsh")):
            size = 2
        elif mn.startswith(("ldrb", "ldrsb")):
            size = 1
        for k in range(0, size, 1):
            self.pool.add(p + k)
        # pool bytes win over speculative code
        for k in range(size):
            st = self.owner.get(p + k)
            if st is not None:
                self.drop(st)

    def drop(self, st):
        ins = self.code.pop(st, None)
        if ins:
            for k in range(ins.size):
                self.owner.pop(st + k, None)

    def switch(self, ins):
        """Recognise MWCC jump tables; returns new seeds."""
        i = ins.cs
        if ins.thumb:
            return self.thumb_switch(ins)
        # ARM: cmp rN, #k ; addls pc, pc, rN, lsl #2 ; b default ; b case0 ...
        if ins.mn in ("addls", "ldrls") and ins.ops.startswith("pc, pc, "):
            prev = self.code.get(ins.addr - 4)
            mi = re.match(r"pc, pc, (\w+), lsl #2$", ins.ops)
            back = 1
            # the SDK schedules a few flag-neutral instructions between the cmp and the jump
            while prev and mi and prev.mn != "cmp" and back < 4 \
                    and not re.match(r"(cmp|cmn|tst|teq)|\w+s(eq|ne|cs|cc|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)?$", prev.mn) \
                    and not prev.ops.startswith(mi.group(1) + ","):
                back += 1
                prev = self.code.get(ins.addr - 4 * back)
            if prev and prev.mn == "cmp" and mi and not prev.ops.startswith(mi.group(1) + ","):
                prev = None
            if prev and prev.mn == "cmp":
                m = re.match(r"(\w+), #(0x[0-9a-f]+|\d+)$", prev.ops)
                if m:
                    n = int(m.group(2), 0) + 1
                    seeds = []
                    base = ins.addr + 8
                    if ins.mn == "addls":
                        self.switch_tables[ins.addr] = (n, "b")
                        for k in range(n):
                            seeds.append((base + 4 * k, False))
                        seeds.append((ins.addr + 4, False))
                    else:
                        self.switch_tables[ins.addr] = (n, "ptr")
                        for k in range(n):
                            self.mark_pool(base + 4 * k, "ldr")
                            t = self.m.u32(base + 4 * k)
                            if t is not None and self.in_mod(t):
                                self.labels[t] = False
                                seeds.append((t, False))
                        seeds.append((ins.addr + 4, False))
                    return seeds
        return None

    def short_stub(self, a, thumb, limit=6):
        """A tiny leaf stub (e.g. a BIOS-call wrapper hidden among the secure
        area's filler): up to `limit` plain instructions ending in bx lr."""
        for _ in range(limit):
            if self.forced(a):
                return False
            ins = decode(self.m, a, thumb)
            if ins is None or ins.target is not None or ins.pool is not None:
                return False
            if ins.mn == "bx" and ins.ops == "lr":
                return True
            if is_terminator(ins):
                return False
            a += ins.size
        return False

    def thumb_switch(self, ins):
        """MWCC Thumb jump table:
            cmp rI, #k ; bhi default   (or bls/b)
            adds r0, rI, rI
        A:  add r0, pc
            ldrh r0, [r0, #6]
            lsls r0, r0, #0x10
            asrs r0, r0, #0x10
            add pc, r0
            .short off0, off1, ...     ; target = A + 12 + off
        """
        if ins.mn == "bx" and re.match(r"r\d$", ins.ops):
            # SDK variant (the table follows the bx; entries carry the Thumb bit):
            #     adds r0, rI, rI ; add r0, pc ; ldrh r0, [r0, #8]
            #     lsls r0, r0, #0x10 ; asrs r0, r0, #0x10 ; add r0, pc ; bx r0
            #     .short off0, ...      ; target = table + off (odd)
            b = ins.addr
            r = ins.ops
            seq = [self.code.get(b - k) for k in (10, 8, 6, 4, 2)]
            if any(x is None for x in seq):
                return None
            if not (seq[0].mn == "add" and seq[0].ops == f"{r}, pc" and seq[1].mn == "ldrh"
                    and seq[1].ops.endswith(", #8]") and seq[2].mn == "lsls" and seq[3].mn == "asrs"
                    and seq[4].mn == "add" and seq[4].ops == f"{r}, pc"):
                return None
            dbl = self.code.get(b - 12)
            tab = b + 2
            return self._thumb_table(dbl, tab, tab - 1, odd=True)
        if ins.mn != "add" or not re.match(r"pc, r\d$", ins.ops):
            return None
        a = ins.addr
        seq = [self.code.get(a - 8), self.code.get(a - 6), self.code.get(a - 4), self.code.get(a - 2)]
        if any(x is None for x in seq):
            return None
        if not (seq[0].mn == "add" and seq[0].ops.endswith(", pc") and seq[1].mn == "ldrh"
                and seq[1].ops.endswith(", #6]") and seq[2].mn == "lsls" and seq[3].mn == "asrs"):
            return None
        return self._thumb_table(self.code.get(a - 10), a + 2, a - 8 + 12, odd=False)

    def _thumb_table(self, dbl, tab, base, odd):
        """Shared part of the Thumb jump tables: `dbl` is the `adds rX, rI, rI` that
        doubles the index, `tab` the first table entry, case target = base + offset
        (`odd`: offsets carry the Thumb bit)."""
        mm = re.match(r"(r\d), (r\d), (r\d)$", dbl.ops) if dbl and dbl.mn == "adds" else None
        if not mm or mm.group(2) != mm.group(3):
            return None
        idx = mm.group(2)
        n = None

        def prev(x):
            st = self.owner.get(x - 1)
            return self.code.get(st) if st is not None else None

        p = prev(dbl.addr)
        lo = 0
        for _ in range(12):
            if p is None:
                break
            # range switches: cmp rS, #hi ; bgt ; adds rI, rS, #0 ; subs rI, #lo ; bmi
            ms = re.match(rf"{idx}, #(0x[0-9a-f]+|\d+)$", p.ops) if p.mn == "subs" else None
            if ms:
                lo += int(ms.group(1), 0)
                p = prev(p.addr)
                continue
            ma = re.match(rf"{idx}, (r\d), #0$", p.ops) if p.mn == "adds" else None
            if ma:
                idx = ma.group(1)
                p = prev(p.addr)
                continue
            mm = re.match(rf"{idx}, #(0x[0-9a-f]+|\d+)$", p.ops) if p.mn == "cmp" else None
            if mm:
                nxt = self.code.get(p.addr + 2)
                if int(mm.group(1), 0) == 0 and nxt is not None and nxt.mn in ("blt", "bmi"):
                    p = prev(p.addr)    # the lower-bound check of `cmp #hi ; bgt ; cmp #0 ; blt`
                    continue
                n = int(mm.group(1), 0) + 1 - lo
                break
            mr = re.match(rf"{idx}, (r\d+)$", p.ops) if p.mn == "cmp" else None
            if mr:
                # limit loaded from a literal pool a few instructions earlier
                lp = prev(p.addr)
                for _ in range(6):
                    if lp is None:
                        break
                    if lp.pool is not None and lp.ops.startswith(mr.group(1) + ","):
                        v = self.m.u32(lp.pool)
                        if v is not None and v < 0x400:
                            n = v + 1
                        break
                    lp = prev(lp.addr)
                break
            if p.mn in ("bx", "pop") or (p.ops.split(",")[0] == idx
                                          and not p.mn.startswith(("str", "cmp", "tst", "push"))):
                break  # left the block, or the index register is overwritten
            p = prev(p.addr)
        if n is None or n > 512:
            return None
        tab_end = tab + 2 * n
        if any(x in self.owner or x in self.pool for x in range(tab, tab_end)):
            return None
        seeds = []
        for k in range(n):
            raw = self.m.read(tab + 2 * k, 2)
            if raw is None:
                return None
            off = struct.unpack("<h", raw)[0]
            if odd and not off & 1:
                return None
            t = base + off
            if not self.in_mod(t) or tab - 0x2000 > t or (tab <= t < tab_end) \
                    or t > tab_end + 0x2000 or t & 1:
                return None
            seeds.append((t, True))
        for k in range(2 * n):
            self.pool.add(tab + k)
        for t, _ in seeds:
            self.labels[t] = True
        self.thumb_tables[tab] = (n, base)
        return seeds

    def sweep(self):
        """Find functions not reached by control flow: prologue scan + pointers."""
        found = True
        rounds = 0
        while found and rounds < 8:
            found = False
            rounds += 1
            cands = []
            for s in self.m.segments:
                a = s.vaddr
                while a < s.end - 1:
                    if a in self.owner or a in self.pool:
                        a += 2
                        continue
                    if a % 4 == 0:
                        w = self.m.u32(a)
                        if w is not None and (w & 0xFFFF4000) == 0xE92D4000:
                            pw = self.m.u32(a - 4) if a - 4 >= s.vaddr else None
                            if pw == 0xE92D000F and (a - 4) not in self.owner:
                                cands.append((a - 4, False))  # stmdb sp!, {r0-r3}
                            else:
                                cands.append((a, False))
                    hw = struct.unpack("<H", self.m.read(a, 2))[0]
                    if (hw & 0xFF00) == 0xB500:
                        # variadic functions start with push {r0-r3} before
                        # the real prologue; begin the function there
                        pv = self.m.read(a - 2, 2) if a - 2 >= s.vaddr else None
                        if pv is not None and struct.unpack("<H", pv)[0] == 0xB40F \
                                and (a - 2) not in self.owner:
                            cands.append((a - 2, True))
                        else:
                            cands.append((a, True))
                    a += 2
            # data pointers
            for s in self.m.segments:
                for a in range(s.vaddr, s.end - 3, 4):
                    if a in self.owner:
                        continue
                    v = self.m.u32(a)
                    if v is None or not self.in_mod(v & ~1) or v in self.owner:
                        continue
                    t = v & ~1
                    if t in self.owner or t in self.pool or t in self.not_funcs:
                        continue
                    if v & 1:
                        cands.append((t, True))
                    elif v % 4 == 0:
                        cands.append((t, False))
            seen = set()
            for a, th in cands:
                if (a, th) in seen or a in self.owner or a in self.not_funcs:
                    continue
                seen.add((a, th))
                if self.noisy(a):
                    continue
                if self.trial(a, th):
                    self.funcs.setdefault(a, th)
                    self.run([(a, th)])
                    found = True

    # --- naming ----------------------------------------------------------
    names = {}   # addr -> user-assigned name (config/<ver>/names_<module>.txt)

    def fname(self, a):
        return self.names.get(a) or f"{self.m.prefix}func_{a:08x}"

    def dname(self, a):
        return self.names.get(a) or f"{self.m.prefix}data_{a:08x}"

    def lname(self, a):
        return f".L{self.m.prefix}{a:08x}"


def analyse(mod, extra_seeds=(), raw=(), names=None, data_ranges=(), late_seeds=(), not_funcs=()):
    d = Disasm(mod, raw)
    d.names = names or {}
    d.data_ranges = list(data_ranges)
    d.not_funcs = set(not_funcs)     # also keeps the pointer sweep from starting code there
    seeds = [(a, t) for a, t in list(mod.seeds) + list(extra_seeds) if d.in_mod(a)]
    for a, t in seeds:
        d.funcs.setdefault(a, t)
    d.run(seeds)
    d.sweep()
    # calls from other modules into this address range (overlays share
    # addresses, so they may belong to a different overlay): only take the
    # ones that still land on undecoded bytes after the module's own analysis
    late = [(a, t) for a, t in late_seeds
            if d.in_mod(a) and a not in d.owner and a not in d.pool and d.trial(a, t)]
    if late:
        for a, t in late:
            d.funcs.setdefault(a, t)
        d.run(late)
        d.sweep()
    # Thumb jump tables first reached from a spurious entry point in the
    # middle of their function could not see the bounds check then; retry
    # them now that everything around them is decoded.
    for _ in range(4):
        more = []
        for a, ins in list(d.code.items()):
            if ins.thumb and ((ins.mn == "add" and re.match(r"pc, r\d$", ins.ops))
                              or (ins.mn == "bx" and re.match(r"r\d$", ins.ops))) \
                    and (a + 2) not in d.thumb_tables:
                sw = d.thumb_switch(ins)
                if sw:
                    more.extend(sw)
        if not more:
            break
        d.run(more)
        d.sweep()
    d.not_funcs = set(not_funcs)
    for a in not_funcs:
        if a in d.funcs:
            d.labels[a] = d.funcs.pop(a)
    return d


# --- emission ----------------------------------------------------------------

def c_escape(bs):
    out = []
    for c in bs:
        if c == 0x22:
            out.append('\\"')
        elif c == 0x5C:
            out.append("\\\\")
        elif 0x20 <= c < 0x7F:
            out.append(chr(c))
        elif c == 0x0A:
            out.append("\\n")
        else:
            out.append(f"\\{c:03o}")
    return "".join(out)


class Emitter:
    def __init__(self, ver, mods, dis, syms):
        self.ver, self.mods, self.dis = ver, mods, dis
        self.syms = syms   # global address -> name for symbolizing (main module + own)

    def symbol_for(self, d, v, want_thumb=None):
        """Name for absolute value v as seen from module d (or None)."""
        m = d.m
        t = v & ~1
        if t in d.not_funcs:
            return None
        if d.in_mod(t):
            if v & 1:
                if t in d.code and d.code[t].thumb:
                    d.funcs.setdefault(t, True)
                    return d.fname(t)
                return None
            if t in d.code:
                if d.code[t].thumb:
                    return None
                return d.fname(t) if t in d.funcs else d.lname(t)
            if t in d.owner:
                return None
            return d.dname(t)
        return None

    def emit_module(self, d, outdir, rawset):
        m = d.m
        ver = self.ver
        # 1. collect labels
        lab = {}   # addr -> (name, kind)
        for a, th in d.funcs.items():
            if a in d.code and d.code[a].thumb == th:
                lab[a] = (d.fname(a), "thumb" if th else "arm")
        ext = {}
        for a, ins in d.code.items():
            if ins.target is not None:
                t = ins.target
                if d.in_mod(t):
                    if t in d.code and t not in lab:
                        lab[t] = (d.lname(t), "local")
                else:
                    th = (not ins.thumb) if ins.mn == "blx" else ins.thumb
                    ext[t] = th
            if ins.pool is not None and d.in_mod(ins.pool) and ins.pool not in lab:
                lab[ins.pool] = (d.dname(ins.pool), "data")
            if ins.adr is not None and d.in_mod(ins.adr) and ins.adr not in lab \
                    and d.m.seg_of(ins.adr) is d.m.seg_of(a):
                t = ins.adr
                if t in d.code:
                    lab[t] = (d.lname(t), "local")
                elif t not in d.owner:
                    lab[t] = (d.dname(t), "data")
        for tab, (n, base) in d.thumb_tables.items():
            for k in range(n):
                off = struct.unpack("<h", m.read(tab + 2 * k, 2))[0]
                t = base + off
                if t in d.code and t not in lab:
                    lab[t] = (d.lname(t), "local")
        # pointer words in data
        datawords = {}
        for s in m.segments:
            for a in range(s.vaddr, s.end - 3, 4):
                if any((a + k) in d.owner for k in range(4)):
                    continue
                v = m.u32(a)
                if not is_ptr_range(v, m.cpu) or d.noisy(a) or d.opaque(a):
                    continue
                datawords[a] = v
                t = v & ~1
                if t in d.not_funcs:
                    continue
                if d.in_mod(t):
                    if v & 1:
                        if t in d.code and d.code[t].thumb and (t not in lab or lab[t][1] != "thumb"):
                            lab[t] = (d.fname(t), "thumb")
                            d.funcs[t] = True
                    elif t in d.code:
                        if not d.code[t].thumb and t not in lab:
                            lab[t] = (d.fname(t), "arm")
                            d.funcs[t] = False
                    elif t not in d.owner and t not in lab:
                        lab[t] = (d.dname(t), "data")
        self.lab = lab

        def ref(v):
            t = v & ~1
            if t in lab:
                name, kind = lab[t]
                if v & 1:
                    return name if kind == "thumb" else None
                if kind == "thumb":
                    return None
                return name
            return None

        # 2. walk segments, produce lines grouped into chunks
        os.makedirs(outdir, exist_ok=True)
        top = []
        chunks = []
        ext_names = {}
        for s in m.segments:
            cur = None
            lines = []
            chunk_start = s.vaddr
            mode = None
            a = s.vaddr
            secname = f".{s.name}" if s.name != "text" else ".text"

            def flush(end_addr, force=False):
                nonlocal lines, chunk_start
                if lines:
                    fn = f"{m.name}/{s.name}_{chunk_start:08x}.s"
                    chunks.append((s, fn, lines))
                    lines = []
                chunk_start = end_addr

            data_run = []  # (addr, byte)

            def flush_data():
                if not data_run:
                    return
                start = data_run[0]
                n = data_run[1]
                lines.extend(self.data_lines(d, m, start, n, datawords, ref, ext_names))
                data_run.clear()

            pending_data = [None, 0]
            while a < s.end:
                if a in lab and a in d.code and lab[a][1] in ("arm", "thumb") and a - chunk_start >= 0x4000:
                    if pending_data[0] is not None:
                        data_run[:] = pending_data
                        flush_data()
                        pending_data = [None, 0]
                    flush(a)
                if a in d.code:
                    if pending_data[0] is not None:
                        data_run[:] = pending_data
                        flush_data()
                        pending_data = [None, 0]
                    ins = d.code[a]
                    if a in lab:
                        name, kind = lab[a]
                        if kind == "thumb":
                            lines.append(f"\n\tthumb_func_start {name}")
                            lines.append(f"{name}: @ 0x{a:08x}")
                            mode = "thumb"
                        elif kind == "arm":
                            lines.append(f"\n\tarm_func_start {name}")
                            lines.append(f"{name}: @ 0x{a:08x}")
                            mode = "arm"
                        else:
                            want = "thumb" if ins.thumb else "arm"
                            if mode != want:
                                lines.append(f"\t.{want}")
                                mode = want
                            lines.append(f"{name}:")
                    want = "thumb" if ins.thumb else "arm"
                    if mode != want:
                        lines.append(f"\t.{want}")
                        mode = want
                    lines.append(self.insn_line(d, ins, lab, ext_names, rawset) + f"\x00{a:08x}")
                    a += ins.size
                    continue
                if a in d.thumb_tables:
                    if pending_data[0] is not None:
                        data_run[:] = pending_data
                        flush_data()
                        pending_data = [None, 0]
                    n, base = d.thumb_tables[a]
                    if a in lab:
                        lines.append(f"{lab[a][0]}:")
                    for k in range(n):
                        off = struct.unpack("<h", m.read(a + 2 * k, 2))[0]
                        tl = lab.get(base + off, (None,))[0]
                        lines.append(f"\t.short 0x{off & 0xffff:04x} @ case {k} -> {tl or hex(base + off)}")
                    a += 2 * n
                    continue
                # data byte
                if a in lab and pending_data[0] is not None:
                    data_run[:] = pending_data
                    flush_data()
                    pending_data = [None, 0]
                if pending_data[0] is None:
                    pending_data = [a, 0]
                pending_data[1] += 1
                a += 1
            if pending_data[0] is not None:
                data_run[:] = pending_data
                flush_data()
            flush(s.end)
            top.append((s, secname))
        return chunks, top, ext_names

    def ext_name(self, d, v, th, ext_names, kind):
        """Symbol for an address outside module d (defined in <mod>_ext.inc)."""
        main = self.mods_by_name.get("arm9")
        name = None
        if d.m.cpu == 9 and d.m.name != "arm9" and main is not None:
            md = self.dis["arm9"]
            t = v & ~1
            if md.in_mod(t):
                if t in md.funcs and md.code.get(t) and md.code[t].thumb == bool(th):
                    name = md.fname(t)
                elif t in md.code:
                    name = f"loc_{t:08x}"
                else:
                    name = md.dname(t)
        if name is None:
            name = f"sym_{v & ~1:08x}"
        ext_names[name] = (v & ~1, th)
        return name

    def insn_line(self, d, ins, lab, ext_names, rawset):
        a = ins.addr
        text = f"{ins.mn} {ins.ops}".strip()
        cmt = ""
        if a in rawset or ins.forceraw:
            return self.raw_line(ins, text)
        if ins.target is not None:
            t = ins.target
            if t in lab:
                name = lab[t][0]
            elif d.in_mod(t):
                return self.raw_line(ins, text)
            else:
                th = (not ins.thumb) if ins.mn == "blx" else ins.thumb
                name = self.ext_name(d, t, th, ext_names, ins.kind)
            text = f"{ins.mn} {name}"
        elif ins.pool is not None:
            p = ins.pool
            if p in lab:
                text = PCREL.sub(lab[p][0], text)
                v = d.m.u32(p) if p % 4 == 0 else None
                if v is not None:
                    cmt = f" @ =0x{v:08x}"
            else:
                return self.raw_line(ins, text)
        elif ins.adr is not None:
            if ins.adr in lab and d.m.seg_of(ins.adr) is d.m.seg_of(a):
                text = f"adr {ins.ops.split(',')[0]}, {lab[ins.adr][0]}"
            elif not ins.thumb and re.match(r"\w+, pc, #(0x[0-9a-f]{1,2}|\d{1,3})$", ins.ops) \
                    and int(ins.ops.split("#")[1], 0) < 0x100:
                # target inside an instruction (no label possible); an unrotated
                # 8-bit immediate has a single encoding, so the text form is exact
                pass
            else:
                return self.raw_line(ins, text)
        elif ins.mn == "adr" or (re.match(r"adds?$|subs?$", ins.mn) and ", pc, #" in ins.ops):
            return self.raw_line(ins, text)
        if ins.thumb:
            fixed = thumb_fix(ins, text)
            if fixed is None:
                return self.raw_line(ins, text)
            text = fixed
        return f"\t{text}{cmt}"

    def raw_line(self, ins, text):
        if ins.thumb:
            hw = struct.unpack(f"<{ins.size // 2}H", ins.raw)
            return "\t.short " + ", ".join(f"0x{h:04x}" for h in hw) + f" @ {text}"
        return f"\t.inst 0x{struct.unpack('<I', ins.raw)[0]:08x} @ {text}"

    def data_lines(self, d, m, start, n, datawords, ref, ext_names):
        out = []
        a = start
        end = start + n
        lab = self.lab
        big = []

        def label_at(x):
            if x in lab and x != start or (x == start and x in lab):
                nm = lab[x][0]
                out.append(f"{nm}: @ 0x{x:08x}")

        # incbin very large opaque regions
        while a < end:
            label_at(a)
            nxt = min([x for x in lab if a < x < end] + [end])
            seg_bytes = m.read(a, nxt - a)
            big = nxt - a >= 0x2000 or (nxt - a >= 0x200 and d.noisy(a) and d.noisy(nxt - 1)) \
                or (nxt - a >= 0x40 and d.forced(a))
            if big and not any(a <= x < nxt for x in datawords):
                s = m.seg_of(a)
                off = s.file_off + (a - s.vaddr)
                out.append(f'\t.incbin "build/{self.ver}/extract/{m.file}", 0x{off:x}, 0x{nxt - a:x}')
                a = nxt
                continue
            out.extend(self.blob_lines(m, a, seg_bytes, datawords, ref, ext_names, d))
            a = nxt
        return out

    def blob_lines(self, m, a, bs, datawords, ref, ext_names, d):
        out = []
        i = 0
        n = len(bs)
        words = []

        def flush_words():
            if words:
                for k in range(0, len(words), 4):
                    out.append("\t.word " + ", ".join(words[k:k + 4]))
                words.clear()

        while i < n:
            x = a + i
            # string?
            if x % 4 == 0:
                j = i
                while j < n and (0x20 <= bs[j] < 0x7F or bs[j] in (0x0A, 0x09)):
                    j += 1
                if j - i >= 4 and j < n and bs[j] == 0:
                    flush_words()
                    k = j
                    while k < n and bs[k] == 0 and (k - j) < 4 and (a + k) % 4 != 0 or (k == j):
                        k += 1
                    s = bs[i:j]
                    out.append(f'\t.asciz "{c_escape(s)}"')
                    pad = k - j - 1
                    if pad > 0:
                        out.append("\t.byte " + ", ".join(["0"] * pad))
                    i = k
                    continue
            if x % 4 == 0 and i + 4 <= n:
                v = struct.unpack_from("<I", bs, i)[0]
                r = None
                if x in datawords:
                    r = ref(v)
                    if r is None and d.m.cpu == 9 and d.m.name != "arm9":
                        md = self.dis["arm9"]
                        t = v & ~1
                        if md.in_mod(t) and t in md.funcs and md.code.get(t) is not None and md.code[t].thumb == bool(v & 1):
                            r = self.ext_name(d, v, bool(v & 1), ext_names, "ptr")
                words.append(r if r else f"0x{v:08x}")
                i += 4
                continue
            flush_words()
            if x % 2 == 0 and i + 2 <= n and (x + 2) % 4 != 0 or (i + 1 >= n):
                pass
            out.append(f"\t.byte 0x{bs[i]:02x}")
            i += 1
        flush_words()
        # compact consecutive .byte lines
        res = []
        for ln in out:
            if ln.startswith("\t.byte ") and res and res[-1].startswith("\t.byte ") and res[-1].count(",") < 15:
                res[-1] += ", " + ln[7:]
            else:
                res.append(ln)
        return res


LOWREG = {f"r{i}" for i in range(8)}


def thumb_fix(ins, text):
    """Adjust capstone's UAL Thumb text so GNU as picks the same encoding.
    Returns None when the encoding cannot be expressed (emit raw)."""
    if ins.size != 2:
        return text
    hw = struct.unpack("<H", ins.raw)[0]
    mn = ins.mn
    ops = [o.strip() for o in ins.ops.split(",")]
    if "pc" in ops and ins.pool is None:
        ok = (mn == "add" and len(ops) == 2) or (mn == "mov" and ops[0] == "pc") \
            or mn in ("pop", "bx", "blx")
        if not ok:
            return None
    if (hw & 0xFC00) == 0x1C00 and len(ops) == 3 and ops[0] == ops[1]:
        # T1 'adds/subs rd, rn, #imm3' with rd == rn: gas would pick the imm8 form
        return f"{'adds3' if mn == 'adds' else 'subs3'} {ops[0]}, {ops[1]}, {ops[2].lstrip('#')}"
    if (hw & 0xFF00) in (0x4400, 0x4500, 0x4600):
        # hi-register add/cmp/mov with two low registers is not valid before ARMv6
        rd = (hw & 7) | ((hw >> 4) & 8)
        rm = (hw >> 3) & 0xF
        if rd < 8 and rm < 8:
            return None
        if mn == "add" and len(ops) == 3 and ops[1] == "sp" and ops[0] == ops[2]:
            return f"add {ops[0]}, sp"
    if (hw & 0xFF00) == 0x4700 and (hw & 7):
        return None   # bx/blx with SBZ bits set
    return text


MACROS = '\t.include "include/macros.inc"\n'


def write_module(ver, em, d, rawset):
    m = d.m
    root = f"asm/{ver}"
    chunks, top, ext_names = em.emit_module(d, f"{root}/{m.name}", rawset)
    os.makedirs(f"{root}/{m.name}", exist_ok=True)
    # remove stale chunk files
    for f in os.listdir(f"{root}/{m.name}"):
        os.remove(f"{root}/{m.name}/{f}")
    by_seg = {}
    os.makedirs(f"build/{ver}/maps/{m.name}", exist_ok=True)
    for s, fn, lines in chunks:
        amap = []
        text = []
        lno = 3  # header line + blank line
        for ln in lines:
            if "\x00" in ln:
                ln, ad = ln.split("\x00")
                amap.append(f"{lno} {ad}\n")
            text.append(ln)
            lno += ln.count("\n") + 1
        with open(f"{root}/{fn}", "w") as f:
            f.write(f"@ {ver} {m.name}:{s.name} -- generated by tools/disasm.py\n\n")
            f.write("\n".join(text) + "\n")
        with open(f"build/{ver}/maps/{fn}.map", "w") as f:
            f.writelines(amap)
        by_seg.setdefault(s.name, []).append(fn)
    with open(f"{root}/{m.name}_ext.inc", "w") as f:
        f.write("@ addresses outside this module\n")
        for name, (v, th) in sorted(ext_names.items(), key=lambda x: x[1]):
            if th:
                f.write(f"\t.thumb_set {name}, 0x{v | 1:08x}\n")
            else:
                f.write(f"\t.set {name}, 0x{v:08x}\n")
                f.write(f"\t.type {name}, %function\n" if not name.startswith(("data", "sym")) and "data_" not in name else "")
    with open(f"{root}/{m.name}.s", "w") as f:
        f.write(f"@ Diddy Kong Racing DS ({ver}) -- {m.name}\n")
        f.write("\t.syntax unified\n\t.cpu arm946e-s\n" if m.cpu == 9 else "\t.syntax unified\n\t.cpu arm7tdmi\n")
        f.write(MACROS)
        f.write(f'\t.include "asm/{ver}/{m.name}_ext.inc"\n\n')
        for s, secname in top:
            f.write(f'\t.section {secname}, "ax"\n')
            for fn in by_seg.get(s.name, []):
                f.write(f'\t.include "asm/{ver}/{fn}"\n')
            f.write("\n")
    with open(f"{root}/{m.name}.ld", "w") as f:
        f.write(f"/* {ver} {m.name} */\nSECTIONS {{\n")
        base = m.segments[0].vaddr
        for s, secname in top:
            f.write(f"  {secname} 0x{s.vaddr:08x} : AT(0x{base + s.file_off:08x}) {{ *({secname}) }}\n")
        f.write("  /DISCARD/ : { *(.ARM.attributes) *(.comment) }\n}\n")
    # symbol list
    os.makedirs(f"config/{ver}", exist_ok=True)
    with open(f"config/{ver}/symbols_{m.name}.txt", "w") as f:
        for a in sorted(d.funcs):
            if a in d.code:
                f.write(f"{d.fname(a)} 0x{a:08x} {'thumb' if d.funcs[a] else 'arm'}\n")


def load_names(ver, name):
    """config/<ver>/names_<module>.txt: '<hex address> <name>' per line, # comments."""
    p = f"config/{ver}/names_{name}.txt"
    out = {}
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.split("#", 1)[0].split()
            if len(ln) >= 2:
                out[int(ln[0], 16)] = ln[1]
    return out


def load_data_ranges(ver, name):
    """config/<ver>/data_<module>.txt: '<start> <end> [ptr] [# comment]' hex address ranges.

    A range is never decoded as code. Its words are not treated as pointers either,
    unless the line carries the `ptr` flag (vtables and other pointer tables)."""
    p = f"config/{ver}/data_{name}.txt"
    out = []
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.split("#", 1)[0].split()
            if len(ln) >= 2:
                out.append((int(ln[0], 16), int(ln[1], 16), "ptr" in ln[2:]))
    return out


def module_data_ranges(ver, m):
    """Data ranges of a module: the configured ones, plus everything from an overlay's
    static-initializer table to its end (.ctor, .sdata, .data: vtables and state tables)."""
    out = load_data_ranges(ver, m.name)
    o = getattr(m, "overlay", None)
    if o and o["sinit_start"] > o["ram"]:
        out.append((o["sinit_start"], o["ram"] + o["size"], True))
    return out


def load_seeds(ver, name):
    """config/<ver>/code_<module>.txt: '<hex address> arm|thumb' extra entry points."""
    p = f"config/{ver}/code_{name}.txt"
    out = []
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.split("#", 1)[0].split()
            if len(ln) >= 2 and ln[1] in ("arm", "thumb"):
                out.append((int(ln[0], 16), ln[1] == "thumb"))
    return out


def load_not_funcs(ver, name):
    """config/<ver>/code_<module>.txt: '<hex address> label' marks a `bl`
    target that is a branch inside a function (Thumb long branch), not a
    function start."""
    p = f"config/{ver}/code_{name}.txt"
    out = set()
    if os.path.exists(p):
        for ln in open(p):
            ln = ln.split("#", 1)[0].split()
            if len(ln) >= 2 and ln[1] == "label":
                out.add(int(ln[0], 16))
    return out


def load_raw(ver, name):
    p = f"config/{ver}/raw_{name}.txt"
    if not os.path.exists(p):
        return set()
    return {int(x.split()[0], 16) for x in open(p) if x.strip()}


def main():
    ver = sys.argv[1]
    only = sys.argv[2:] or None
    mods, info = M.load(ver)
    dis = {}
    # main ARM9 first, so overlays can be seeded from its calls/pointers
    ext_seeds = {}
    for m in mods:
        if m.name in ("arm9", "arm7"):
            d = analyse(m, load_seeds(ver, m.name), raw=load_raw(ver, m.name), names=load_names(ver, m.name),
                        data_ranges=load_data_ranges(ver, m.name),
                        not_funcs=load_not_funcs(ver, m.name))
            dis[m.name] = d
            for t, th, kind, src in d.ext_refs:
                ext_seeds.setdefault(t, th)
    for m in mods:
        if m.name in dis:
            continue
        # seeds from main's calls into this overlay's region (validated in sweep via trial)
        extra = []
        d0 = Disasm(m)
        for t, th in ext_seeds.items():
            if d0.in_mod(t) and d0.trial(t, th):
                extra.append((t, th))
        dis[m.name] = analyse(m, load_seeds(ver, m.name), raw=load_raw(ver, m.name),
                              names=load_names(ver, m.name), data_ranges=module_data_ranges(ver, m),
                              late_seeds=extra, not_funcs=load_not_funcs(ver, m.name))
    # second pass: functions in the ARM9 static module that only overlays call
    if "arm9" in dis:
        md = dis["arm9"]
        back = []
        for name, d in dis.items():
            if name in ("arm9", "arm7"):
                continue
            for t, th, kind, src in d.ext_refs:
                if md.in_mod(t) and t not in md.code and not md.forced(t) and md.trial(t, th):
                    back.append((t, th))
        for t, th in back:
            md.funcs.setdefault(t, th)
        md.run(back)
    em = Emitter(ver, mods, dis, {})
    em.mods_by_name = {m.name: m for m in mods}
    stats = {}
    sp = f"config/{ver}/stats.json"
    if os.path.exists(sp):
        stats = json.load(open(sp))
    for m in mods:
        if only and m.name not in only:
            continue
        d = dis[m.name]
        write_module(ver, em, d, load_raw(ver, m.name))
        stats[m.name] = {
            "bytes": sum(s.size for s in m.segments),
            "code_bytes": sum(i.size for i in d.code.values()),
            "functions": sum(1 for a in d.funcs if a in d.code),
            "raw_insns": len(load_raw(ver, m.name)),
            "named": sum(1 for a in d.funcs if a in d.code and a in d.names),
        }
    with open(sp, "w") as f:
        json.dump(stats, f, indent=1, sort_keys=True)
    for m in mods:
        if only and m.name not in only:
            continue
        d = dis[m.name]
        ncode = sum(i.size for i in d.code.values())
        total = sum(s.size for s in m.segments)
        print(f"{ver} {m.name}: {len(d.funcs)} functions, {ncode:#x}/{total:#x} bytes code")


if __name__ == "__main__":
    main()
