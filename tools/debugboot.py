#!/usr/bin/env python3
"""Make a debug copy of a ROM that boots straight into a chosen scene.

usage: tools/debugboot.py <ver> <scene id> [out.nds]

Game_Init stores the first scene from `bl Game_GetBootScene`; this
replaces that call with `movs r0, #<scene>; nop` in a copy of
baserom/baserom_<ver>.nds (the ARM9 binary is stored uncompressed). The
original ROM and the matching build are untouched. Scene IDs are listed
in docs/scenes.md; the scene's overlay is loaded by the game as usual.
"""
import os
import struct
import sys

import capstone


def names(ver):
    out = {}
    for ln in open(f"config/{ver}/names_arm9.txt"):
        ln = ln.split("#", 1)[0].split()
        if len(ln) >= 2:
            out[ln[1]] = int(ln[0], 16)
    return out


def main():
    ver, scene = sys.argv[1], int(sys.argv[2], 0)
    out = sys.argv[3] if len(sys.argv) > 3 else f"build/{ver}/debug_scene_{scene:02x}.nds"
    if not 0 <= scene <= 0xFF:
        sys.exit("scene id must fit in one byte")
    rom = bytearray(open(f"baserom/baserom_{ver}.nds", "rb").read())
    off, _entry, load, size = struct.unpack_from("<4I", rom, 0x20)
    n = names(ver)
    init, boot = n["Game_Init"], n["Game_GetBootScene"]
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_THUMB)
    base = off + init - load
    site = None
    for ins in md.disasm(bytes(rom[base:base + 0x400]), init):
        if ins.mnemonic == "bl" and int(ins.op_str.lstrip("#"), 0) == boot:
            site = ins.address
            break
    if site is None:
        sys.exit("call to Game_GetBootScene not found")
    p = off + site - load
    rom[p:p + 4] = struct.pack("<HH", 0x2000 | scene, 0x46C0)  # movs r0, #scene ; nop
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "wb").write(rom)
    print(f"{out}: boots into scene 0x{scene:02X} (patched 0x{site:08X})")


if __name__ == "__main__":
    main()
