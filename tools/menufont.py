"""Proportional menu font: names, item lists, effects and choices. Letters are mostly four pixels wide.

The menu renderer (80039140) already takes its advance per glyph (tools/english.asm, sp+1C), so the final build draws
these letters flush left and advances by width(). Digits keep the six-pixel advance: the game lines numbers up by
column. Full names fit the original 72 px item column with it ("Vegetable Curry" is 68 px).

    python -X utf8 tools/menufont.py "Vegetable Curry"            width in pixels
    python -X utf8 tools/menufont.py --sheet work/qa/menufont.png  look at the glyphs
"""
import argparse
import sys

# One glyph per block, seven rows (nine with a descender), # = ink. Only glyphs that differ from latin.ART are here.
GLYPHS = """
A .##. #..# #..# #### #..# #..# #..#
B ###. #..# #..# ###. #..# #..# ###.
C .##. #..# #... #... #... #..# .##.
D ###. #..# #..# #..# #..# #..# ###.
E #### #... #... ###. #... #... ####
F #### #... #... ###. #... #... #...
G .### #... #... #.## #..# #..# .###
H #..# #..# #..# #### #..# #..# #..#
I ### .#. .#. .#. .#. .#. ###
J ..## ...# ...# ...# ...# #..# .##.
K #..# #..# #.#. ##.. #.#. #..# #..#
L #... #... #... #... #... #... ####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #..# ##.# ##.# #.## #.## #..# #..#
O .##. #..# #..# #..# #..# #..# .##.
P ###. #..# #..# ###. #... #... #...
Q .##. #..# #..# #..# #..# #.#. .#.#
R ###. #..# #..# ###. #.#. #..# #..#
S .### #... #... .##. ...# ...# ###.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #..# #..# #..# #..# #..# #..# .##.
V #...# #...# #...# #...# .#.#. .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# #.#.# .#.#.
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z #### ...# ..#. .#.. .#.. #... ####
a .... .... .##. ...# .### #..# .###
b #... #... ###. #..# #..# #..# ###.
c ... ... .## #.. #.. #.. .##
d ...# ...# .### #..# #..# #..# .###
e .... .... .##. #..# #### #... .###
f .## .#. ### .#. .#. .#. .#.
g .... .... .### #..# #..# #..# .### ...# .##.
h #... #... ###. #..# #..# #..# #..#
i # . # # # # #
j .# .. .# .# .# .# .# .# #.
k #... #... #..# #.#. ##.. #.#. #..#
l # # # # # # #
m ..... ..... ####. #.#.# #.#.# #.#.# #.#.#
n .... .... ###. #..# #..# #..# #..#
o .... .... .##. #..# #..# #..# .##.
p .... .... ###. #..# #..# #..# ###. #... #...
q .... .... .### #..# #..# #..# .### ...# ...#
r ... ... #.# ##. #.. #.. #..
s ... ... .## #.. .#. ..# ##.
t .#. .#. ### .#. .#. .#. .##
u .... .... #..# #..# #..# #..# .###
v ..... ..... #...# #...# .#.#. .#.#. ..#..
w ..... ..... #.#.# #.#.# #.#.# #.#.# .#.#.
x ... ... #.# #.# .#. #.# #.#
y .... .... #..# #..# #..# #..# .### ...# .##.
z .... .... #### ..#. .#.. #... ####
! # # # # # . #
' # # . . . . .
( .# #. #. #. #. #. .#
) #. .# .# .# .# .# #.
, .. .. .. .. .. .# .# #.
- ... ... ... ### ... ... ...
. . . . . . . #
/ ..# ..# .#. .#. .#. #.. #..
: . . # . . # .
; .. .. .# .. .. .# #.
? .##. #..# ...# ..#. .#.. .... .#..
" #.# #.# ... ... ... ... ...
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
& .##.. #..#. #.#.. .#... #.#.# #..#. .##.#
"""
SPACE = 3
DIGIT = 6


def glyphs():
    table = {}
    for line in GLYPHS.strip().splitlines():
        char, *rows = line.split(" ")
        if len({len(r) for r in rows}) != 1 or not 7 <= len(rows) <= 9 or len(rows[0]) > 5:
            raise ValueError(f"bad glyph {char!r}")
        table[char] = rows
    return table


TABLE = glyphs()


def width(text):
    """Pixels the menu advances over text. Anything not redrawn keeps the fixed six-pixel cell."""
    return sum(SPACE if c == " " else len(TABLE[c][0]) + 1 if c in TABLE else DIGIT for c in text)


def sheet(path, lines=None):
    from PIL import Image
    lines = lines or ["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "!'(),-./:;?\"+&",
                      "Vegetable Curry  Smoked Salmon", "Quizzical jumping foxes, hazy work!"]
    image = Image.new("L", (max(map(width, lines))+8, 14*len(lines)+4), 255)
    for n, line in enumerate(lines):
        x = 4
        for c in line:
            for y, row in enumerate(TABLE.get(c, ())):
                for dx, ink in enumerate(row):
                    if ink == "#":
                        image.putpixel((x+dx, 14*n+3+y), 0)
            x += width(c)
    image.resize((image.width*4, image.height*4), Image.Resampling.NEAREST).save(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("text", nargs="*")
    parser.add_argument("--sheet")
    args = parser.parse_args()
    if args.sheet:
        sheet(args.sheet, args.text)
    for t in args.text:
        print(width(t), t)
    sys.exit(0)
