"""Phase 6 gate: python -X utf8 tools/check_phase6.py  ->  exit 0 when the translation is complete and reviewed.

- every Japanese line has English that passes every rule (batches.py lint), and the units cover every scenario operand
- every graphics row is redrawn and changes only what it may (gfx.py check)
- every batch has a codex review, and one with Critical or Important findings is marked fixed in work/review/verdicts.tsv
- every chapter has a current story-pass verdict (qa_gate.py)
The review files are in work/, which is not in git: on another machine only the first two parts can pass.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "work/review"
STEPS = [["tools/batches.py", "lint"], ["tools/units.py", "--check"], ["tools/gfx.py", "check"],
         ["tools/batches.py", "chapters", "--out", "work/qa/story/current"],
         ["tools/skill.py", "qa_gate.py", "check", "work/qa/story/manifest.tsv", "work/qa/story/verdicts"]]


def serious(report):
    """Lines under the Critical and Important headings."""
    part = re.split(r"#### Minor|### Assessment", report)[0]
    part = part.partition("#### Critical")[2]
    return [line for line in part.splitlines() if re.match(r"\W*[A-Z]+[A-Z0-9_]*:\S+", line)]


def reviews():
    verdicts = {}
    path = REVIEW/"verdicts.tsv"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            name, verdict, *_ = line.split("\t")
            verdicts[name] = verdict
    out = []
    names = sorted(p.stem for p in (ROOT/"work/tl").glob("b[0-9][0-9][0-9].tsv"))
    for name in names:
        report = REVIEW/f"{name}.md"
        text = report.read_text(encoding="utf-8", errors="replace") if report.exists() else ""
        if "### Assessment" not in text:
            out.append(f"{name}: no review")
        elif serious(text) and verdicts.get(name) != "fixed":
            out.append(f"{name}: {len(serious(text))} Critical or Important findings not marked fixed")
    return out if names else ["no batches in work/tl"]


def stale():
    """Chapters whose text changed after the story pass read them."""
    folder = ROOT/"work/qa/story"
    return [f"{p.name}: text changed since its story pass" for p in sorted((folder/"current").glob("*.txt"))
            if not (folder/"chapters"/p.name).exists() or (folder/"chapters"/p.name).read_bytes() != p.read_bytes()]


def main():
    running = [(" ".join(s), subprocess.Popen([sys.executable, "-X", "utf8", *s], cwd=ROOT, encoding="utf-8", errors="replace",
                                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT))
               for s in STEPS]
    failed = []
    for name, process in running:
        out = process.communicate()[0]
        print(f"== {name}\n" + "\n".join(out.splitlines()[-15:]), flush=True)
        if process.returncode:
            failed.append(name)
    for name, found in (("reviews", reviews()), ("story text", stale())):
        print(f"== {name}\n" + ("\n".join(found) or "ok"), flush=True)
        if found:
            failed.append(name)
    print("phase 6: " + (f"FAILED ({'; '.join(failed)})" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
