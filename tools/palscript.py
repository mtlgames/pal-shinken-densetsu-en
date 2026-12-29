"""Game rules for tools/batches.py: which files hold English, how it is laid out, and how glossary terms match kana text.

English lives in messages/*.json (scenario boxes, see tools/units.py), script/SLPS/SLPS.json and script/BATTLE/*.json.
script/SN keeps the original operands only: its `en` stays empty.
"""
import re
from pathlib import Path

import fit
import menufont
import units
from markers import group

ROOT = Path(__file__).resolve().parents[1]
PARTICLES = "はがをにのもとへでやよねだって"
# {nl} is ours to place. Runs of these start a new empty window.
JP_CHAR = re.compile(r"[぀-ヿ一-鿿]")


def files():
    """Scenario boxes in story order, then the battle and executable text."""
    scenes = {p.stem: p for p in (ROOT/"messages").glob("*.json")}
    names = units.order(sorted(set(scenes) - {"_speakers"}), strict=False)
    return ([scenes[n] for n in ["_speakers", *names] if n in scenes]
            + sorted((ROOT/"script/BATTLE").glob("*.json")) + [ROOT/"script/SLPS/SLPS.json"])


class Box:
    """Adapter for markers.group(), which reads extractor fields."""
    def __init__(self, entry):
        self.id, self.box, self.refs = entry["id"], entry["box"], entry.get("ptr", ())


def group_name(entry):
    if "refs" in entry:  # a messages/ unit
        return entry["box"]
    if entry["box"] == "enemy":
        return "enemy"
    return group(Box(entry))


def capacity(entry):
    """Bytes the string may take, or None when the build can move it (pointer table, rebuilt pools)."""
    if "refs" in entry or entry["id"].startswith("BATTLE") and entry["box"] != "enemy":
        return None
    if entry.get("max"):
        ending = 2 if entry["max"] > 4 and entry["box"] in ("spell", "element", "party-long", "party-short") else 0
        return entry["max"] - ending
    if entry["box"] == "item":
        return 16
    if entry.get("ptr"):
        return None
    return entry["size"] + (-(entry["size"]+1)) % 4


def label(entry):
    name = group_name(entry)
    size = f"{fit.PIXELS[name]}px" if name in fit.PIXELS else f"{fit.COLS}x{rows(entry)}"
    if name in ("insert", "target", "enemy", "location", "name", "config-key"):
        size = f"{columns(entry)}x1"
    cap = capacity(entry)
    return size + (f" {cap} bytes" if cap else "")


def columns(entry):
    return {"insert": 10, "target": 16, "enemy": 16, "location": 16, "config-key": 8, "card-prompt": 40,
            "card-title": 38, "card-format": 26}.get(group_name(entry), fit.COLS)


def rows(entry):
    if entry["box"] == "speech":
        return 3
    name = group_name(entry)
    if name in ("insert", "target", "enemy", "location", "name", "config-key", "config-help", "card-title"):
        return 1
    return 3 if name == "card-prompt" else fit.ROWS


def encoded(text):
    """Bytes in the build: one per ASCII character, control codes as stored."""
    sizes = {"nl": 1, "wait": 1, "reset": 1, "page": 1, "heart": 1, "callback": 3, "var": 5}
    text = re.sub(r"\{([a-z]+)[^}]*\}", lambda m: "x"*sizes.get(m[1], 1 if m[1].startswith("color") else 2), text)
    return len(text)


def problems(entry, en):
    out = []
    name = group_name(entry)
    if name in fit.PIXELS:
        wide = max(menufont.width(fit.CODE.sub("", line)) for line in en.split("{nl}"))
        if wide > fit.PIXELS[name]:
            out.append(f"{wide} px, over the {fit.PIXELS[name]} px field")
    else:
        for page in fit.pages(en):
            lines = fit.wrap(page, columns(entry))
            if len(lines) > rows(entry):
                out.append(f"{len(lines)} lines, box holds {rows(entry)}: {lines}")
            if (longest := max(map(fit.size, lines))) > columns(entry):
                out.append(f"{longest} cells, over the {columns(entry)} limit")
    cap = capacity(entry)
    if cap and encoded(en) > cap:
        out.append(f"{encoded(en)} bytes, over the {cap} bytes it can use")
    return out


def has_term(jp, term):
    """The script is all kana, split into phrases by spaces. A term must start a phrase or follow another kind of kana,
    and end at a phrase end, a particle, another kind of kana, or (from four letters) anywhere."""
    if term not in jp:
        return False
    for m in re.finditer(re.escape(term), jp):
        before, after = jp[m.start()-1:m.start()], jp[m.end():m.end()+1]
        if before and JP_CHAR.match(before) and kana(before) == kana(term[0]):
            continue
        if not after or not JP_CHAR.match(after) or kana(after) != kana(term[-1]):
            return True
        if kana(term[-1]) == "hiragana" and (len(term) >= 5 or after in PARTICLES and len(term) >= 3):
            return True
    return False


def kana(char):
    # A long vowel mark after hiragana belongs to it only in cries, which no term ends with.
    return "hiragana" if "぀" <= char <= "ゟ" else "katakana" if "゠" <= char <= "ヿ" else "kanji"
