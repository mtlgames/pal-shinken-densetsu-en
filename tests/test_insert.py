"""The English build's layout and packing rules. None of these need the dump."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import gfx  # noqa: E402
import insert  # noqa: E402
import menufont  # noqa: E402
import strvideo  # noqa: E402
from latin import pack, unpack  # noqa: E402
from pal_text import jp_table  # noqa: E402


def unit(en, box="speech", pre="", post="{wait}{page}"):
    return {"en": en, "box": box, "pre": pre, "post": post}


def test_lines_fill_operands_top_first():
    assert insert.operands(unit("Hello there."), "Pal", 4) == ["Pal{nl}", "Hello there.{wait}{page}", "", ""]
    # More lines than operands: the last one takes the rest.
    assert insert.operands(unit("one{nl}two{nl}three", "text"), "", 2) == ["one{nl}", "two{nl}three{wait}{page}"]


def test_an_added_page_needs_no_line_break():
    assert insert.operands(unit("A{wait}{reset}B", "text", post=""), "", 2) == ["A{wait}{reset}", "B"]


def test_yen_takes_the_backslash_byte():
    assert insert.encode(jp_table(True), "￥{var:01555601}") == b"\x5c\x24\x01\x55\x56\x01"


def test_fixed_names_stop_the_reader():
    assert insert.terminated(b"Pal", 12) == b"Pal" + b"\x81\x40"*4 + b" "
    assert insert.terminated(b"abc", 4) == b"abc\0"
    with pytest.raises(ValueError):
        insert.terminated(b"abcde", 4)


def test_equipment_names_end_at_the_column_edge():
    value = insert.right_aligned("Collar", b"Collar", 16)
    pad = value[:value.index(b"C")]
    width = 8*pad.count(b"\x81\x40") + 3*pad.count(b" ") + menufont.width("Collar")
    assert len(value) == 16 and 62 <= width <= 64


@pytest.mark.parametrize("extra", [0, 1, 4, 5, 6, 7, 132, 133, 400])
def test_redraw_fills_the_original_length(extra):
    data = bytes(range(64))*80
    length = len(pack(data)) + extra
    stream = gfx.packed_to(data, length)
    assert len(stream) == length and unpack(stream) == data


def test_menu_widths_cover_ascii():
    table = insert.widths_table()
    assert len(table) == 95 and table[0] == menufont.SPACE and table[ord("0")-32] == menufont.DIGIT


def test_video_frame_ends_with_the_end_code():
    data = strvideo.encode([[244]*320]*240, 9*strvideo.DATA)
    words = [data[i+1] << 8 | data[i] for i in range(8, len(data), 2)]
    bits = "".join(f"{w:016b}" for w in words).rstrip("0")
    assert bits.endswith("0111111111") and len(data) % 4 == 0
