"""Extract Pal's original text, or verify the checked-in script against a fresh unpack."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import tempfile

import build
import check_rom
from pal_text import ROOT, battle_fields, exe_fields, jp_table, require, scenarios

SCRIPT = ROOT / "script"
# Independent totals for this revision, including blanks and internal records.
# Fields, payload bytes, references, non-text records.
EXPECTED = {
    "SLPS": (946, 24025, 456, 21),
    "BATTLE": (815, 27133, 0, 43),
    "SN": (29362, 577568, 40822, 4249),
}
GLYPH = (rb"(?:\x81[\x40-\x7e\x80-\xfc]|\x82[\x4f-\x58\x60-\x79\x81-\x9a\x9f-\xf1]"
         rb"|\x83[\x40-\x7e\x80-\x96])")
RUNS = re.compile(GLYPH + rb"{2,}")
SINGLES = re.compile(GLYPH + rb"+")
EXE_RANGES = ((0x10448, 0x12DC9), (0x87527, 0x91C84), (0xB71E8, 0xB7963))


def coverage(kind, source, fields):
    """Account for text-like runs independently of the pool lists."""
    mask = bytearray(len(source))
    previous = 0
    for f in fields:
        end = f.offset + f.size
        require(previous <= f.offset <= end <= len(source), f"{f.id}: overlapping or invalid slot")
        mask[f.offset:end] = b"\1"*f.size
        if kind == "SN":
            # The last relocation's 80xx low half can form a false SJIS
            # prefix with the next string. All words were validated against code.
            end += 1 + 4*len(f.refs)
            mask[f.offset+f.size:end] = b"\2"*(1 + 4*len(f.refs))
        previous = end

    if kind == "SLPS":
        # Conversion tables, FONTX2 range descriptors and space fill after
        # embedded NULs in two status names. Other singles are stat bytes.
        for lo, hi in ((0x88410, 0x885C4), (0xB3AD6, 0xB3AEE),
                       (0x8B5B5, 0x8B5B9), (0x8B5C9, 0x8B5CB),
                       (0x89B85, 0x89B87), (0x89B8B, 0x89B8D), (0x89B91, 0x89B93),
                       (0x89BEB, 0x89BEC), (0x900F7, 0x900F9), (0x903AA, 0x903AC)):
            mask[lo-0xF800:hi-0xF800] = b"\2"*(hi-lo)
        for lo, hi in EXE_RANGES:
            for m in SINGLES.finditer(source, lo-0xF800, hi-0xF800):
                require(0 not in mask[m.start():m.end()], f"SLPS: uncovered glyph at {m.start()+0x8000F800:#x}")
    for m in RUNS.finditer(source):
        require(0 not in mask[m.start():m.end()], f"{kind}: uncovered text run at {m.start():#x}")


def entry(table, source, f, language):
    raw = source[f.offset:f.offset+f.size]
    jp, used = table.decode(raw, length=len(raw))
    require(used == len(raw) and table.encode(jp) == raw, f"{f.id}: round trip failed")
    require(not re.search(r"\[[0-9A-F]{2}\]", jp), f"{f.id}: unknown bytes in {jp!r}")
    return {
        "id": f.id, "offset": f.offset, "size": f.size, "ptr": list(f.refs),
        "jp": jp, language: "", "max": f.fixed, "box": f.box,
        "status": "data" if f.data else "todo", "notes": f.data,
    }


def extract(tree, language):
    exe = (tree / "SLPS_003.46").read_bytes()
    battle = (tree / "BATTLE.B").read_bytes()
    sn = (tree / "A/SN.A").read_bytes()
    docs = {}
    for kind, source, groups in (
        ("SLPS", exe, [("SLPS", exe_fields(exe))]),
        ("BATTLE", battle, battle_fields(battle)),
        ("SN", sn, scenarios(exe, sn)),
    ):
        table = jp_table(scenario=kind == "SN")
        fields = []
        tokens = Counter()
        for name, group in groups:
            fields.extend(group)
            path = Path(kind) / f"{Path(str(name)).stem}.json"
            require(path not in docs, f"duplicate file {path}")
            rows = [entry(table, source, f, language) for f in group]
            docs[path] = rows
            for row in rows:
                tokens.update(re.findall(r"\{(\w+):", row["jp"]))
        coverage(kind, source, fields)
        totals = (len(fields), sum(f.size for f in fields), sum(len(f.refs) for f in fields),
                  sum(bool(f.data) for f in fields))
        require(totals == EXPECTED[kind], f"{kind}: unexpected counts {totals}")
        if kind == "SN":
            require(tokens == {"var": 396, "callback": 91}, f"unexpected scenario controls {tokens}")
        print(f"{kind}: {totals[0]} records ({totals[3]} data), {totals[1]} bytes, "
              f"{totals[2]} references, round trips and coverage OK")
    return docs


def verify(rows, expected, path, language):
    require(isinstance(rows, list) and len(rows) == len(expected), f"{path}: wrong record count")
    for row, original in zip(rows, expected):
        for key, value in original.items():
            require(isinstance(row, dict) and key in row, f"{path}: missing {key} for {original['id']}")
            if key in ("notes", language):
                require(isinstance(row[key], str), f"{original['id']}: invalid {key}")
            elif key == "status":
                require((row[key] == "data") == (value == "data"), f"{original['id']}: data flag changed")
            else:
                require(row[key] == value, f"{original['id']}: {key} differs from disc extraction")


def sync(docs, folder, check, force=False, language="en"):
    if check:
        files = {p.relative_to(folder) for p in folder.rglob("*.json")}
        require(files == docs.keys(), f"script files differ: {sorted(files ^ docs.keys())[:5]}")
    elif not force and any((folder / name).exists() for name in docs):
        raise ValueError("script exists, refusing to overwrite translations (use --check or explicit --force)")
    for name, expected in docs.items():
        path = folder / name
        if check:
            verify(json.loads(path.read_text(encoding="utf8")), expected, name, language)
        else:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(json.dumps(expected, indent=1, ensure_ascii=False) + "\n",
                            encoding="utf8", newline="\n")
    print(f"{'Verified' if check else 'Wrote'} {len(docs)} script files")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="check metadata and Japanese, preserving translations")
    mode.add_argument("--force", action="store_true", help="overwrite generated files including translations")
    parser.add_argument("--lang", default="en", help="target language field (default en)")
    args = parser.parse_args()
    if not re.fullmatch("[a-z]{2}", args.lang) or args.lang in {"id", "jp"}:
        parser.error("expected a two-letter target language code")
    check_rom.check()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            build.unpack(Path(tmp))
            docs = extract(Path(tmp) / "tree", args.lang)
        sync(docs, SCRIPT, args.check, args.force, args.lang)
    except (OSError, RuntimeError, ValueError) as exc:
        parser.exit(1, f"extract failed: {exc}\n")


if __name__ == "__main__":
    main()
