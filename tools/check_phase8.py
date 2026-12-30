"""Phase 8 gate: python -X utf8 tools/check_phase8.py  ->  exit 0 when the English disc passed its QA in the emulator.

- the disc builds (so the checks below are about the text and code as they are now) and boots to a picture (emu.py --smoke)
- every contact sheet of the tours (tools/tour.py: boxes, messages, screens, play, maps) has a visual-QA verdict made on
  this very disc, and docs/polish.md is ticked (qa_gate.py)
- the tours showed every translated string, apart from those docs/text_unshown.tsv gives a reason for (textcover.py)
- every translated line was read as it stands now (review.py status)
- the text the original centres is centred: every enemy's name plate and the User? / Target? plates
The tours, sheets and verdicts are in work/, which is not in git: on another machine run the tours first.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT/"work/qa/run/en"
PY = [sys.executable, "-X", "utf8"]
BUILD = ["tools/build.py"]
STEPS = {
    "smoke": ["tools/skill.py", "emu.py", "build/pal_en.cue", "--out", "work/qa/smoke", "--route", "tools/routes/boot.txt",
              "--smoke"],
    "verdicts": ["tools/skill.py", "qa_gate.py", "check", "work/qa/manifest.tsv", "work/qa/verdicts", "--polish",
                 "docs/polish.md"],
    "text shown": ["tools/skill.py", "textcover.py", "work/qa/cover", "build/strings.tsv", "--waive",
                   "docs/text_unshown.tsv"],
    "text read": ["tools/review.py", "status"],
    # Inside of the plate over the four faces: "User?" when a member acts, "Target?" when one receives.
    "User? centred": ["tools/skill.py", "inkbox.py", "work/qa/run/en/screen_battle_letters/s006.png", "239,133,34,14",
                      "--ink", "255,255,255"],
}
WHITE, TOP, BOTTOM = 200, 22, 37  # an enemy's plate: a white frame between these rows
OFF = 2  # pixels the two margins may differ


def run(step):
    return subprocess.run(PY+step, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")


def plate(image):
    """(left, right margin) of the name in the plate over the enemy, None when the shot has no whole plate."""
    pixels = image.convert("RGB").load()
    frame = [x for x in range(image.width)
             if all(min(pixels[x, y]) >= WHITE for y in (TOP, BOTTOM))]
    if not frame or frame[-1]-frame[0]+1 != len(frame) or frame[0] == 0 or frame[-1] == image.width-1:
        return None
    left, right = frame[0]+1, frame[-1]-1
    # The plate is translucent: only the letters are bright, the scene behind it is not.
    ink = [x for x in range(left, right+1) if any(min(pixels[x, y]) >= WHITE for y in range(TOP+1, BOTTOM))]
    return (ink[0]-left, right-ink[-1]) if ink else None


def plates():
    shots = sorted(RUNS.glob("screen_names_*/s*.png"))
    margins = {p: plate(Image.open(p)) for p in shots}
    off = [f"{p.parent.name}/{p.name}: margins {m}" for p, m in margins.items() if m and abs(m[0]-m[1]) > OFF]
    seen = sum(m is not None for m in margins.values())
    if seen < 150:
        off.append(f"only {seen} name plates found in {len(shots)} shots")
    return off, f"{seen} enemy name plates centred"


def main():
    built = run(BUILD)
    if built.returncode:
        print(built.stdout[-2000:]+built.stderr[-2000:])
        return 1
    failed = False
    with ThreadPoolExecutor() as pool:
        results = dict(zip(STEPS, pool.map(run, STEPS.values())))
    for name, result in results.items():
        failed |= bool(result.returncode)
        lines = (result.stdout+result.stderr).strip().splitlines()
        print(f"{'FAIL' if result.returncode else 'ok  '} {name}")
        print("\n".join("     "+line for line in lines[-20 if result.returncode else -1:]))
    off, summary = plates()
    print("\n".join(["FAIL enemy plates", *off]) if off else f"ok   {summary}")
    if failed or off:
        return 1
    print("phase 8: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
