"""Strings the game appends after a name, and pictures stored more than once. No dump needed."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_phase7 as gate  # noqa: E402
import fit  # noqa: E402
import insert  # noqa: E402
import palscript  # noqa: E402
from pal_text import jp_table  # noqa: E402

SCRIPT = json.loads((ROOT / "script/SLPS/SLPS.json").read_text(encoding="utf-8"))
PARTY = [e["en"] for e in SCRIPT if e["box"] == "party-long" and e["en"]]
ITEMS = [e["en"] for e in SCRIPT if e["box"] == "item" and e.get("en")]
SPELLS = [e["en"] for e in SCRIPT if e["box"] == "spell" and e["en"]]
APPENDED = [e for e in SCRIPT if e["status"] != "data" and palscript.lead(e)]


def shown(value, name, fill):
    """The window's rows once the game has put the name in front of the built bytes."""
    text = value.decode("cp932").replace("\n", "{nl}")
    for macro, word in fill.items():
        text = text.replace(macro, word)
    return (name + text).split("{nl}")


def test_the_reserve_covers_every_party_name():
    assert max(map(len, PARTY)) <= fit.NAME
    boxes = [e["box"] for e in APPENDED]
    assert boxes.count("ailment-message") == 30 and len(APPENDED) == 30 + 24 + 9 + 1


@pytest.mark.parametrize("entry", APPENDED, ids=lambda e: e["id"])
def test_the_assembled_message_fits(entry):
    value = insert.message(jp_table(True), entry)
    # The expansion turns the game's kanji into names; here the built bytes still hold {item} and {spell}.
    text = entry["en"]
    fills = [{"{item}": word} for word in ITEMS] if "{item}" in text else [{}]
    if "{spell}" in text:
        fills = [{"{spell}": word} for word in SPELLS]
    if entry["box"] == "ailment-message":
        assert len(value) <= 30 and value[:2] == b"\n "  # the game reads from byte 1
        value = value[1:]
    names = [f"Team {n}" for n in PARTY] if entry["id"] == "SLPS:0x80012C80" else PARTY
    for name in names:
        for fill in fills:
            table = jp_table(True)
            rows = shown(decoded(table, value, fill), name, {})
            assert rows[0].startswith(name + " ")
            assert len(rows) <= fit.ROWS and max(map(len, rows)) <= fit.COLS, rows


def decoded(table, value, fill):
    """The built bytes with the game's {item}/{spell} stand-ins replaced."""
    for macro, word in fill.items():
        value = value.replace(table.encode(macro), word.encode("cp932"))
    return value


def test_every_copy_of_a_picture_must_change():
    original = b"..OLD..OLD."
    allowed = bytearray(len(original))
    gate.every_copy("sign", original, b"..NEW..NEW.", b"OLD", b"NEW", allowed)
    assert bytes(allowed) == bytes([0, 0, 1, 1, 1, 0, 0, 1, 1, 1, 0])
    with pytest.raises(ValueError, match="copy at 0x7"):
        gate.every_copy("sign", original, b"..NEW..OLD.", b"OLD", b"NEW", bytearray(len(original)))
