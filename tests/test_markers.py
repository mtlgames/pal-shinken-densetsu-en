"""Guard the rendering and packing assumptions made by the Phase 5 probes."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import latin
import markers
from pal_text import Field


def test_font_does_not_touch_badges_or_hooks():
    data = bytearray(b"\xff"*0xb0000)
    latin.font(data)
    start = 0xb3aee - 0xf800 + 251*24
    assert all(c == 255 for c in data[:start]+data[start+95*24:])
    assert data[start:start+24] == bytes(24)
    assert all(0 < sum(latin.rows(n)) for n in range(33, 127))


def test_block_bpe_literal_table_and_repeated_symbols():
    data = bytes(range(256))*8 + b"\x00\x11"*1024 + b"x"*259
    encoded = latin.pack(data)
    assert len(encoded) < len(data)
    assert latin.unpack(encoded) == data


def test_dual_variable_and_callback():
    controls = "{var:01D25601}{var:01D05601}{nl}"
    jp = "{callback:0109}ガラクタを"+controls
    f = Field("SN:test:1", 0, 20, "scenario")
    marker = markers.marker(f, jp, 10000, markers.limits())
    assert marker.startswith("{callback:0109}") and marker.endswith(controls)
    assert len(markers.drawn(marker).rstrip()) == 36


def test_fixed_names_and_item_effect_limits():
    for box, size in (("party-long", 18), ("equipment", 16), ("spell", 12), ("element", 10)):
        name = markers.marker(Field("SLPS:test", 0, size, box), "", 1, markers.limits())
        assert len(name.encode("cp932")) == size
        assert name.endswith("　")
    f = Field("SLPS:test", 0, 24, "effect")
    assert len(markers.marker(f, "とうぼう１００パーセント", 0, markers.limits())) == 16
