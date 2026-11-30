#!/usr/bin/env python3
"""Print --override arguments mapping each extracted code module to its
freshly assembled binary in build/<ver>/bin/ (used by the Makefile)."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import modules as M  # noqa: E402

ver = sys.argv[1]
mods, _ = M.load(ver)
print(" ".join(f"--override {m.file}=build/{ver}/bin/{m.name}.bin" for m in mods))
