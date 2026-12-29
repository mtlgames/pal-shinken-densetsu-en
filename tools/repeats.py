"""Same Japanese, different English: python -X utf8 tools/repeats.py [--min 1] [--out work/tl/repeats.tsv]

Shop, inn, save and sign boxes return in dozens of scenes with only their variables' addresses changed, and different
translators worded them differently. Variables are masked by position, so a chosen wording fits every copy. Prints each
group: how many boxes, the Japanese, then each English with its count and ids. Not every difference is a mistake: the
same words from two speakers may need two voices.

    python -X utf8 tools/repeats.py --apply FILE     FILE: masked JP<TAB>English with {1} {2} for the variables, and
                                                     optionally <TAB>speaker; prints id<TAB>English rows for batches.py fix
"""
import argparse
import re
import sys
from collections import defaultdict

import batches

VAR = re.compile(r"\{var:[^}]*\}")


def mask(text):
    """Japanese with each variable replaced by its number, spacing and quotes levelled, and the variables in order."""
    order = []
    for code in VAR.findall(text):
        if code not in order:
            order.append(code)
    for n, code in enumerate(order, 1):
        text = text.replace(code, f"{{{n}}}")
    return text, order


def level(jp):
    return re.sub(r"[　 /「」]+", " ", mask(jp)[0]).strip()


def entries():
    for _, _, rows in batches.docs():
        for e in rows:
            if e.get("en") and e.get("box") != "name":
                yield e


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--min", type=int, default=1, help="shortest Japanese to list, in letters")
    parser.add_argument("--out")
    parser.add_argument("--apply")
    args = parser.parse_args()
    groups = defaultdict(list)
    for e in entries():
        groups[level(e["jp"])].append(e)
    if args.apply:
        with open(args.apply, encoding="utf-8") as f:
            wanted = [line.rstrip("\n").split("\t") for line in f if line.strip()]
        for jp, en, *who in wanted:
            found = groups.get(level(jp), [])
            if not found:
                sys.exit(f"no box says {jp}")
            for e in found:
                codes = mask(e["jp"])[1]
                line = re.sub(r"\{(\d)\}", lambda m: codes[int(m[1])-1], en)
                if (not who or who[0] in (e.get("speaker"), e.get("by"))) and line != e["en"]:
                    print(f"{e['id']}\t{line}")
        return 0
    lines = []
    for jp, rows in groups.items():
        by = defaultdict(list)
        for e in rows:
            codes = {c: f"{{{n}}}" for n, c in enumerate(mask(e["jp"])[1], 1)}
            by[VAR.sub(lambda m: codes.get(m[0], m[0]), e["en"])].append(e)
        if len(by) > 1 and len(jp) >= args.min:
            lines.append(f"{len(rows)}\t{jp}")
            lines += [f"\t{len(v)}\t{en}\t{' '.join(e['id'] + ('/' + e['speaker'] if e.get('speaker') else '') for e in v[:4])}"
                      for en, v in sorted(by.items(), key=lambda kv: -len(kv[1]))]
    text = "\n".join(lines) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    else:
        print(text, end="")
    print(f"{sum(not line.startswith(chr(9)) for line in lines)} groups differ", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
