#!/usr/bin/env python3
"""Report the first labels whose linked address differs from the address in their name."""
import re, subprocess, sys
elf = sys.argv[1]
out = subprocess.run(["arm-none-eabi-nm", "-n", elf], capture_output=True, text=True).stdout
bad = 0
for ln in out.splitlines():
    p = ln.split()
    if len(p) != 3:
        continue
    m = re.search(r"_([0-9a-f]{8})$", p[2])
    if m and p[1] in "tTdDbB":
        want = int(m.group(1), 16)
        got = int(p[0], 16) & ~1
        if got != want:
            print(f"{p[2]}: at {got:08x} (+{got - want:#x})")
            bad += 1
            if bad > 5:
                break
