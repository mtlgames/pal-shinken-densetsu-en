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
    speaker = insert.speaker_names()
    boxes = {}
    for path in sorted((ROOT/"messages").glob("*.json")):
        for unit in json.loads(path.read_text(encoding="utf-8")):
            if unit["box"] in ("speech", "text", "voice") and "{var" not in unit["en"]:
                # A box shown in several scenes may be labelled differently in each: the id takes the first
                # scene's label, every other label gets its own row, "<id>@<scene>".
                labels = {}
                for ref in unit["refs"]:
                    scene, span = ref.split(":")
                    top, last = map(int, span.split("-"))
                    name = speaker(scene, unit["speaker"])
                    labels.setdefault("".join(insert.operands(unit, name, top-last+1)), scene)
                for n, (text, scene) in enumerate(labels.items()):
                    boxes[f"{unit['id']}@{scene}" if n else unit["id"]] = text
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
