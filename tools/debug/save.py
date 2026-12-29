"""PS1 memory card save editor for Pal: Shinken Densetsu (SLPS-00346).

Always starts from a real game-written base card (default: work/saves/base.mcd, generated in-game
from a cold boot via `make-base`). Layout documented in tools/debug/save_layout.md (verified from
0x800246E8 / 0x80025264).

Examples:
    python -X utf8 tools/debug/save.py make-base
    python -X utf8 tools/debug/save.py info work/saves/base.mcd
    python -X utf8 tools/debug/save.py edit work/saves/base.mcd work/saves/fuj_max.mcd \\
        --money 999999 --level 99 --hp 999 --mp 999 --all-items 9 --scrolls 9 --gods 5
    python -X utf8 tools/debug/save.py make-fixtures
"""
import argparse
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_ROM = "rom/Pal - Shinken Densetsu (Japan).cue"

MCD_SIZE = 131072
BLOCK_SIZE = 0x2000
FRAME_SIZE = 0x80

# Offsets inside a 0x2000-byte save block (verified against SLPS_003.46 0x800246E8)
OFF_TITLE = 0x0004
OFF_MAP_ID = 0x0202
OFF_SCENARIO = 0x0204
OFF_LOC_IDX = 0x020E
OFF_PARTY = 0x020F
OFF_STATS = 0x0214       # 4 chars * 0x48 bytes
CHAR_STRIDE = 0x48
OFF_MONEY = 0x0458
OFF_GLOBAL_PRES = 0x04A0  # u8[100]
OFF_GLOBAL_VAL = 0x0504   # u32[100]
OFF_GLOBAL_TYP = 0x0694   # u16[100]
OFF_SCROLL_UNLOCK = 0x0DA2  # u8[24]
OFF_SCROLL_LV = 0x0DBA      # u8[24]
OFF_GOD_LV = 0x0DD2         # u8[6]
OFF_INV = 0x0DE4            # u8[284]
INV_COUNT = 284
INV_SENTINELS = {0, 201, 283}
OFF_MONS_ON = 0x1218


def fix_mcd_xor(buf: bytearray) -> None:
    """Recompute PS1 memory card Block 0 directory-frame XOR checksums."""
    # Frame 0 (header): bytes 0..126 -> byte 127
    x = 0
    for b in buf[0:FRAME_SIZE - 1]:
        x ^= b
    buf[FRAME_SIZE - 1] = x
    # Frames 1..15 (directory entries)
    for slot in range(1, 16):
        base = slot * FRAME_SIZE
        x = 0
        for b in buf[base:base + FRAME_SIZE - 1]:
            x ^= b
        buf[base + FRAME_SIZE - 1] = x


def find_slot_block(buf: bytes | bytearray, slot: int) -> int:
    """Find the 1-based block index (1..15) holding BISLPS-00346PAL<slot>."""
    want = f"BISLPS-00346PAL{slot}".encode("ascii")
    for blk in range(1, 16):
        dir_off = blk * FRAME_SIZE
        state = buf[dir_off]
        if state == 0x51:
            name = bytes(buf[dir_off + 10:dir_off + 30]).split(b"\x00", 1)[0]
            if name == want:
                return blk
    raise KeyError(f"Save slot {slot} ({want.decode()}) not found in memory card")


def read_slot(buf: bytes | bytearray, slot: int = 1) -> dict:
    blk = find_slot_block(buf, slot)
    b = blk * BLOCK_SIZE
    title = bytes(buf[b + OFF_TITLE:b + OFF_TITLE + 64]).split(b"\x00", 1)[0].decode("cp932", "replace")
    scenario = bytes(buf[b + OFF_SCENARIO:b + OFF_SCENARIO + 10]).split(b"\x00", 1)[0].decode("ascii", "replace")
    map_id = struct.unpack_from("<H", buf, b + OFF_MAP_ID)[0]
    money = struct.unpack_from("<I", buf, b + OFF_MONEY)[0]
    party = list(buf[b + OFF_PARTY:b + OFF_PARTY + 4])
    chars = []
    for i in range(4):
        c = b + OFF_STATS + i * CHAR_STRIDE
        mhp, mmp, atk, df, spd, dex, chp, cmp_ = struct.unpack_from("<8H", buf, c)
        lv = buf[c + 0x29]
        exp = struct.unpack_from("<I", buf, c + 0x2C)[0]
        chars.append({"hp": chp, "max_hp": mhp, "mp": cmp_, "max_mp": mmp,
                      "atk": atk, "def": df, "spd": spd, "dex": dex, "lv": lv, "exp": exp})
    inv = [(i, buf[b + OFF_INV + i]) for i in range(INV_COUNT)
           if i not in INV_SENTINELS and buf[b + OFF_INV + i] not in (0, 0xFF)]
    return {
        "slot": slot, "block": blk, "title": title, "scenario": scenario,
        "map_id": map_id, "money": money, "party": party, "chars": chars,
        "scroll_unlock": list(buf[b + OFF_SCROLL_UNLOCK:b + OFF_SCROLL_UNLOCK + 6]),
        "scroll_lv": list(buf[b + OFF_SCROLL_LV:b + OFF_SCROLL_LV + 6]),
        "god_lv": list(buf[b + OFF_GOD_LV:b + OFF_GOD_LV + 6]),
        "items_count": len(inv),
    }


def edit_slot(
    buf: bytearray,
    *,
    slot: int = 1,
    money: int | None = None,
    level: int | None = None,
    hp: int | None = None,
    mp: int | None = None,
    stats: int | None = None,
    exp: int | None = None,
    all_items: int | None = None,
    items: list[tuple[int, int]] | None = None,
    scrolls: int | None = None,
    gods: int | None = None,
    scenario: str | None = None,
    map_id: int | None = None,
    flags: list[tuple[int, int]] | None = None,
    mons_on: int | None = None,
) -> None:
    if len(buf) != MCD_SIZE:
        raise ValueError(f"Expected {MCD_SIZE}-byte .mcd file, got {len(buf)}")
    blk = find_slot_block(buf, slot)
    b = blk * BLOCK_SIZE

    if money is not None:
        struct.pack_into("<I", buf, b + OFF_MONEY, max(0, min(9999999, money)))

    for i in range(4):
        c = b + OFF_STATS + i * CHAR_STRIDE
        if level is not None:
            buf[c + 0x29] = max(1, min(99, level))
        if hp is not None:
            v = max(1, min(9999, hp))
            struct.pack_into("<H", buf, c + 0x00, v)  # MaxHP
            struct.pack_into("<H", buf, c + 0x0C, v)  # CurHP
        if mp is not None:
            v = max(0, min(9999, mp))
            struct.pack_into("<H", buf, c + 0x02, v)  # MaxMP
            struct.pack_into("<H", buf, c + 0x0E, v)  # CurMP
        if stats is not None:
            v = max(1, min(999, stats))
            for off in (0x04, 0x06, 0x08, 0x0A, 0x10, 0x12, 0x14, 0x16):
                struct.pack_into("<H", buf, c + off, v)
        if exp is not None:
            struct.pack_into("<I", buf, c + 0x2C, max(0, exp))

    if all_items is not None:
        qty = max(0, min(99, all_items))
        for idx in range(INV_COUNT):
            if idx in INV_SENTINELS or buf[b + OFF_INV + idx] == 0xFF:
                continue
            buf[b + OFF_INV + idx] = qty

    for idx, qty in (items or []):
        if idx in INV_SENTINELS or not (0 <= idx < INV_COUNT):
            raise ValueError(f"Invalid item index {idx}")
        buf[b + OFF_INV + idx] = max(0, min(99, qty))

    if scrolls is not None:
        lv = max(0, min(9, scrolls))
        for i in range(6):
            buf[b + OFF_SCROLL_UNLOCK + i] = 1 if lv > 0 else 0
            buf[b + OFF_SCROLL_LV + i] = lv

    if gods is not None:
        lv = max(0, min(9, gods))
        for i in range(6):
            buf[b + OFF_GOD_LV + i] = lv

    if scenario is not None:
        raw = scenario.encode("ascii")
        if len(raw) > 9:
            raise ValueError(f"Scenario name too long (max 9 chars): {scenario!r}")
        buf[b + OFF_SCENARIO:b + OFF_SCENARIO + 10] = raw + b"\x00" * (10 - len(raw))

    if map_id is not None:
        struct.pack_into("<H", buf, b + OFF_MAP_ID, map_id)

    for idx, val in (flags or []):
        if not (0 <= idx < 100):
            raise ValueError(f"Global flag @index out of range 0..99: {idx}")
        buf[b + OFF_GLOBAL_PRES + idx] = 1
        struct.pack_into("<I", buf, b + OFF_GLOBAL_VAL + idx * 4, val)

    if mons_on is not None:
        struct.pack_into("<I", buf, b + OFF_MONS_ON, mons_on)

    fix_mcd_xor(buf)


def parse_pair(s: str) -> tuple[int, int]:
    k, v = s.split("=", 1)
    return int(k, 0), int(v, 0)


def make_base_save(out_path: Path, rom: str = DEFAULT_ROM) -> Path:
    """Boot the game cold, warp to FUJ01_01, and save Slot 1 via the real in-game Save screen."""
    sys.path.append(str(ROOT / "tools"))
    from skill import SCRIPTS
    tmp_out = ROOT / "work" / "qa" / "_make_base_save"
    cmd = [
        sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), rom,
        "--out", str(tmp_out),
        "--script", str(ROOT / "tools/debug/make_base_save.lua"),
        "--frames", "3500", "--smoke",
    ]
    r = subprocess.run(cmd, cwd=ROOT, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        raise RuntimeError(f"make_base_save failed (emu.py exit {r.returncode})")
    src_mcd = tmp_out / "memcard1.mcd"
    if not src_mcd.exists():
        raise RuntimeError(f"make_base_save produced no {src_mcd}")
    # Verify Slot 1 was genuinely written
    read_slot(src_mcd.read_bytes(), 1)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src_mcd, out_path)
    return out_path


def make_fixtures(base_path: Path, out_dir: Path, rom: str = DEFAULT_ROM) -> list[Path]:
    """Generate the standard Phase 2 / Phase 8 test save fixtures from a game-written base save."""
    if not base_path.exists():
        make_base_save(base_path, rom=rom)
    out_dir.mkdir(parents=True, exist_ok=True)
    base_bytes = base_path.read_bytes()
    created = []

    # 1. Clean game-written base save (FUJ01_01, Lv 1, 10,000 yen)
    p_base = out_dir / "fuj_base.mcd"
    p_base.write_bytes(base_bytes)
    created.append(p_base)

    # 2. Maxed / full-inventory save (Lv 99, 999,999 yen, 999 HP/MP/stats, all items x9, scrolls Lv 9, gods Lv 5)
    b_max = bytearray(base_bytes)
    edit_slot(b_max, money=999999, level=99, hp=999, mp=999, stats=500, all_items=9, scrolls=9, gods=5, mons_on=0)
    p_max = out_dir / "fuj_max.mcd"
    p_max.write_bytes(b_max)
    created.append(p_max)

    # 3. Low / boundary save (0 yen, Lv 1, 1 HP, 1 MP, 1-count item)
    b_low = bytearray(base_bytes)
    edit_slot(b_low, money=0, level=1, hp=1, mp=1, items=[(2, 1), (3, 1)], scrolls=1, gods=0, mons_on=0)
    p_low = out_dir / "fuj_low.mcd"
    p_low.write_bytes(b_low)
    created.append(p_low)

    return created


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_base = sub.add_parser("make-base", help="create a clean game-written base card via PCSX-Redux")
    p_base.add_argument("--rom", default=DEFAULT_ROM)
    p_base.add_argument("--out", default="work/saves/base.mcd")

    p_info = sub.add_parser("info", help="inspect a save slot")
    p_info.add_argument("mcd")
    p_info.add_argument("--slot", type=int, default=1)

    p_edit = sub.add_parser("edit", help="edit a save file from a game-written base")
    p_edit.add_argument("src")
    p_edit.add_argument("dst")
    p_edit.add_argument("--slot", type=int, default=1)
    p_edit.add_argument("--money", type=int)
    p_edit.add_argument("--level", type=int)
    p_edit.add_argument("--hp", type=int)
    p_edit.add_argument("--mp", type=int)
    p_edit.add_argument("--stats", type=int)
    p_edit.add_argument("--exp", type=int)
    p_edit.add_argument("--all-items", type=int, dest="all_items")
    p_edit.add_argument("--item", action="append", type=parse_pair, help="IDX=QTY (repeatable)")
    p_edit.add_argument("--scrolls", type=int)
    p_edit.add_argument("--gods", type=int)
    p_edit.add_argument("--scenario")
    p_edit.add_argument("--map", type=int, dest="map_id")
    p_edit.add_argument("--flag", action="append", type=parse_pair, help="GLOBAL_IDX=VAL (repeatable)")
    p_edit.add_argument("--mons-on", type=int, dest="mons_on")

    p_fix = sub.add_parser("make-fixtures", help="generate standard test saves in work/saves/")
    p_fix.add_argument("--rom", default=DEFAULT_ROM)
    p_fix.add_argument("--base", default="work/saves/base.mcd")
    p_fix.add_argument("--out", default="work/saves")

    a = ap.parse_args(argv)
    if a.cmd == "make-base":
        p = make_base_save(Path(a.out), rom=a.rom)
        info = read_slot(p.read_bytes(), 1)
        print(f"created base {p}: scenario={info['scenario']} map={info['map_id']} money={info['money']} lv={info['chars'][0]['lv']}")
        return 0
    if a.cmd == "info":
        info = read_slot(Path(a.mcd).read_bytes(), a.slot)
        for k, v in info.items():
            print(f"{k}: {v}")
        return 0
    if a.cmd == "edit":
        buf = bytearray(Path(a.src).read_bytes())
        edit_slot(buf, slot=a.slot, money=a.money, level=a.level, hp=a.hp, mp=a.mp, stats=a.stats, exp=a.exp,
                  all_items=a.all_items, items=a.item, scrolls=a.scrolls, gods=a.gods,
                  scenario=a.scenario, map_id=a.map_id, flags=a.flag, mons_on=a.mons_on)
        Path(a.dst).parent.mkdir(parents=True, exist_ok=True)
        Path(a.dst).write_bytes(buf)
        print(f"wrote {a.dst} ({read_slot(buf, a.slot)['scenario']}, money={read_slot(buf, a.slot)['money']})")
        return 0
    if a.cmd == "make-fixtures":
        created = make_fixtures(Path(a.base), Path(a.out), rom=a.rom)
        for p in created:
            info = read_slot(p.read_bytes(), 1)
            print(f"created {p}: scenario={info['scenario']} map={info['map_id']} money={info['money']} lv={info['chars'][0]['lv']} items={info['items_count']}")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
