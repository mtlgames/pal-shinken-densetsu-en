"""The one-command check (the pre-commit hook runs it): dump hash, every test, and the script lint once tools/batches.py exists.

The steps don't depend on each other, so they run at the same time; output is printed per step, in order.
Exit 1 if any step fails. A clone without the dump skips the hash step; a wrong or partial dump still fails.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    steps = []
    if any((ROOT / "rom").glob("*.bin")):
        # The extraction check verifies the dump hash before unpacking.
        steps.append(["tools/extract.py", "--check"])
    else:
        print("no dump in rom/: hash check skipped")
    steps.append(["-m", "pytest", "-q", "tests"])
    if (ROOT / "tools/batches.py").exists():
        steps += [["tools/batches.py", "lint"], ["tools/units.py", "--check"]]
    if any((ROOT / "work/gfx/orig").glob("*.png")):  # the originals are not in git: tools/gfx.py export
        steps.append(["tools/gfx.py", "check"])
    running = [(" ".join(step), subprocess.Popen([sys.executable, "-X", "utf8", *step], cwd=ROOT, encoding="utf-8",
                                                 stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                                 stderr=subprocess.STDOUT)) for step in steps]
    failed = []
    for name, proc in running:
        out, _ = proc.communicate()
        print(f"== {name}\n{out}", end="", flush=True)
        if proc.returncode:
            failed.append(name)
    print("check: " + (f"FAILED ({'; '.join(failed)})" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
