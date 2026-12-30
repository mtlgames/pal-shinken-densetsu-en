"""Scenario translation units: whole dialogue boxes assembled from the SN string operands.

    python -X utf8 tools/units.py          create or refresh messages/*.json from the unpacked disc (keeps English)
    python -X utf8 tools/units.py --check  every translatable SN operand belongs to exactly one unit occurrence, and the
                                           units' Japanese matches script/SN (needs no disc)

A box is one run of consecutive PUSH-string operands (opcode 10), last operand first. Identical boxes across all scenes
share one unit, stored under the first scene in SCENES order. `refs` lists every occurrence as SCENE:first-last operand
index (first = top line). `pre` and `post` hold the control codes around the text; the build puts them back, wraps the
English to the box and spreads its lines over the operands, so translators see only the words.
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

from pal_text import ROOT, SECTOR, SN_TABLE, require

SN = ROOT / "script/SN"
OUT = ROOT / "messages"
ORDER = ROOT / "docs/scene_order.txt"
WAITS = re.compile(r"(?:\{(?:nl|wait|reset|page)\})*$")
CALLS = re.compile(r"^(?:\{callback:\w+\})*")
SKIP = {"internal ID", "developer note"}


def scenes():
    """{scene: [records]} in script/SN, with the record for each operand index."""
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(SN.glob("*.json"))}


def order(names, strict=False):
    """docs/scene_order.txt lists scenes (or prefixes ending in *) in story order; the rest follow by name. strict
    rejects a listed scene that isn't in names (some scenes hold no text, or only boxes stored under another scene)."""
    out = []
    if ORDER.exists():
        for line in ORDER.read_text(encoding="utf-8").splitlines():
            for word in line.partition("#")[0].split():
                hits = [n for n in names if n == word or word.endswith("*") and n.startswith(word[:-1])]
                require(hits or not strict, f"scene_order.txt: no scene {word}")
                out += [n for n in hits if n not in out]
    return out + [n for n in names if n not in out]


def symbol(member, count, wanted):
    """Index of a name in a scenario's symbol table (None: not there). Each scene numbers its symbols itself."""
    total, = struct.unpack_from(">I", member, 5)
    pos = 9 + 5*count
    for n in range(total):
        end = member.index(0, pos)
        if member[pos:end] == wanted:
            return n
        pos = end + 6


def runs(records, ops=None, operands=None, menuset=None):
    """(kind, [records, top line first], first operand index) per box; kind is choice or box."""
    at = {i: r for r in records for i in r["ptr"] if r["status"] != "data" or r["notes"] not in SKIP}
    todo = sorted((i for i in at), reverse=True)
    while todo:
        top = todo.pop(0)
        run = [top]
        while todo and todo[0] == run[-1] - 1:
            run.append(todo.pop(0))
        # An option is pushed on its own: string, integer, call MENUSET.
        choice = ops is not None and ops[top+1:top+3] == b"\x0f\x4a" and operands[top+2] == menuset
        if any(at[i]["status"] != "data" for i in run):
            yield "choice" if choice else "box", [at[i] for i in run], top


def split(kind, records):
    """pre, speaker, text lines, post from the raw operands."""
    raw = "".join(r["jp"] for r in records)
    pre = CALLS.match(raw)[0]
    raw = raw[len(pre):]
    post = WAITS.search(raw)[0]
    raw = raw[:len(raw)-len(post)]
    # One sound callback list sits between the last word and the wait.
    tail = re.search(r"(?:\{callback:\w+\})+$", raw)
    if tail:
        post, raw = tail[0] + post, raw[:tail.start()]
    lines = raw.split("{nl}")
    speaker = ""
    if kind == "box" and len(lines) > 1 and lines[1].startswith("「"):
        speaker, lines = lines[0], lines[1:]
        # A callback can also sit between the name and the speech.
    return pre, speaker, [line.strip("　") for line in lines], post


def build_units(archive=None, exe=None):
    docs = scenes()
    code = {}
    if archive is not None:
        for n in range(len(docs)):
            name, sector, size = struct.unpack_from("<16sII", exe, SN_TABLE + 24*n)
            name = name.partition(b"\0")[0].decode("ascii")[:-4]
            pos = sector*SECTOR
            count, = struct.unpack_from(">I", archive, pos+1)
            code[name] = (archive[pos+9:pos+9+count], struct.unpack_from(f"<{count}I", archive, pos+9+count),
                          symbol(archive[pos:pos+size], count, b"MENUSET"))
    units, seen = {}, {}
    for scene in order(list(docs)):
        found = sorted(runs(docs[scene], *code.get(scene, ())), key=lambda r: r[2])
        talking = ""
        for kind, records, top in found:
            pre, speaker, lines, post = split(kind, records)
            # {reset} keeps the same speech going in an empty window.
            by = speaker or talking
            talking = by if post.endswith("{reset}") else ""
            ref = f"{scene}:{top}-{top-len(records)+1}"
            key = (kind, "".join(r["jp"] for r in records))
            if key in seen:
                seen[key]["refs"].append(ref)
                continue
            box = kind
            if kind == "box":
                box = "speech" if speaker else "voice" if lines[0].startswith("「") else "text"
            unit = {"id": f"{scene}:{top}", "box": box, "speaker": speaker, "by": by, "jp": " / ".join(lines), "en": "",
                    "pre": pre, "post": post, "refs": [ref], "status": "todo"}
            seen[key] = unit
            units.setdefault(scene, []).append(unit)
    return units


def key_of(unit):
    return unit["pre"], unit["speaker"], unit["jp"], unit["post"], unit["box"]


def write():
    tree = ROOT / "work/disc/tree"
    units = build_units((tree/"A/SN.A").read_bytes(), (tree/"SLPS_003.46").read_bytes())
    old = {}
    for path in OUT.glob("*.json"):
        for u in json.loads(path.read_text(encoding="utf-8")):
            old[key_of(u)] = u
        path.unlink()
    by_id = {u["id"]: u for u in old.values()}  # a unit whose kind was corrected keeps its English
    OUT.mkdir(exist_ok=True)
    kept = 0
    for scene, rows in units.items():
        for u in rows:
            o = old.get(key_of(u)) or by_id.get(u["id"])
            if o and o["jp"] == u["jp"] and o["en"]:
                u["en"], u["status"] = o["en"], o["status"]
                kept += 1
        (OUT/f"{scene}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n",
                                         encoding="utf-8", newline="\n")
    names = {u["speaker"]: u["id"] for rows in reversed(list(units.values())) for u in reversed(rows) if u["speaker"]}
    english = {u["jp"]: u for u in old.values() if u["box"] == "name"}
    rows = [{"id": f"NAME:{name}", "box": "name", "speaker": "", "by": "", "jp": name,
             "en": english.get(name, {}).get("en", ""), "pre": "", "post": "", "refs": [],
             "status": "done" if english.get(name, {}).get("en") else "todo", "notes": f"first in {first}"}
            for name, first in sorted(names.items(), key=lambda kv: kv[0])]
    (OUT/"_speakers.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n",
                                      encoding="utf-8", newline="\n")
    kept += sum(bool(u["en"]) for u in rows)
    lost = sum(bool(u["en"]) for u in old.values()) - kept
    require(lost <= 0, f"{lost} translated units no longer exist (restore messages/ from git)")
    print(f"{sum(map(len, units.values()))} units in {len(units)} scenes, "
          f"{sum(len(u['refs']) for rows in units.values() for u in rows)} occurrences, {kept} translations kept")


def check():
    docs = scenes()
    at = {(s, i): r for s, rows in docs.items() for r in rows for i in r["ptr"]}
    left = {k for k, r in at.items() if r["status"] != "data"}
    ids = set()
    count = 0
    for path in sorted(OUT.glob("*.json")):
        for u in json.loads(path.read_text(encoding="utf-8")):
            require(u["id"] not in ids, f"{u['id']}: duplicate unit")
            ids.add(u["id"])
            count += 1
            for ref in u["refs"]:
                scene, span = ref.split(":")
                top, last = map(int, span.split("-"))
                records = [at[scene, i] for i in range(top, last-1, -1)]
                kind = "choice" if u["box"] == "choice" else "box"
                pre, speaker, lines, post = split(kind, records)
                require((pre, speaker, " / ".join(lines), post) == key_of(u)[:4], f"{ref}: differs from {u['id']}")
                for i in range(last, top+1):
                    left.discard((scene, i))
    require(not left, f"{len(left)} operands in no unit: {sorted(left)[:5]}")
    print(f"{count} units cover every scenario operand")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    try:
        check() if parser.parse_args().check else write()
    except ValueError as exc:
        sys.exit(f"units: {exc}")
