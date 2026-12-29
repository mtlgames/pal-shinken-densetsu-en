"""The translation and graphics tools: layout, term matching, repeated lines, redraw checks."""
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import batches  # noqa: E402
import fit  # noqa: E402
import gfx  # noqa: E402
import gfx_credits  # noqa: E402
import gfx_draw  # noqa: E402
import menufont  # noqa: E402
import palscript  # noqa: E402
import repeats  # noqa: E402


def test_wrap_balances_lines_and_counts_macros():
    assert fit.wrap("aaaa bbbb cccc dddd", 12) == ["aaaa bbbb", "cccc dddd"]
    assert fit.wrap("one{nl}two") == ["one", "two"]
    assert fit.size("{target}") == fit.SIZES["target"]
    # The game's windows: a wrapped line never exceeds the box when every word fits it.
    text = "Every one of the Seven Lucky Gods has a lesson for you, so go and see them all, Pal!"
    assert all(len(line) <= fit.COLS for line in fit.wrap(text))


def test_pages_split_where_the_window_empties():
    assert fit.pages("one{wait}{reset}two{wait}{page}three") == ["one", "two", "three"]


def test_menu_font_widths_match_the_glyphs():
    assert menufont.width("I") == 4 and menufont.width("5") == menufont.DIGIT and menufont.width(" ") == menufont.SPACE
    assert all(len(set(map(len, rows))) == 1 for rows in menufont.TABLE.values())


@pytest.mark.parametrize("jp, term, found", [
    ("パルは　いった", "パル", True),
    ("スパルタの　おとこ", "パル", False),
    ("カオルさん", "カオル", True),
    ("めがみさまが　いる", "めがみさま", True),
])
def test_terms_are_found_in_kana_text(jp, term, found):
    assert palscript.has_term(jp, term) is found


def test_yen_is_encodable_and_backslash_is_not():
    assert batches.encodable("￥") and batches.encodable("~")
    assert not batches.encodable("\\") and not batches.encodable("é")


def test_repeated_lines_match_whatever_their_variables():
    a, b = "{var:01555601}こで / ￥{var:01565601}に", "「{var:01B35601}こで / ￥{var:01B45601}に"
    assert repeats.level(a) == repeats.level(b)
    assert repeats.mask(a)[1] == ["{var:01555601}", "{var:01565601}"]


def test_redraw_check_catches_stray_pixels_and_untouched_boxes():
    old = Image.new("P", (16, 8), 3)
    new = old.copy()
    new.putpixel((2, 2), 5)
    assert gfx.problems("x", old, new, [(0, 0, 4, 4)]) == []
    new.putpixel((9, 1), 5)
    assert "outside" in gfx.problems("x", old, new, [(0, 0, 4, 4)])[0]
    assert "nothing changed" in gfx.problems("x", old, old, [(0, 0, 4, 4)])[0]
    new.putpixel((2, 2), 40)
    assert any("16-colour" in p for p in gfx.problems("x", old, new, [(0, 0, 16, 8)]))


def test_redraw_check_finds_strokes_left_beside_a_box():
    old = Image.new("RGB", (40, 24), "white").quantize(4)
    ink = next(i for i in range(4) if old.getpalette()[i*3:i*3+3] != old.getpalette()[old.getpixel((0, 0))*3:][:3])
    for x in range(17, 22):
        old.putpixel((x, 10), ink)
    assert gfx.leftovers(old, [(10, 8, 12, 6)]) == []
    assert gfx.leftovers(old, [(10, 8, 10, 6)]) == [((10, 8, 10, 6), [(20, 10), (21, 10)], False)]
    assert gfx.leftovers(old, [(10, 8, 10, 6), (20, 8, 10, 6)]) == []


def test_a_scenario_box_may_take_extra_pages():
    box = {"id": "X:1", "box": "text", "speaker": "", "jp": "みこさま", "refs": ["X:1-1"]}
    assert batches.problems(box, "One.{wait}{reset}Two.", []) == []
    assert batches.problems(box, "One.{wait}Two.", [])


def test_icon_words_lie_inside_their_redrawn_area():
    boxes = gfx.rects()
    lines = (ROOT / "gfx/words.tsv").read_text(encoding="utf-8").splitlines()[1:]
    assert len(lines) == 8 + 34 + 35  # badges, menu1, menu2
    for name, _, _, text, *box in (line.split("\t") for line in lines):
        x, y, w, h = map(int, box)
        assert any(a <= x and b <= y and x+w <= a+c and y+h <= b+d for a, b, c, d in boxes[name]), text


def test_credits_cards_are_in_order_and_drawable():
    cards = gfx_credits.cards()
    spans = list(cards)
    assert len(spans) == 23 and all(a <= b for a, b in spans)
    assert all(first[1] < second[0] for first, second in zip(spans, spans[1:]))
    assert gfx_credits.draw(cards[spans[0]]).size == (320, 240)


def test_text_that_does_not_fit_a_picture_is_refused():
    with pytest.raises(ValueError):
        gfx_draw.centre(Image.new("P", (32, 8)), (0, 0, 16, 8), "ESCAPE", 1)
