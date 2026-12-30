"""Scenario bytecode, for tracing: python -X utf8 tools/debug/scenario_ops.py KMS01_01 0 60   prints operand index, opcode, operand.

`load(tree)` returns {scene: (opcodes, operands, symbols)}; symbols are (name, value, type).
"""
import struct
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from pal_text import ROOT, SECTOR, SN_COUNT, SN_TABLE

TREE = ROOT / "work/disc/tree"


def load(tree=TREE):
    exe = (Path(tree) / "SLPS_003.46").read_bytes()
    archive = (Path(tree) / "A/SN.A").read_bytes()
    out = {}
    for i in range(SN_COUNT):
        at = SN_TABLE + 24*i
        name = exe[at:at+16].split(b"\0")[0].decode()[:-4]
        sector, size = struct.unpack_from("<II", exe, at+16)
        raw = archive[sector*SECTOR:sector*SECTOR+size]
        count, symbols = struct.unpack_from(">II", raw, 1)
        ops, args = raw[9:9+count], struct.unpack_from(f"<{count}I", raw, 9+count)
        pos, names = 9+5*count, []
        for _ in range(symbols):
            end = raw.index(0, pos)
            names.append((raw[pos:end].decode("cp932", "replace"), struct.unpack_from(">I", raw, end+1)[0], raw[end+5]))
            pos = end+6
        out[name] = ops, args, names
    return out


if __name__ == "__main__":
    scene, start, end = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    ops, args, names = load()[scene]
    print(len(ops), "ops;", " ".join(f"{n}={v}/{t}" for n, v, t in names))
    for i in range(start, min(end, len(ops))):
        print(i, f"{ops[i]:02x}", args[i])
