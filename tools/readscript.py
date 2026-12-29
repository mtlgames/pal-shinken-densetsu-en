"""Print the scenario as plain reading text, in story order: python -X utf8 tools/readscript.py 'EV_0*' KMS01 [--en] [--out FILE]

One line per box, `id speaker: text`. Continuation boxes have no speaker. A scene lists only boxes not already shown by an
earlier scene (identical boxes share one unit), and the other scenes that reuse its boxes.
"""
import argparse
import fnmatch
import json
import sys

from units import OUT, order


def text(patterns, english=False):
    files = {p.stem: p for p in OUT.glob("*.json") if not p.stem.startswith("_")}
    lines = []
    for scene in order(sorted(files)):
        if not any(fnmatch.fnmatch(scene, p) or scene.startswith(p) for p in patterns):
            continue
        rows = json.loads(files[scene].read_text(encoding="utf-8"))
        also = sorted({r.split(":")[0] for u in rows for r in u["refs"]} - {scene})
        lines.append(f"# {scene}" + (f" (shares boxes with {' '.join(also[:12])})" if also else ""))
        for u in rows:
            words = u["en"] if english else u["jp"].replace(" / ", " ").replace("　", " ")
            who = f"{u['speaker']}: " if u["speaker"] else "  "
            lines.append(f"{u['id'].split(':')[1]} {who}{words}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("patterns", nargs="+")
    parser.add_argument("--en", action="store_true")
    parser.add_argument("--out")
    args = parser.parse_args()
    result = text(args.patterns, args.en)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(result)
        print(f"{len(result)} characters to {args.out}")
    else:
        print(result, end="")
