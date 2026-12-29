"""Build, cold boot and measure the English marker disc."""
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image

import build
import latin
import markers
from pal_text import ROOT, require

OUT = Path("work/qa/marker")
ROM = "build/pal_en.cue"
SCENES = ("attract_demo menu_config menu_save menu_items menu_status menu_equip "
          "shop_stall battle_cmd battle_items travel").split()
CARD = OUT/"test.mcd"


def run(*args):
    subprocess.run([sys.executable, "-X", "utf8", *args], check=True, stdin=subprocess.DEVNULL)


def warp(scene):
    extra = []
    frames = "2600"
    if scene != "travel":
        line = next(l for l in Path("tools/debug/scenes.tsv").read_text("utf8").splitlines()
                    if l.startswith(scene+"\t"))
        _, condition, frames = line.split("\t")
        addr, val = condition.split("=")
        extra.extend(["--var", f"SCENE_FLAG=0x{addr}", "--var", f"SCENE_VAL=0x{val}"])
    if scene == "menu_save":
        extra.extend(["--sav", CARD])
    frames = {"attract_demo": "1940", "menu_save": "2800", "battle_cmd": "3250"}.get(scene, frames)
    warp_path = (ROOT/"tools/debug/warp.lua").as_posix()
    run("tools/skill.py", "emu.py", ROM, "--out", OUT/scene, "--script", "tools/debug/measure.lua",
        "--var", f"SCENE='{scene}'", "--var", f"WARP_PATH={warp_path!r}", "--var", "STRESS=1",
        "--debugger", "--frames", frames, *extra)
    log = (OUT/scene/"log.txt").read_text("utf8")
    proof = "TEXT 80039140 281e0" if scene == "travel" else f"SCENE_OK {scene} "
    require(proof in log and f"final frame {frames}" in log, f"{scene}: missing RAM proof")
    require(re.search(r"TEXT .*\[[A-Z0-9]+\]", log), f"{scene}: missing text IDs")
    if scene == "battle_cmd":
        require("2f298" in log and "[AP]" in log and "[CR]" in log, "battle expansion failed")
    if scene in ("menu_config", "menu_save"):
        require("STRESS " in log, f"{scene}: stress field missed")
    if scene == "travel":
        require("STRESS 103" in log, "menu atlas test missed")
        ascii_text = "".join(map(chr, range(32, 127)))
        check_ink(OUT/scene/"atlas.png", [ascii_text[i:i+20] for i in range(0, 95, 20)], 24, 32)


def export(records):
    expected = {r["id"] for p in Path("script").rglob("*.json")
                for r in json.loads(p.read_text("utf8")) if r["status"] != "data"}
    require(len(records) == len(expected) and expected == {f.id for f, *_ in records},
            "marker set differs from extracted non-data IDs")
    widths = markers.limits()
    used = set()
    with (OUT/"text.tsv").open("w", encoding="utf8") as tsv, (OUT/"ids.tsv").open("w", encoding="utf8") as ids:
        for f, jp, en, data in records:
            group = markers.group(f)
            used.add(group)
            original = markers.drawn(jp)
            visible = markers.drawn(en).rstrip("　")
            for line in visible.splitlines():
                cells = sum(1 if c.isascii() else 2 for c in line)
                require(cells <= widths[group], f"{f.id}: {cells} > {widths[group]} ({group})")
            print(f.id, group, original.replace("\n", r"\n"), visible.replace("\n", r"\n"),
                  sep="\t", file=tsv)
            print(f.id, group, en, data.hex(), sep="\t", file=ids)
    require(used == widths.keys(), f"unused groups: {widths.keys()-used}")


def viewer():
    glyphs = "".join(map(chr, range(32, 127))) + "  MW il W"
    lines = [glyphs[i:i+36] for i in range(0, len(glyphs), 36)]
    torture = "\n".join(lines+["W"*36])
    page = "\n".join(markers.sample(f"P{i}", 36) for i in range(4))
    payload = torture + "\x07\x0c" + page + "\x07\x0c" + "[end] Odd"
    require(len(payload) < 511, "decoded dialogue overflow")
    path = OUT/"viewer.tsv"
    path.write_text("ascii\t"+payload.encode().hex()+"\n", encoding="utf8")
    run("tools/debug/view_strings.py", "--rom", ROM, "--tsv", path, "--out", OUT/"view", "--sheet")
    log = (OUT/"view/log.txt").read_text("utf8")
    require("SV_DONE strings=1 pages=3/3" in log, "glyph viewer did not complete")
    check_ink(OUT/"view/sv_0001_ascii_p1.png", torture.splitlines(), 36, 160)


def check_ink(path, lines, left, top):
    # Compare the foreground, including empty columns, at the expected
    # origin of every glyph. This catches a one-pixel drift after a space.
    with Image.open(path) as shot:
        for row, line in enumerate(lines):
            for col, ch in enumerate(line):
                for y, mask in enumerate(latin.rows(ord(ch))):
                    for x in range(6):
                        point = left+6*col+x, top+14*row+y
                        ink = min(shot.getpixel(point)[:3]) > 220
                        require(ink == bool(mask & (128 >> x)), f"glyph {ch!r} mismatch at {point}")


def check():
    OUT.mkdir(parents=True, exist_ok=True)
    export(build.build(marker=True))
    run("tools/skill.py", "emu.py", ROM, "--out", OUT/"smoke", "--route", "tools/routes/boot.txt", "--smoke")
    run("tools/debug/save.py", "make-base", "--rom", ROM, "--out", CARD)
    title = CARD.read_bytes()[8196:8260].split(b"\0", 1)[0].decode("cp932")
    require(title.startswith("ＰＡＬ") and "/L" in title, f"bad card title {title!r}")
    viewer()
    for scene in SCENES:
        warp(scene)
    run("tools/skill.py", "boxes.py", OUT/"text.tsv", "docs/boxes.tsv")


if __name__ == "__main__":
    if sys.argv[1:]:
        for scene in sys.argv[1:]:
            warp(scene)
    else:
        check()
