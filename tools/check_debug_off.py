"""Release gate: prove no debug/marker code is compiled into build/pal_en.bin and Track 1/2 split matches."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import check_phase7


def main():
    log_path = ROOT / "build/pal_en.writes.json"
    if not log_path.is_file():
        sys.exit("debug_off: missing build/pal_en.writes.json (not a final English build)")
    t1 = ROOT / "build/pal_en_track1.bin"
    combined = ROOT / "build/pal_en.bin"
    audio = build.TRACKS[1].read_bytes()
    if not t1.is_file() or combined.read_bytes() != t1.read_bytes() + audio:
        sys.exit("debug_off: build/pal_en_track1.bin + original Track 2 does not equal build/pal_en.bin")
    # Prove only the final English build's exact ranges and files changed (no debug hooks or marker text).
    with tempfile.TemporaryDirectory(dir=ROOT / "build") as tmp:
        before, after = Path(tmp) / "before", Path(tmp) / "after"
        before.mkdir()
        after.mkdir()
        build.unpack(before)
        build.run_tool(after, "dumpsxiso", "-x", "tree", "-s", "layout.xml", ROOT / "build/pal_en.cue")
        log = json.loads(log_path.read_text(encoding="utf-8"))
        check_phase7.compare(before / "tree", after / "tree", log)
    print("debug_off: ok (final English build verified; debug tools are external Lua scripts only)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError) as error:
        sys.exit(f"debug_off: FAILED: {error}")
