"""Unit tests for Phase 2 debug tools (save editor, scenes.tsv, warp.lua, string viewer)."""
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "debug"))
import save as savemod
import view_strings as svmod


def _make_synthetic_mcd() -> bytearray:
    buf = bytearray(savemod.MCD_SIZE)
    buf[0:2] = b"MC"
    # Directory frame 1: active single-block save BISLPS-00346PAL1
    d1 = 1 * savemod.FRAME_SIZE
    buf[d1] = 0x51
    struct.pack_into("<I", buf, d1 + 4, savemod.BLOCK_SIZE)
    struct.pack_into("<H", buf, d1 + 8, 0xFFFF)
    name = b"BISLPS-00346PAL1"
    buf[d1 + 10:d1 + 10 + len(name)] = name
    # Block 1 payload
    b = savemod.BLOCK_SIZE
    buf[b:b + 4] = b"SC\x13\x01"
    struct.pack_into("<H", buf, b + savemod.OFF_MAP_ID, 8)
    buf[b + savemod.OFF_SCENARIO:b + savemod.OFF_SCENARIO + 9] = b"FUJ01_01\x00"
    struct.pack_into("<I", buf, b + savemod.OFF_MONEY, 10000)
    for sidx in savemod.INV_SENTINELS:
        buf[b + savemod.OFF_INV + sidx] = 0xFF
    savemod.fix_mcd_xor(buf)
    return buf


def test_save_editor_roundtrip_and_xor():
    base_mcd = ROOT / "work" / "saves" / "base.mcd"
    buf = bytearray(base_mcd.read_bytes()) if base_mcd.exists() else _make_synthetic_mcd()
    info0 = savemod.read_slot(buf, 1)
    assert info0["scenario"] == "FUJ01_01"
    assert info0["map_id"] == 8

    savemod.edit_slot(
        buf, money=543210, level=42, hp=777, mp=333, stats=250,
        all_items=7, scrolls=6, gods=4, flags=[(1, 99)], mons_on=0,
    )
    info = savemod.read_slot(buf, 1)
    assert info["money"] == 543210
    assert info["chars"][0]["lv"] == 42
    assert info["chars"][0]["hp"] == 777 and info["chars"][0]["max_hp"] == 777
    assert info["chars"][0]["mp"] == 333 and info["chars"][0]["max_mp"] == 333
    assert info["scroll_unlock"] == [1] * 6
    assert info["scroll_lv"] == [6] * 6
    assert info["god_lv"] == [4] * 6
    blk = savemod.find_slot_block(buf, 1) * savemod.BLOCK_SIZE
    for sidx in savemod.INV_SENTINELS:
        assert buf[blk + savemod.OFF_INV + sidx] == 0xFF
    for frame in range(16):
        f = buf[frame * 128:(frame + 1) * 128]
        x = 0
        for byte in f[:-1]:
            x ^= byte
        assert x == f[-1]


def test_scenes_tsv_matches_warp_lua():
    tsv = ROOT / "tools" / "debug" / "scenes.tsv"
    lua = (ROOT / "tools" / "debug" / "warp.lua").read_text(encoding="utf-8")
    defined = set(re.findall(r"^\s+([a-zA-Z0-9_]+)\s*=\s*\{", lua, re.MULTILINE))
    seen = set()
    for ln in tsv.read_text(encoding="utf-8").splitlines():
        s = ln.split("#")[0].strip()
        if not s:
            continue
        parts = s.split("\t")
        assert len(parts) in (2, 3), f"bad TSV row: {ln!r}"
        name, flag = parts[0], parts[1]
        assert name not in seen, f"duplicate scene {name}"
        seen.add(name)
        assert name in defined, f"scene {name!r} missing from warp.lua SCENES"
        addr_s, val_s = flag.split("=", 1)
        assert 0x80000000 <= int(addr_s, 16) < 0x80200000
        assert 0 <= int(val_s, 16) <= 0xFF
    assert len(seen) >= 40


def test_string_viewer_packet_framing():
    blob = svmod.pack_strings([("SLPS:0x80010E20", b"\x81\x75\x83\x70"), ("SN:A:0", b"TEST")])
    assert len(blob) == 4 + len("SLPS:0x80010E20") + 4 + 4 + 4 + len("SN:A:0") + 4 + 4


def test_string_viewer_resolves_tree_if_unpacked():
    tree = ROOT / "work" / "disc" / "tree"
    if not (tree / "SLPS_003.46").exists():
        return
    cache = {}
    s1 = svmod.resolve_id("SLPS:0x80010E20", tree, cache)
    s2 = svmod.resolve_id("BATTLE:0:0", tree, cache)
    s3 = svmod.resolve_id("SN:KMS01_01.BIN:2", tree, cache)
    assert len(s1) > 4 and len(s2) > 4 and len(s3) > 4
