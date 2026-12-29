"""Reviews count only for the text they read, and a finding stays open until it is settled."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import batches  # noqa: E402
import review  # noqa: E402

REPORT = """### Issues
#### Critical
none
#### Important
EV_001:5 - gist - wrong speaker - suggested EN: "Say \\"hi\\"."
#### Minor
1. `NAME:やました　まさき` - surname - order - suggested EN: "Masaki Yamashita"
The whole scene drags.
### Assessment
issue - one thing.
"""
KNOWN = {"EV_001:5": {}, "NAME:やました　まさき": {}}


def test_a_report_is_void_once_its_source_changes(tmp_path):
    source, report = tmp_path/"a.txt", tmp_path/"a.md"
    source.write_text("one", encoding="utf-8")
    report.write_text(REPORT, encoding="utf-8")
    assert not review.done(report, source)  # nothing says which text it read
    review.stamp(report).write_text(f"{review.digest(source)}  a.txt\n", encoding="utf-8")
    assert review.done(report, source)
    source.write_text("two", encoding="utf-8")
    assert not review.done(report, source)


def test_findings_are_read_with_id_level_and_suggestion():
    found = review.findings(REPORT, KNOWN)
    assert [(key, level, en) for key, level, _, en in found] == [
        ("EV_001:5", "Important", 'Say "hi".'), ("NAME:やました　まさき", "Minor", "Masaki Yamashita"), (None, "Minor", None)]


def test_only_a_waiver_settles_a_serious_finding(tmp_path, monkeypatch):
    monkeypatch.setattr(review, "POLISH", tmp_path/"polish.md")
    review.POLISH.write_text("- [ ] EV_001:5 - later\n- [ ] NAME:やました　まさき - later\n", encoding="utf-8")
    left = review.unsettled(REPORT, KNOWN, review.polish())
    assert left[0] == "Important EV_001:5" and len(left) == 2  # the Minor with an id is filed, the one without is not
    review.POLISH.write_text("- [x] EV_001:5 - gist - waived: the scene needs it\n", encoding="utf-8")
    assert "Important EV_001:5" not in review.unsettled(REPORT, KNOWN, review.polish())
    assert review.unsettled(REPORT, KNOWN, {}, lambda key: False) == ["Minor The whole scene drags."]


def test_a_table_line_is_read_again_when_anything_the_reviewer_saw_changes(tmp_path, monkeypatch):
    names = tmp_path/"messages/speaker_scenes.tsv"
    names.parent.mkdir()
    names.write_text("jp\tscenes\ten\tnote\nしゅふ\tMNT01_03\tHousehusband\ta man\n", encoding="utf-8")
    monkeypatch.setattr(batches, "ROOT", tmp_path)
    monkeypatch.setattr(review, "REVIEW", tmp_path)
    monkeypatch.setattr(review, "table_ids", list)
    entry = {"id": "NAME:しゅふ", "jp": "しゅふ", "en": "Housewife", "box": "name", "refs": []}
    known = {entry["id"]: entry}
    source, report = tmp_path/"t01.txt", tmp_path/"t01.md"
    source.write_text(batches.pair_text(entry, entry["en"]) + "\n## END - 1 entries\n", encoding="utf-8")
    assert "Househusband in MNT01_03" in source.read_text(encoding="utf-8")
    report.write_text(REPORT, encoding="utf-8")
    review.stamp(report).write_text(review.digest(source), encoding="utf-8")
    assert review.unread(known) == []
    assert review.unread({entry["id"]: entry | {"en": "Homemaker"}}) == [entry["id"]]
    assert review.unread({entry["id"]: entry | {"jp": "しゅふ！"}}) == [entry["id"]]
    before = names.read_text(encoding="utf-8")
    for old, new in (("Househusband", "Homemaker"), ("MNT01_03", "MNT01_01")):
        names.write_text(before.replace(old, new), encoding="utf-8")
        assert review.unread(known) == [entry["id"]]
    names.write_text(before, encoding="utf-8")
    assert review.unread(known) == []
