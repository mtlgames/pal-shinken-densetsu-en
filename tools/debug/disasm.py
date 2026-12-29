"""Inspect ranges of SLPS code, e.g. python tools/debug/disasm.py 805f0-80650."""
import sys
from pathlib import Path
import capstone


def listing(start, end, path="work/disc/tree/SLPS_003.46"):
    data = Path(path).read_bytes()
    cs = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32)
    cs.skipdata = True
    for pc, _, op, args in cs.disasm_lite(data[start-0xf800:end-0xf800], start):
        yield f"{pc:05x} {op} {args.replace('$', '')}"


if __name__ == "__main__":
    for region in sys.argv[1:]:
        print(*listing(*(int(x, 16) for x in region.split("-"))), sep="\n")
