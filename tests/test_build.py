"""Disc round trip and checks for mistakes that a successful boot can miss."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build


@pytest.mark.skipif(not build.CUE.exists(), reason="requires the original dump")
def test_disc_roundtrip(tmp_path):
    build.check_rom.check()
    build.unpack(tmp_path)
    build.pack(tmp_path)
    build.verify_identity(tmp_path)

    # Prove that a staged change reaches the disc even with a pristine
    # work/disc/tree present. This copy is only used for the test.
    marker = b"PAL-STAGING-TEST"
    with (tmp_path / "tree/SYSTEM.CNF").open("r+b") as config:
        config.write(marker)
    build.pack(tmp_path)
    with pytest.raises(ValueError, match="track 1 differs"):
        build.verify_identity(tmp_path)
    with (tmp_path / "pal_en.bin").open("rb") as image:
        assert any(marker in chunk for chunk in iter(lambda: image.read(build.SECTOR * 512), b""))


def test_audio_and_cue_checks(tmp_path, monkeypatch):
    tracks = [tmp_path / "data.bin", tmp_path / "audio.bin"]
    monkeypatch.setattr(build, "TRACKS", tracks)
    data = bytes(build.SECTOR)
    audio = bytes(150 * build.SECTOR) + b"A" * build.SECTOR
    tracks[0].write_bytes(data)
    tracks[1].write_bytes(audio)
    cue = tmp_path / "pal_en.cue"
    image = tmp_path / "pal_en.bin"
    header = 'FILE "pal_en.bin" BINARY\nTRACK 01 MODE2/2352\nINDEX 01 00:00:00\nTRACK 02 AUDIO\n'
    cue.write_text(header + 'INDEX 00 00:00:01\nINDEX 01 00:02:01\n', encoding="ascii")
    image.write_bytes(data + audio)
    build.verify_identity(tmp_path)
    for changed in (audio[:-1], audio[:-1] + b"B"):
        image.write_bytes(data + changed)
        with pytest.raises(ValueError, match="track 2 differs at LBA 151, byte 2351"):
            build.verify_identity(tmp_path)
    image.write_bytes(data + audio + b"!")
    with pytest.raises(ValueError, match="after track 2"):
        build.verify_identity(tmp_path)
    image.write_bytes(data + audio)
    cue.write_text(header + 'INDEX 00 00:00:00\nINDEX 01 00:02:00\n', encoding="ascii")
    with pytest.raises(ValueError, match="cue sheet"):
        build.verify_identity(tmp_path)
