"""Setup invariants: the dump listing is real, and a wrong dump is refused."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import check_rom


def test_rom_sha1_lists_both_tracks_and_the_cue():
    rows = [l.split(None, 1) for l in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")]
    assert rows == [
        ["9c33a197d8083345705f1a96f9c052bd7cb495ae", "rom/Pal - Shinken Densetsu (Japan) (Track 1).bin"],
        ["e8a05b973bc929757d6686ffa5be225da9ecaa7d", "rom/Pal - Shinken Densetsu (Japan) (Track 2).bin"],
        ["bb46ac34a8c28456108338f6f0148c83f6bd6d4c", "rom/Pal - Shinken Densetsu (Japan).cue"]]


def test_wrong_dump_is_refused(tmp_path):
    listing = tmp_path / "rom.sha1"
    listing.write_text("0" * 40 + "  tests/test_setup.py\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="expected 0000"):
        check_rom.check(listing)
