"""The bytes the build gives a dialogue box, for the string viewer.

    python -X utf8 tools/debug/built_boxes.py OUT.tsv [UNIT_ID ..]   these boxes; none: the widest and fullest ones
    python -X utf8 tools/debug/view_strings.py --rom build/pal_en.cue --tsv OUT.tsv --out work/qa/built --sheet
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fit
import insert
from pal_text import ROOT, jp_table


def main(out, *wanted):
    table = jp_table(True)
    speakers = {u["jp"]: u["en"] for u in insert.load("messages/_speakers.json")}
    boxes = {}
    for path in sorted((ROOT/"messages").glob("*.json")):
        for unit in json.loads(path.read_text(encoding="utf-8")):
            if unit["box"] in ("speech", "text", "voice") and "{var" not in unit["en"]:
                top, last = map(int, unit["refs"][0].split(":")[1].split("-"))
                name = unit["speaker"] and speakers[unit["speaker"]]
                boxes[unit["id"]] = "".join(insert.operands(unit, name, top-last+1))
    if not wanted:
        def lines(text):
            return [fit.size(line) for line in re.split(r"\{(?:nl|wait|reset|page)\}", text) if line]
        full = [i for i, t in boxes.items() if 36 in lines(t)]
        tall = sorted(boxes, key=lambda i: (len(lines(boxes[i])), sum(lines(boxes[i]))), reverse=True)
        wanted = full[:6] + tall[:4]
        print(f"{len(full)} boxes have a line of exactly 36 cells")
    Path(out).write_text("".join(f"{i}\t{insert.encode(table, boxes[i]).hex()}\n" for i in wanted), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
