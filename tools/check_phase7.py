"""Phase 7 gate: python -X utf8 tools/check_phase7.py  ->  exit 0 when the English disc builds and holds nothing
it should not.

- tools/check.py: dump hash, tests, script lint (every rule, control codes), units, redraws
- tools/build.py builds the disc
- both discs are unpacked and compared: only the files below change, and inside them only the ranges the build owns
- the build's write log is read back (tools/romdiff.py), every moved pointer is followed to its string and every
  planned credit frame holds its encoding
- docs/polish.md is fully ticked
The emulator is not involved: that is phase 8.
"""
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

import build
import gfx
import insert
import romdiff
import strvideo
from pal_text import (BASE, FIXED, POINTERS, POOLS, ROOT, SECTOR, SN_COUNT, SN_TABLE, battle_fields, require,
                      scenarios)

# RAM ranges of SLPS_003.46 that the English build writes, apart from strings and pointer words.
PATCHES = (  # tools/english.asm, one entry per .org in the game's code
    (0x80014b10, 4), (0x80014b54, 4), (0x80014c44, 4), (0x80014c54, 4), (0x80014cd0, 4), (0x800517b8, 4),
    (0x8002f1f4, 16), (0x800811a0, 8), (0x800811bc, 4), (0x800811c8, 4), (0x80081498, 8), (0x80039180, 8),
    (0x80039284, 8), (0x80039374, 8), (0x800394a8, 8), (0x800394bc, 4), (0x80026830, 4), (0x8002d840, 4),
    (0x80036908, 4), (0x80034990, 4), (0x800349e8, 4), (0x80034b20, 4), (0x80034b44, 4), (0x8002d8f4, 4), (0x80039458, 4),
    (0x80039400, 4), (0x80039430, 4), (0x800314c4, 4),
    (0x80034b38, 4), (0x8008079c, 4), (0x80031550, 4), (0x8005a5b0, 0xc0), (0x80014040, 0x4c),
)
AREAS = (
    insert.FREE,  # moved strings
    (0x800B6200, 0x800B663E),  # engine code and tables
)
GLYPHS = (0x800B3AEE + (63+125+63)*24, 95*24)  # Latin letters in the dialogue font


def executable(original, built):
    require(len(original) == len(built), "SLPS_003.46 changed size")
    allowed = bytearray(len(original))

    def allow(start, length):
        allowed[start-BASE:start-BASE+length] = b"\1"*length

    for start, stop, _ in POOLS:
        allow(0x80000000+start, (stop-start+4) & ~3)
    for start, count, stride, _, _ in FIXED:
        allow(0x80000000+start, count*stride)
    for start, count, stride in POINTERS:
        for i in range(count):
            allow(0x80000000+start+i*stride, 4)
    for n in range(SN_COUNT):
        allow(SN_TABLE+BASE+24*n+16, 8)
    for start, length in PATCHES:
        allow(start, length)
    for start, stop in AREAS:
        allow(start, stop-start)
    allow(*GLYPHS)
    stray = [i for i, (a, b) in enumerate(zip(original, built)) if a != b and not allowed[i]]
    require(not stray, f"SLPS_003.46: {len(stray)} bytes written outside the allowed ranges, "
                       f"first at {BASE+stray[0]:#x}" if stray else "")


def scenario(original, built, exe_old, exe_new):
    """Only the string pools differ: same scenes, same code and symbols, same operands owning a string."""
    old = list(scenarios(exe_old, original))
    new = list(scenarios(exe_new, built))
    require([n for n, _ in old] == [n for n, _ in new], "SN.A: scene list changed")
    for n, ((name, before), (_, after)) in enumerate(zip(old, new)):
        heads = []
        for exe, archive, fields in ((exe_old, original, before), (exe_new, built, after)):
            sector, size = struct.unpack_from("<II", exe, SN_TABLE+24*n+16)
            start = sector*SECTOR
            heads.append(archive[start:fields[0].offset if fields else start+size])
        require(heads[0] == heads[1], f"{name}: code or symbols changed")
        require(sorted(r for f in before for r in f.refs) == sorted(r for f in after for r in f.refs),
                f"{name}: operands lost")


def battle(original, built):
    require(struct.unpack_from("<I", built)[0] == len(built)-4, "BATTLE.B length word")
    old, new = original[4:].split(b"\xff"*4), built[4:].split(b"\xff"*4)
    require(len(old) == len(new) and old[4:] == new[4:], "BATTLE.B: stat tables changed")
    require(all(len(p) % 4 == 0 for p in new), "BATTLE.B: unaligned section")
    for part, count in enumerate((60, 120, 446)):
        records = [r for r in new[part].split(b"\0") if r]
        require(len(records) == count, f"BATTLE part {part}: {len(records)} messages, {count} before")
    names = list(battle_fields(original))[3][1]
    allowed = {i for f in names for i in range(f.offset, f.offset+16)}
    at_old = 4 + sum(len(p)+4 for p in old[:3])
    at_new = 4 + sum(len(p)+4 for p in new[:3])
    require(len(old[3]) == len(new[3])
            and all(a == b or at_old+i in allowed for i, (a, b) in enumerate(zip(old[3], new[3]))),
            "BATTLE.B: enemy table changed outside the names")
    require(at_new+len(new[3]) < len(built), "BATTLE.B: truncated")


def every_copy(name, original, built, old, new, allowed):
    """Each place the original holds the packed picture old now holds new."""
    require(new != old, f"{name}: still the original picture")
    at = original.find(old)
    require(at >= 0, f"{name}: original picture not found")
    while at >= 0:
        require(built[at:at+len(old)] == new, f"{name}: the copy at {at:#x} does not hold the redraw")
        allowed[at:at+len(old)] = b"\1"*len(old)
        at = original.find(old, at+len(old))


def pictures(tree, rel, original, built, exe):
    """Every copy of a redrawn picture holds its repacked block, and nothing else changes."""
    require(len(original) == len(built), f"{rel} changed size")
    allowed = bytearray(len(original))
    for name, (path, member, index) in gfx.SOURCES.items():
        if path != rel:
            continue
        _, found = gfx.load(tree, (path, member, index))
        pos, comp, tim = found[index]
        base = gfx.member(exe, path, member)[1]*SECTOR if member else 0
        block = original[base+pos:base+pos+4+comp]
        drawn = gfx.put(tim, Image.open(gfx.EN/f"{name}.png"))
        if name in insert.EXTRA:
            drawn = insert.EXTRA[name](drawn)
        every_copy(name, original, built, block, block[:8] + gfx.packed_to(drawn, comp-4), allowed)
    stray = [i for i, (a, b) in enumerate(zip(original, built)) if a != b and not allowed[i]]
    require(not stray, f"{rel}: {len(stray)} bytes changed outside the redrawn pictures")


def readback(original, built, writes):
    """Every write the build logged is on the disc, no two overlap, and nothing else in the executable changed."""
    log = [(start, bytes.fromhex(old), bytes.fromhex(new), writer) for start, old, new, writer in writes]
    errors, _ = romdiff.check(original, built, set(), log)
    require(not errors, "SLPS_003.46 does not match the build's write log: " + "; ".join(errors[:5]))


def pointers(built, moved):
    """Each pointer word of a moved string holds the address the build gave it, and the string starts there."""
    for ident, words, address, value in moved:
        for word in words:
            found, = struct.unpack_from("<I", built, int(word, 16)-BASE)
            require(found == address, f"{ident}: pointer {word} holds {found:#x}, the string starts at {address:#x}")
        text = bytes.fromhex(value) + b"\0"
        require(built[address-BASE:address-BASE+len(text)] == text, f"{ident}: its text is not at {address:#x}")


def movie(original, built, expected):
    """expected: the original with the planned frames encoded (strvideo.planned)."""
    require(len(original) == len(built) == len(expected), "END.STR changed size")
    size = strvideo.SECTOR
    for pos in range(0, len(original), size):
        a, b, want = original[pos:pos+size], built[pos:pos+size], expected[pos:pos+size]
        if want == a:
            require(b == a, f"END.STR: sector {pos//size} changed outside the credit cards")
        else:  # the sector's checksum, after the data, is the disc packer's
            end = 40+strvideo.DATA
            require(b[:end] == want[:end], f"END.STR: sector {pos//size} does not hold its planned credit frame")


def compare(before, after, log):
    files = lambda root: {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}
    old, new = files(before), files(after)
    require(old.keys() == new.keys(), f"files differ: {sorted(old.keys() ^ new.keys())}")
    changed = {rel for rel in old if old[rel].read_bytes() != new[rel].read_bytes()}
    drawn = {path for path, _, _ in gfx.SOURCES.values()}
    expected = drawn | {"SLPS_003.46", "BATTLE.B", "A/SN.A", "MOV/END.STR"}
    require(changed == expected, f"changed files: unexpected {sorted(changed-expected)}, "
                                 f"missing {sorted(expected-changed)}")
    data = lambda files, rel: files[rel].read_bytes()
    exe = data(old, "SLPS_003.46")
    exe_new = data(new, "SLPS_003.46")
    executable(exe, exe_new)
    readback(exe, exe_new, log["exe"])
    pointers(exe_new, log["pointers"])
    for rel, digest in log["files"].items():
        require(hashlib.sha1(data(new, rel)).hexdigest() == digest, f"{rel}: not the bytes the build wrote")
    scenario(data(old, "A/SN.A"), data(new, "A/SN.A"), exe, exe_new)
    battle(data(old, "BATTLE.B"), data(new, "BATTLE.B"))
    for rel in sorted(drawn):
        pictures(before, rel, data(old, rel), data(new, rel), exe)
    original = data(old, "MOV/END.STR")
    movie(original, data(new, "MOV/END.STR"), strvideo.planned(original))
    print(f"{len(changed)} files changed, each only where the build may write")


def main():
    for step in (["tools/check.py"], ["tools/build.py"]):
        if subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT, stdin=subprocess.DEVNULL).returncode:
            sys.exit(f"phase 7: FAILED ({step[0]})")
    open_lines = [line for line in (ROOT/"docs/polish.md").read_text(encoding="utf-8").splitlines()
                  if line.startswith("- [ ]")]
    require(not open_lines, f"docs/polish.md: {len(open_lines)} lines not ticked")
    with tempfile.TemporaryDirectory(dir=ROOT/"build") as tmp:
        before, after = Path(tmp)/"before", Path(tmp)/"after"
        before.mkdir()
        after.mkdir()
        build.unpack(before)
        build.run_tool(after, "dumpsxiso", "-x", "tree", "-s", "layout.xml", ROOT/"build/pal_en.cue")
        log = json.loads((ROOT/"build/pal_en.writes.json").read_text(encoding="utf-8"))
        compare(before/"tree", after/"tree", log)
    print("phase 7: ok")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError) as error:
        sys.exit(f"phase 7: FAILED: {error}")
