"""Rebuild Pal from the verified split-track dump. --identity tests an unedited rebuild."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import check_rom

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools/mkpsxiso/mkpsxiso-2.30-win64"
TITLE = "Pal - Shinken Densetsu (Japan)"
CUE = ROOT / "rom" / f"{TITLE}.cue"
TRACKS = [ROOT / "rom" / f"{TITLE} (Track {n}).bin" for n in (1, 2)]
SECTOR = 2352


def run_tool(folder, name, *args):
    exe = TOOLS / f"{name}.exe"
    if not exe.is_file():
        raise FileNotFoundError(f"missing {exe} (see AGENTS.md for mkpsxiso v2.30 setup)")
    result = subprocess.run([exe, *args], cwd=folder, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f"{name} exited {result.returncode}:\n{result.stdout.decode(errors='replace')}")


def unpack(folder):
    # Relative sources in layout.xml keep each build independent of work/disc.
    run_tool(folder, "dumpsxiso", "-x", "tree", "-s", "layout.xml", CUE)


def pack(folder):
    run_tool(folder, "mkpsxiso", "-y", "-o", "pal_en.bin", "-c", "pal_en.cue", "layout.xml")


def msf(sectors):
    minutes, remainder = divmod(sectors, 75 * 60)
    seconds, frames = divmod(remainder, 75)
    return f"{minutes:02}:{seconds:02}:{frames:02}"


def verify_identity(folder):
    # mkpsxiso merges the two BINs. The original audio INDEX 01 is 150 sectors
    # into the second file, so both audio indexes move by the data track length.
    audio = TRACKS[0].stat().st_size // SECTOR
    expected = ['FILE "pal_en.bin" BINARY', 'TRACK 01 MODE2/2352', 'INDEX 01 00:00:00',
                'TRACK 02 AUDIO', f'INDEX 00 {msf(audio)}', f'INDEX 01 {msf(audio + 150)}']
    lines = (folder / "pal_en.cue").read_text(encoding="ascii").splitlines()
    if [line.strip() for line in lines if line.strip()] != expected:
        raise ValueError(f"unexpected single-BIN cue sheet: {lines}")

    with (folder / "pal_en.bin").open("rb") as image:
        for n, track in enumerate(TRACKS, 1):
            digest = hashlib.sha1()
            with track.open("rb") as original:
                while block := original.read(512 * SECTOR):
                    start = image.tell()
                    actual = image.read(len(block))
                    if actual != block:
                        first = next((i for i, b in enumerate(actual) if b != block[i]), len(actual))
                        lba, offset = divmod(start + first, SECTOR)
                        raise ValueError(f"track {n} differs at LBA {lba}, byte {offset}")
                    digest.update(actual)
            print(f"Track {n} identical ({track.stat().st_size // SECTOR} sectors, SHA-1 {digest.hexdigest()})")
        if image.read(1):
            raise ValueError("unexpected data after track 2")


def build(*, identity=False, marker=False):
    records = []
    check_rom.check()
    output = ROOT / "build"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        folder = Path(tmp)
        unpack(folder)
        if marker:
            import markers
            records = markers.patch(folder)
        elif not identity:
            import insert
            records = insert.patch(folder)
            (folder / "writes.json").write_text(json.dumps(records), encoding="utf-8")
        pack(folder)
        if identity:
            verify_identity(folder)
        for filename in ("pal_en.bin", "pal_en.cue"):
            (folder / filename).replace(output / filename)
        # The log and Track 1 split belong to the English disc just written; an identity or marker disc has neither.
        log = output / "pal_en.writes.json"
        track1 = output / "pal_en_track1.bin"
        if (folder / "writes.json").exists():
            (folder / "writes.json").replace(log)
            audio = TRACKS[1].read_bytes()
            combined = (output / "pal_en.bin").read_bytes()
            if not combined.endswith(audio):
                raise ValueError("Track 2 (CD audio) in build/pal_en.bin does not match the original dump")
            track1.write_bytes(combined[:-len(audio)])
        else:
            log.unlink(missing_ok=True)
            track1.unlink(missing_ok=True)
    print("Built build/pal_en.cue + build/pal_en.bin")
    return records


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--identity", action="store_true", help="skip edits and verify both tracks and cue indexes")
    mode.add_argument("--marker", action="store_true", help="insert engine and Phase 5 test strings")
    try:
        build(**vars(parser.parse_args()))
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"build failed: {error}\n")
