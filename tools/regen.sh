#!/bin/sh
# Regenerate the disassembly for one version and iterate until it matches.
# usage: tools/regen.sh <ver>
set -e
ver=$1
for pass in 1 2 3 4; do
    python3 tools/disasm.py "$ver"
    if python3 tools/verify.py "$ver" --fix 2>&1 | grep -v "Warning\|deprecated\|Assembler messages" ; then :; fi
    if python3 tools/verify.py "$ver" >/dev/null 2>&1; then
        echo "$ver: all modules match"
        exit 0
    fi
done
echo "$ver: still mismatching after 4 passes" >&2
exit 1
