"""Phase 2 done-when verification: save fixtures, scene_states.py regen (+ --sav-cases), and string viewer.

`python -X utf8 tools/debug/check_phase2.py`: no shell substitution, runnable by any harness.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS

DEFAULT_ROM = "rom/Pal - Shinken Densetsu (Japan).cue"
SAV_ROUTE = "1200 -;6 start;300 -;6 start;300 -;6 start;450 -;6 circle;260 -;6 circle;90 -;6 circle;450 -"
SAV_FLAG = "800B7E34=08"


def run_step(label: str, cmd: list[str]) -> int:
    print(f"== {label}", flush=True)
    r = subprocess.run(cmd, cwd=ROOT, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        print(f"FAILED: {label} (exit {r.returncode})", file=sys.stderr)
    return r.returncode


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--rom", default=DEFAULT_ROM)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--resume", action="store_true")
    a = ap.parse_args(argv)

    py = [sys.executable, "-X", "utf8"]
    # 1. Regenerate edited save fixtures (generates work/saves/base.mcd in-game if absent)
    rc = run_step("save fixtures", [*py, "tools/debug/save.py", "make-fixtures", "--rom", a.rom])
    if rc:
        return rc

    # 2. Prove every scene in tools/debug/scenes.tsv from a cold boot + boot-check all edited saves
    regen_cmd = [
        *py, str(Path(SCRIPTS) / "scene_states.py"), "regen", "tools/debug/scenes.tsv",
        "--rom", a.rom, "--warp", "tools/debug/warp.lua", "--out", "work/states",
        "--jobs", str(a.jobs),
        "--sav-cases", "work/saves/fuj_*.mcd",
        "--sav-route", SAV_ROUTE,
        "--sav-flag", SAV_FLAG,
    ]
    if a.resume:
        regen_cmd.append("--resume")
    rc = run_step("scene_states.py regen", regen_cmd)
    if rc:
        return rc

    # 3. Prove the string viewer renders arbitrary IDs from SLPS, BATTLE.B, and A/SN.A in the game's own box
    sv_cmd = [
        *py, "tools/debug/view_strings.py", "--rom", a.rom, "--out", "work/qa/sv_check",
        "--id", "SLPS:0x80010E20", "--id", "BATTLE:0:0", "--id", "SN:KMS01_01.BIN:2",
        "--sheet",
    ]
    rc = run_step("string viewer", sv_cmd)
    if rc:
        return rc

    print("phase 2 check: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
