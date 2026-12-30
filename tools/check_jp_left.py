"""Release gate: scan every unpacked program and script file of build/pal_en.cue with jp_left.py."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
from skill import SCRIPTS

PY = [sys.executable, "-X", "utf8"]
TARGETS = [
    ("SLPS_003.46", ["--known", str(ROOT / "docs/jp_kept.txt")]),
    ("BATTLE.B", []),
    ("A/SN.A", []),
    ("MOVIE.EXE", []),
]


def main():
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as tmp:
        orig, built = Path(tmp) / "orig", Path(tmp) / "built"
        orig.mkdir()
        built.mkdir()
        build.unpack(orig)
        build.run_tool(built, "dumpsxiso", "-x", "tree", "-s", "layout.xml", ROOT / "build/pal_en.cue")
        failed = []
        for rel, extra in TARGETS:
            cmd = PY + [str(Path(SCRIPTS) / "jp_left.py"), str(built / "tree" / rel),
                        "--orig", str(orig / "tree" / rel), "--sjis", *extra]
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
            line = (r.stdout + r.stderr).strip().splitlines()
            print(f"{'FAIL' if r.returncode else 'ok  '} {rel}: {line[-1] if line else ''}")
            if r.returncode:
                print("\n".join("     " + l for l in line[:20]))
                failed.append(rel)
        if failed:
            return 1
    print("jp_left: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
