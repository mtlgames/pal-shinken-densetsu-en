"""Independent codex reviews, several at a time (briefs: docs/reviewer-brief.md, docs/story-reviewer-brief.md).

    python -X utf8 tools/review.py batch b001 b002 ..   work/review/<batch>.txt (pairs) -> work/review/<batch>.md
    python -X utf8 tools/review.py story 01 02 ..       work/qa/story/chapters/<n>*.txt -> work/qa/story/reports/<name>.md
Options: --jobs N (default 6), --agent SPEC (default codex, docs/decisions.md D7), --redo (also those with a report).

A report counts only when it states an assessment, so a cut-off run is repeated by calling the same command again.
"""
import argparse
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "work/qa/story"
PROMPT = """You are a read-only reviewer in the repository {root}. Read {brief} and follow it exactly.
Input to review: {source}
Read every line of it, up to its last line "## END", then the reference files the brief names. Do not edit or create
files, do not run tests or git, do not start subagents. Your final message is the report in the brief's format, nothing else."""


def done(report):
    return report.exists() and "### Assessment" in report.read_text(encoding="utf-8", errors="replace")


def review(job, agent):
    source, report, brief = job
    start = time.time()
    prompt = PROMPT.format(root=ROOT.as_posix(), brief=brief, source=source.relative_to(ROOT).as_posix())
    report.parent.mkdir(parents=True, exist_ok=True)
    run = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL)/"scripts/review_agent.py"), agent, "--out", str(report)],
                         input=prompt, cwd=ROOT, encoding="utf-8", errors="replace", stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    ok = run.returncode == 0 and done(report)
    text = report.read_text(encoding="utf-8", errors="replace") if report.exists() else run.stdout[-600:]
    verdict = re.sub(r"\s+", " ", text.partition("### Assessment")[2]).strip()[:150] if ok else "NO REPORT: " + run.stdout[-300:]
    print(f"{source.stem}\t{time.time()-start:.0f}s\t{verdict}", flush=True)
    return ok


def suggestions(report):
    """[(id, severity, remark, English or None)] for every finding of a report."""
    out, level = [], ""
    for line in report.splitlines():
        if line.startswith("###"):
            level = line.strip("# ").split(" ")[0]
        found = re.match(r"[-*\s`]*([A-Z][A-Z0-9_]*(?::0x[0-9A-F]+|(?::\w+)+))`?(.*)", line)
        if found and level in ("Critical", "Important", "Minor"):
            en = re.search(r'suggested EN:\s*`?"(.*)"`?\s*$', found[2])
            out.append((found[1], level, found[2].split("suggested EN")[0], en and en[1].replace('\\"', '"')))
    return out


def fixes(kind, names):
    """Findings as work/tl/fix_<name>.tsv rows for batches.py fix, after printing old and new for the controller to read."""
    import batches
    known = batches.index()
    for name in names:
        folder = ROOT/"work/review" if kind == "batch" else STORY/"reports"
        for report in sorted(folder.glob(f"{name}*.md")):
            rows = []
            print(f"== {report.stem}" + ("" if done(report) else ": NOT FINISHED"))
            for key, level, remark, en in suggestions(report.read_text(encoding="utf-8")):
                if en is None or key not in known:
                    print(f"{level[0]} {key} BY HAND: {remark}")
                    continue
                print(f"{level[0]} {key} {known[key]['jp']}\n    {known[key].get('en')}\n    {en}")
                rows.append(f"{key}\t{en}\n")
            with open(ROOT/f"work/tl/fix_{report.stem}.tsv", "w", encoding="utf-8", newline="\n") as f:
                f.writelines(rows)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=["batch", "story"])
    parser.add_argument("names", nargs="+")
    parser.add_argument("--fixes", action="store_true", help="read finished reports, write their suggested lines as fix files")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--agent", default="codex")
    parser.add_argument("--redo", action="store_true")
    args = parser.parse_args()
    if args.fixes:
        return fixes(args.kind, args.names)
    jobs = []
    for name in args.names:
        if args.kind == "batch":
            found, folder, brief = [ROOT/f"work/review/{name}.txt"], ROOT/"work/review", "docs/reviewer-brief.md"
        else:
            found, folder, brief = sorted((STORY/"chapters").glob(f"{name}*.txt")), STORY/"reports", "docs/story-reviewer-brief.md"
        if not found or not found[0].exists():
            sys.exit(f"nothing to review for {name}")
        jobs += [(f, folder/f"{f.stem}.md", brief) for f in found if args.redo or not done(folder/f"{f.stem}.md")]
    with ThreadPoolExecutor(args.jobs) as pool:
        return 0 if all(list(pool.map(lambda job: review(job, args.agent), jobs))) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
