"""Render arbitrary string IDs in Pal: Shinken Densetsu's real dialogue box via string_viewer.lua.

Supports string IDs from all three game text sources (original or rebuilt disc tree):
  - SLPS:0x80010E20        C string or fixed-width field at RAM address in SLPS_003.46
  - BATTLE:<part>:<idx>    part 0 (60), 1 (120), 2 (446) messages or 3 (189) enemy names in BATTLE.B
  - SN:<file>:<idx>        0-based string index inside A/SN.A entry (e.g. SN:KMS01_01.BIN:2)
  - --tsv FILE             TSV with columns: id<TAB>hex_bytes (for Phase 5/8 built strings)

Example:
  python -X utf8 tools/debug/view_strings.py --out work/qa/sv_test \\
      --id SLPS:0x80010E20 --id BATTLE:0:0 --id SN:KMS01_01.BIN:2 --sheet
"""
import argparse
import glob
import os
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS
from pal_text import BASE as EXE_BASE, FIXED, SN_COUNT, SN_TABLE


def load_slps_string(exe: bytes, ram_addr: int) -> bytes:
    off = ram_addr - EXE_BASE
    if not (0 <= off < len(exe)):
        raise ValueError(f"SLPS address out of range: 0x{ram_addr:08X}")
    for start, count, stride, _, sep in FIXED:
        delta = ram_addr - 0x80000000 - start
        if 0 <= delta < count*stride and delta % stride == 0:
            return exe[off:off+stride-len(sep)].partition(b"\0")[0]
    end = exe.index(0, off)
    return exe[off:end]


def load_battle_parts(battle: bytes) -> list[list[bytes]]:
    # [u32_le payload_len] followed by 6 sections separated by 0xFFFFFFFF
    body = battle[4:]
    parts_raw = body.split(b"\xff\xff\xff\xff")
    parts = []
    for p_idx in range(3):
        raw = parts_raw[p_idx]
        msgs = [m for m in raw.split(b"\x00") if m]
        parts.append(msgs)
    # Part 3 begins with LF, then 189 records of 16 bytes and another LF.
    p3 = parts_raw[3]
    names = [p3[i:i + 16] for i in range(1, len(p3) - 16, 17)]
    parts.append(names)
    return parts


def load_sn_strings(exe: bytes, sn_archive: bytes, filename: str) -> list[bytes]:
    want = filename.upper()
    if not want.endswith(".BIN"):
        want += ".BIN"
    for i in range(SN_COUNT):
        off = SN_TABLE + i * 24
        name = exe[off:off + 16].split(b"\x00", 1)[0].decode("ascii", "replace").upper()
        if name == want:
            sec, sz = struct.unpack_from("<II", exe, off + 16)
            raw = sn_archive[sec * 2048:sec * 2048 + sz]
            code_cnt, sym_cnt = struct.unpack_from(">II", raw, 1)
            p = 9 + code_cnt + code_cnt * 4
            for _ in range(sym_cnt):
                p = raw.index(0, p) + 6
            strs = []
            while p < len(raw):
                end = raw.index(0, p)
                strs.append(raw[p:end])
                p = end + 1
                while p + 4 <= len(raw):
                    r = struct.unpack_from(">I", raw, p)[0]
                    p += 4
                    if r == 0xFFFFFFFF or (r & 0x8000):
                        break
            return strs
    raise KeyError(f"Scenario {want} not found in A/SN.A")


def resolve_id(sid: str, tree: Path, cache: dict) -> bytes:
    kind, rest = sid.split(":", 1)
    kind = kind.upper()
    if "exe" not in cache:
        cache["exe"] = (tree / "SLPS_003.46").read_bytes()
    if kind == "SLPS":
        return load_slps_string(cache["exe"], int(rest, 0))
    if kind == "BATTLE":
        if "battle" not in cache:
            cache["battle"] = load_battle_parts((tree / "BATTLE.B").read_bytes())
        p_s, i_s = rest.split(":", 1)
        return cache["battle"][int(p_s)][int(i_s)]
    if kind == "SN":
        if "sn" not in cache:
            cache["sn"] = (tree / "A/SN.A").read_bytes()
        fname, i_s = rest.split(":", 1)
        key = ("sn_file", fname.upper())
        if key not in cache:
            cache[key] = load_sn_strings(cache["exe"], cache["sn"], fname)
        return cache[key][int(i_s)]
    raise ValueError(f"Unknown string ID prefix {kind!r} in {sid!r} (expected SLPS:, BATTLE:, SN:)")


def pack_strings(items: list[tuple[str, bytes]]) -> bytes:
    out = bytearray()
    for sid, raw in items:
        id_b = sid.encode("utf-8")
        out += struct.pack("<I", len(id_b)) + id_b
        out += struct.pack("<I", len(raw)) + raw
    return bytes(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default="rom/Pal - Shinken Densetsu (Japan).cue")
    ap.add_argument("--tree", default="work/disc/tree", help="unpacked disc directory for resolving IDs")
    ap.add_argument("--out", required=True)
    ap.add_argument("--id", action="append", default=[], help="string ID (SLPS:0x..., BATTLE:p:i, SN:file:i)")
    ap.add_argument("--tsv", help="TSV file of id<TAB>hex_bytes")
    ap.add_argument("--frames", type=int, default=6000)
    ap.add_argument("--sheet", action="store_true", help="build a zoomed text-box contact sheet")
    ap.add_argument("--whole", action="store_true",
                    help="load each string once, unsplit, and shoot every stop at its waits")
    a = ap.parse_args(argv)

    tree = Path(a.tree)
    cache = {}
    items = []
    for sid in a.id:
        items.append((sid, resolve_id(sid, tree, cache)))
    if a.tsv:
        for line in Path(a.tsv).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            sid, hex_b = line.split("\t", 1)
            items.append((sid, bytes.fromhex(hex_b.strip())))
    if not items:
        sys.exit("view_strings.py: pass at least one --id or --tsv")

    out_dir = Path(a.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    in_bin = out_dir / "strings.bin"
    in_bin.write_bytes(pack_strings(items))

    emu_py = Path(SCRIPTS) / "emu.py"
    viewer_lua = ROOT / "tools/debug/string_viewer.lua"
    cmd = [
        sys.executable, "-X", "utf8", str(emu_py), a.rom,
        "--out", str(out_dir), "--debugger",
        "--script", str(viewer_lua),
        "--var", f"STRINGS_FILE={in_bin.as_posix()!r}",
        "--frames", str(a.frames),
    ]
    if a.whole:
        cmd += ["--var", "WHOLE=true"]
    r = subprocess.run(cmd, cwd=ROOT, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        return r.returncode

    log_txt = (out_dir / "log.txt").read_text(encoding="utf-8", errors="replace")
    shown = [ln.split(" ", 1)[1].strip() for ln in log_txt.splitlines() if ln.startswith("TEXT ")]
    shots = sorted(glob.glob(str(out_dir / "sv_*.png")))
    print(f"string_viewer: requested={len(items)} logged={len(shown)} shots={len(shots)} dir={out_dir}")
    if len(shown) != len(items) or len(shots) < len(items):
        print("ERROR: not all requested strings were shown and captured", file=sys.stderr)
        return 1

    if a.sheet and shots:
        sheet_py = Path(SCRIPTS) / "sheet.py"
        # Dialogue box sits at bottom of 320x240 frame: x=0, y=148, w=320, h=84
        subprocess.run(
            [sys.executable, "-X", "utf8", str(sheet_py), *shots,
             "--crop", "0,148,320,84", "--zoom", "2", "--cols", "2",
             "--out", str(out_dir / "sheet.png")],
            cwd=ROOT, stdin=subprocess.DEVNULL, check=True,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
