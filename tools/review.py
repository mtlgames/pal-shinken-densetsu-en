"""Independent codex reviews, several at a time (briefs: docs/reviewer-brief.md, docs/story-reviewer-brief.md).

    python -X utf8 tools/review.py story [01 02 ..]     every chapter, read in story order: refreshes work/qa/story/chapters and
                                                        the manifest, reviews the chapters whose text no report has read,
                                                        and writes the verdicts
    python -X utf8 tools/review.py tables               the text in no chapter (names, items, menus, battle messages):
                                                        every line no report has read as it stands (label, names by
                                                        scene, Japanese, English) goes into a new
                                                        work/review/tNN.txt (pairs) and is reviewed
    python -X utf8 tools/review.py batch b001 ..        work/review/<batch>.txt (batches.py pairs) -> <batch>.md
    python -X utf8 tools/review.py fixes NAME ..        findings of those reports (01, t03, b012) that still apply; their
                                                        suggested lines go to work/tl/fix_<report>.tsv
    python -X utf8 tools/review.py status               exit 0 when every translated line was read as it stands now and
                                                        every finding is settled (tools/check_phase6.py runs this)
Options: --jobs N (default 6), --agent SPEC (default codex, docs/decisions.md D7), --redo (also those with a report).

A report counts only when it states an assessment and its .input file holds the hash of the text it read: an edit makes
the report void, so a verdict never covers text the reviewer did not see. A finding is settled when its line has changed
since (and was read again) or docs/polish.md lists it: a Critical or Important one only by a ticked line with "waived:".
"""
import argparse
import hashlib
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import batches
from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / "work/review"
STORY = ROOT / "work/qa/story"
POLISH = ROOT / "docs/polish.md"
TABLE_SIZE = 130
PROMPT = """You are a read-only reviewer in the repository {root}. Read {brief} and follow it exactly.
Input to review: {source}
Read every line of it, up to its last line "## END", then the reference files the brief names. Do not edit or create
files, do not run tests or git, do not start subagents. Your final message is the report in the brief's format, nothing else."""


def digest(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()


def text_of(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def stamp(report):
    return report.with_name(report.name + ".input")


def done(report, source):
    """The report is finished and its reviewer read source as it is now."""
    return source.exists() and "### Assessment" in text_of(report) and text_of(stamp(report)).split()[:1] == [digest(source)]


def review(job, agent):
    source, report, brief = job
    start = time.time()
    before = digest(source)
    prompt = PROMPT.format(root=ROOT.as_posix(), brief=brief, source=source.relative_to(ROOT).as_posix())
    report.parent.mkdir(parents=True, exist_ok=True)
    stamp(report).unlink(missing_ok=True)
    run = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL)/"scripts/review_agent.py"), agent, "--out", str(report)],
                         input=prompt, cwd=ROOT, encoding="utf-8", errors="replace", stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    if run.returncode == 0 and digest(source) == before:
        stamp(report).write_text(f"{before}  {source.relative_to(ROOT).as_posix()}\n", encoding="utf-8", newline="\n")
    ok = done(report, source)
    verdict = re.sub(r"\s+", " ", text_of(report).partition("### Assessment")[2]).strip()[:150]
    print(f"{source.stem}\t{time.time()-start:.0f}s\t{verdict if ok else 'NO REPORT: ' + run.stdout[-300:]}", flush=True)
    return ok


def run_jobs(jobs, args):
    with ThreadPoolExecutor(args.jobs) as pool:
        return all(list(pool.map(lambda job: review(job, args.agent), jobs)))


def findings(report, known):
    """[(id or None, severity, remark, English or None)] for every finding of a report's text."""
    out, level = [], ""
    for line in report.splitlines():
        if line.startswith("###"):
            level = line.strip("# ").split(" ")[0]
            continue
        item = re.sub(r"^[-*\s`]*(?:\d+\.\s+)?`?", "", line).strip()
        if level not in ("Critical", "Important", "Minor") or not item or re.fullmatch(r"(?i)\(?none\W*", item):
            continue
        key = item.partition(" - ")[0].strip("`* ")
        key = key if key in known else (re.match(r"[A-Z][A-Z0-9_]*(?::\w+)+", item) or [""])[0]
        en = re.search(r'suggested EN:\s*`?"(.*)"`?\s*$', item)
        out.append((key if key in known else None, level, item.partition("suggested EN")[0], en and en[1].replace('\\"', '"')))
    return out


def polish():
    """{id: ticked with a waiver} for the lines of docs/polish.md: `- [x] ID - finding - waived: reason`."""
    out = {}
    for line in text_of(POLISH).splitlines():
        if m := re.match(r"- \[([ x])\] (.+?) - (.*)", line):
            out[m[2].strip("`")] = out.get(m[2].strip("`")) or m[1] == "x" and "waived:" in m[3]
    return out


def unsettled(report, known, filed, unchanged=lambda key: True):
    """Findings of a report that still apply to the script and that docs/polish.md does not settle."""
    out = []
    for key, level, remark, _ in findings(report, known):
        name = key or remark.partition(" - ")[0].strip("`* ")  # a remark without a known id is filed under its first words
        if (key is None or unchanged(key)) and not (filed.get(name) or level == "Minor" and name in filed):
            out.append(f"{level} {name}")
    return out


# ---- story pass ----
def chapters():
    return [(f, STORY/"reports"/f"{f.stem}.md") for f in sorted((STORY/"chapters").glob("*.txt"))]


def refresh_story():
    """Chapter files, manifest and verdicts from the script as it is now."""
    if batches.chapters(ROOT/"docs/synopsis.md", STORY/"chapters"):
        return False
    subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL)/"scripts/qa_gate.py"), "init", str(STORY/"manifest.tsv"),
                    str(STORY/"chapters"), "--glob", "*.txt"], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    return True


def verdicts():
    """One verdict file per chapter from the report that read its present text; none for the others."""
    known, filed = batches.index(), polish()
    (STORY/"verdicts").mkdir(parents=True, exist_ok=True)
    for path in (STORY/"verdicts").glob("*.tsv"):
        path.unlink()
    for source, report in chapters():
        if not done(report, source):
            continue
        text = text_of(report)
        said = re.sub(r"\s+", " ", text.partition("### Assessment")[2]).strip("`* ")
        serious = [f for f in findings(text, known) if f[1] != "Minor"]
        waived = [key for key, *_ in serious if filed.get(key)]
        ok = len(waived) == len(serious) and (serious or said.lower().startswith("ok"))
        note = f"waived in docs/polish.md: {' '.join(waived)}. " if waived else ""
        (STORY/"verdicts"/f"{source.stem}.tsv").write_text(f"{source.stem}\t{'ok' if ok else 'issue'}\t{note}{said}\n",
                                                           encoding="utf-8", newline="\n")


# ---- text outside the chapters ----
def table_ids(known):
    told = {batches.entry_key(e) for _, entries in batches.story(ROOT/"docs/synopsis.md") for e in entries}
    return [k for k, e in known.items() if e.get("en") and k not in told]


def seen(source):
    """Every reviewed entry of a pairs file as the reviewer read it: id, label (kind, limit, scene names), Japanese,
    English. The .hashes file beside it holds the English only; it serves `batches.py fix --since`, not this check."""
    rows = text_of(source).splitlines()
    return {f"{row}\n{en}" for row, en in zip(rows, rows[1:]) if row.startswith(">> ")}


def shown_now(entry):
    return batches.pair_text(entry, entry.get("en") or "")


def tables():
    return [(f, f.with_suffix(".md")) for f in sorted(REVIEW.glob("t[0-9][0-9].txt"))]


def unread(known):
    """Table lines that no finished review has read as they stand now."""
    read = set().union(*(seen(source) for source, report in tables() if done(report, source)))
    return [k for k in table_ids(known) if shown_now(known[k]) not in read]


def write_tables(known):
    for source, report in tables():  # a cut-off round is written again, not kept beside the new one
        if not done(report, source):
            source.unlink()
    ids = unread(known)
    n = max((int(f.stem[1:]) for f, _ in tables()), default=0)
    for i in range(0, len(ids), TABLE_SIZE):
        n += 1
        batches.write_pairs(set(ids[i:i+TABLE_SIZE]), {}, REVIEW/f"t{n:02d}.txt")


def status():
    known, filed = batches.index(), polish()
    told = {line[3:].split(" | ")[0] for f, _ in chapters() for line in text_of(f).splitlines() if line.startswith(">> ")}
    listed = set(table_ids(known))
    out = [f"{k}: in no chapter and no table" for k, e in known.items() if e.get("en") and k not in told | listed]
    if batches.chapters(ROOT/"docs/synopsis.md", STORY/"current"):
        out.append("chapters: not every line has one")
    for path in sorted((STORY/"current").glob("*.txt")):
        if text_of(path) != text_of(STORY/"chapters"/path.name):
            out.append(f"{path.stem}: text changed since its story pass (run: tools/review.py story)")
    for source, report in chapters():
        if not done(report, source):
            out.append(f"{source.stem}: its text was not read since the last change")
        else:
            out += [f"{source.stem}: {f}" for f in unsettled(text_of(report), known, filed)]
    out += [f"{k}: not read since the last change" for k in unread(known)]
    for source, report in tables():
        if done(report, source):
            shown = seen(source)
            out += [f"{source.stem}: {f}" for f in unsettled(
                text_of(report), known, filed, lambda key: shown_now(known[key]) in shown)]
    print("\n".join(out[:60]))
    print(f"{len(told)} lines in {len(chapters())} chapters, {len(listed)} in tables, {len(out)} open")
    return 1 if out else 0


def fixes(names):
    """Findings as work/tl/fix_<name>.tsv rows for batches.py fix, after printing old and new for the controller to read."""
    known, filed = batches.index(), polish()
    for name in names:
        for report in sorted([*REVIEW.glob(f"{name}*.md"), *(STORY/"reports").glob(f"{name}*.md")]):
            rows = []
            print(f"== {report.stem}")
            for key, level, remark, en in findings(text_of(report), known):
                if key in filed:
                    continue
                if en is None or key is None:
                    print(f"{level[0]} BY HAND: {remark}")
                    continue
                if en == known[key].get("en"):
                    continue
                print(f"{level[0]} {remark}\n    JP  {known[key]['jp']}\n    NOW {known[key].get('en')}\n    NEW {en}")
                rows.append(f"{key}\t{en}\n")
            with open(ROOT/f"work/tl/fix_{report.stem}.tsv", "w", encoding="utf-8", newline="\n") as f:
                f.writelines(rows)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=["story", "tables", "batch", "fixes", "status"])
    parser.add_argument("names", nargs="*")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--agent", default="codex")
    parser.add_argument("--redo", action="store_true")
    args = parser.parse_args()
    if args.kind == "status":
        return status()
    if args.kind == "fixes":
        return fixes(args.names)
    if args.kind == "story":
        if not refresh_story():
            return 1
        found = [(f, r) for f, r in chapters() if not args.names or f.name.startswith(tuple(args.names))]
        brief = "docs/story-reviewer-brief.md"
    else:
        if args.kind == "tables":
            write_tables(batches.index())
        found = tables() if args.kind == "tables" else [(REVIEW/f"{n}.txt", REVIEW/f"{n}.md") for n in args.names]
        brief = "docs/reviewer-brief.md"
    if missing := [f.name for f, _ in found if not f.exists()]:
        sys.exit(f"nothing to review: {missing}")
    ok = run_jobs([(f, r, brief) for f, r in found if args.redo or not done(r, f)], args)
    if args.kind == "story":
        verdicts()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
