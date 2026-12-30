"""How English is laid out in Pal's boxes. tools/batches.py checks with it and the build must insert with it.

A dialogue window is 36 cells x 4 rows (docs/boxes.tsv). A speaker's name takes the first row. English is stored as
running text; wrap() breaks it. {nl} forces a break. Menu groups are drawn with tools/menufont.py and measured in pixels.
"""
import re

import menufont

COLS = 36
ROWS = 4
CODE = re.compile(r"\{[^}]*\}")
# Longest expansion of each macro, in cells: the longest names and numbers the game can substitute.
# A number is up to seven full-width digits (800314C0, 80031C40), two cells each.
SIZES = {"target": 18, "actor": 18, "item": 16, "status": 10, "element": 7, "spell": 10, "number": 14, "heart": 2}
VAR = 10
# The longest party name the game copies in front of a suffix string (80048e00, 80048fc0, 8003054c).
NAME = 10
# The window decodes one load into 512 halfwords, terminator included (english.asm drops the cut at 255).
LOAD = 512


def loaded(value, text):
    """Most halfwords a string can decode to: a byte makes one at most, plus what the game substitutes into it."""
    macros = [name for name in re.findall(r"\{([a-z]+)[^}]*\}", text) if name == "var" or name in SIZES]
    return len(value) + sum(VAR if name == "var" else SIZES[name] for name in macros) + 16*text.count("%s")
# Pixels for the menu renderer: item column before the quantity, effect rows, status fields, one-line choices.
PIXELS = {"item": 72, "effect": 100, "party": 64, "equipment": 65, "choice": 132}
CURIO = 264  # pixels of one of the two rows in the panel under the curios, also in the menu font


def size(word):
    """Cells one unbroken word can take on screen."""
    total = 0
    for part in re.split(r"(\{[^}]*\}|L?%s)", word):
        if part.endswith("%s"):
            total += 3 if part[0] == "L" else 16  # a level (L99); a name
        elif part.startswith("{"):
            name = part[1:-1].partition(":")[0]
            total += VAR if name == "var" else SIZES.get(name, 0)
        else:
            total += len(part)
    return total


def wrap(text, cols=COLS, lead=0, size=size, space=1):
    """Fewest lines, then the most even ones, so no line ends up holding a lone word.

    lead: cells the game has already written on the first row, before this text.
    size, space: how wide a word and the blank between words are (cells, or pixels in a menu).
    """
    if lead:
        first, *rest = wrap("\x01"*lead + text, cols)
        return [first[lead:], *rest]
    out = []
    for block in text.split("{nl}"):
        words = block.split(" ")
        n = len(words)
        widths = [size(w) for w in words]
        best = [None]*n + [(0, 0, n)]
        for i in range(n-1, -1, -1):
            used = -space
            for j in range(i, n):
                used += widths[j] + space
                if used > cols and j > i:
                    break
                lines, cost, _ = best[j+1]
                slack = max(cols-used, 0)
                option = (lines+1, cost + (slack*slack if j+1 < n else slack*slack//4), j+1)
                if best[i] is None or option < best[i]:
                    best[i] = option
        i = 0
        while i < n:
            j = best[i][2]
            out.append(" ".join(words[i:j]))
            i = j
    return out


def pages(text):
    """Text between button waits and window resets: each part starts on an empty window."""
    return [p for p in re.split(r"(?:\{(?:wait|reset|page)\})+", text) if p.strip()]
