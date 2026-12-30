"""The phase 7 gate refuses what it once let through, and the longest English still fits. No dump needed."""
import json
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_phase7 as gate  # noqa: E402
import fit  # noqa: E402
import insert  # noqa: E402
import strvideo  # noqa: E402
from pal_text import BASE  # noqa: E402


def moved_string():
    """A tiny executable with one string moved behind a pointer word."""
    original = bytes(64)
    built = bytearray(original)
    text = b"Fuji Village"
    address = BASE + 16
    built[0:4] = struct.pack("<I", address)
    built[16:16+len(text)] = text
    log = [[0, bytes(4).hex(), bytes(built[:4]).hex(), "pointer"],
           [16, bytes(len(text)).hex(), text.hex(), "moved strings"]]
    return original, built, log, [["SLPS:test", [hex(BASE)], address, text.hex()]]


def test_a_pointer_off_by_one_fails():
    original, built, log, moved = moved_string()
    gate.readback(original, bytes(built), log)
    gate.pointers(bytes(built), moved)
    built[0] += 1  # "uji Village"
    with pytest.raises(ValueError, match="pointer"):
        gate.pointers(bytes(built), moved)
    with pytest.raises(ValueError, match="write log"):
        gate.readback(original, bytes(built), log)


def test_a_stray_byte_and_overlapping_writes_fail():
    original, built, log, _ = moved_string()
    with pytest.raises(ValueError, match="write log"):
        gate.readback(original, bytes(built), log + [log[1]])
    built[40] = 1
    with pytest.raises(ValueError, match="write log"):
        gate.readback(original, bytes(built), log)


def test_a_credit_frame_left_japanese_fails():
    original = bytes(3*strvideo.SECTOR)
    expected = bytearray(original)
    expected[strvideo.SECTOR+40] = 1  # the planned frame is in the second sector
    gate.movie(original, bytes(expected), bytes(expected))
    with pytest.raises(ValueError, match="planned credit frame"):
        gate.movie(original, original, bytes(expected))
    stray = bytearray(expected)
    stray[0] = 1
    with pytest.raises(ValueError, match="outside the credit cards"):
        gate.movie(original, bytes(stray), bytes(expected))


@pytest.mark.parametrize("ident", ["SLPS:0x80012BCC", "SLPS:0x8008A4B0"])
def test_damage_messages_keep_the_number_whole(ident):
    entry = next(e for e in json.loads((ROOT/"script/SLPS/SLPS.json").read_text(encoding="utf-8")) if e["id"] == ident)
    number = "７"*7  # full-width: two cells each
    longest = {"{target}": "Stewardess Robot A", "{number}": number, "{status}": "x"*fit.SIZES["status"]}
    lines = insert.wrapped(entry["en"], fit.COLS)
    for macro, value in longest.items():
        lines = lines.replace(macro, value)
    lines = lines.split("{nl}")
    assert any(number in line for line in lines)
    assert all(len(line) + line.count("７") <= fit.COLS for line in lines) and len(lines) <= fit.ROWS


def test_a_window_load_over_the_buffer_is_refused():
    insert.window("ok", b"a"*511, "a"*511)
    with pytest.raises(ValueError, match="halfwords"):
        insert.window("long", b"a"*512, "a"*512)
    with pytest.raises(ValueError, match="halfwords"):
        insert.window("expands", b"a"*500, "a"*500 + "{number}")
