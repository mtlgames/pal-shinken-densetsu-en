"""Regression tests for Pal's script boundaries, codec and translation safety."""
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from debug import view_strings
import extract
from pal_text import BASE, Field, jp_table


def test_control_arguments_are_opaque_and_indents_survive():
    table = jp_table(scenario=True)
    raw = bytes.fromhex("8140 24 01245601 1a 071b 0a 9347 07 0c 20")
    jp, size = table.decode(raw, length=len(raw))
    assert size == len(raw)
    assert jp == "　{var:01245601}{callback:071B}{nl}{target}{wait}{page} "
    assert table.encode(jp) == raw
    with pytest.raises(ValueError, match="needs 4"):
        table.encode("{var:0124}")


def test_unknown_byte_does_not_hide_following_text():
    table = jp_table()
    raw = b"\x08" + "・・・！".encode("cp932")
    jp, size = table.decode(raw, length=len(raw))
    assert jp == "[08]・・・！" and size == len(raw)
    assert table.encode(jp) == raw
    with pytest.raises(ValueError, match="unknown bytes"):
        extract.entry(table, raw, Field("unknown", 0, len(raw), "battle"), "en")


def test_coverage_rejects_a_missing_tail():
    raw = "パル！？".encode("cp932")
    with pytest.raises(ValueError, match="uncovered"):
        extract.coverage("BATTLE", raw, [Field("cut", 0, 4, "battle")])


def test_dump_protects_translation_and_detects_jp_drift(tmp_path):
    key = Path("SLPS/SLPS.json")
    field = Field("SLPS:0x80010448", 0, 4, "test")
    docs = {key: [extract.entry(jp_table(), "パル".encode("cp932"), field, "en")]}
    extract.sync(docs, tmp_path, check=False)
    path = tmp_path / key
    rows = json.loads(path.read_text(encoding="utf8"))
    rows[0].update(en="Pal", status="done")
    path.write_text(json.dumps(rows), encoding="utf8")
    with pytest.raises(ValueError, match="refusing"):
        extract.sync(docs, tmp_path, check=False)
    extract.sync(docs, tmp_path, check=True)
    assert json.loads(path.read_text(encoding="utf8")) == rows
    rows[0]["jp"] = "パ"
    path.write_text(json.dumps(rows), encoding="utf8")
    with pytest.raises(ValueError, match="jp differs"):
        extract.sync(docs, tmp_path, check=True)


def test_viewer_reads_whole_fixed_width_names():
    name = "じょうきゅうへい".encode("cp932")
    block = b"\n" + (name + b"\n")*189 + b"\0\0"
    battle = bytes(4) + (b"\xff"*4).join([b""]*3 + [block])
    assert view_strings.load_battle_parts(battle)[3] == [name]*189
    addr = 0x8008B14D
    name = "パル　　　　".encode("cp932")
    exe = bytes(addr - BASE) + name + b"\n" + name + b"\n\0"
    assert view_strings.load_slps_string(exe, addr) == name
