"""Draw the English graphics: python -X utf8 tools/gfx_draw.py [NAME ..]  (run tools/gfx.py export first)

Each function takes the original indexed picture and redraws its Japanese in place, in the original palette. Output:
gfx/en/<name>.png, plus gfx/rects.tsv (the areas each redraw may change; tools/gfx.py check holds the pictures to them)
and gfx/words.tsv. Letters are tools/menufont.py's, scaled by whole pixels, except the company card, the fang tablet and
the emblem (Liberation Sans Bold, fonts/).

Icon words: a command, item tab, god, element or dog skill was one 16x16 kanji. The English is a 32x8 word. Words are
packed into the area their kanji filled, in the same texture page and palette, so the build only has to change each
sprite's u, v, w, h and shift it by -8, +4. gfx/words.tsv maps every old cell to its new one.
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import fit
import menufont

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT / "work/gfx/orig"
EN = ROOT / "gfx/en"
FONT = ROOT / "fonts/LiberationSans-Bold.ttf"
# The menu font keeps the game's own digits, so these are extra.
EXTRA = """
0 .##. #..# #..# #..# #..# #..# .##.
1 .#. ##. .#. .#. .#. .#. ###
2 .##. #..# ...# ..#. .#.. #... ####
3 ###. ...# ...# .##. ...# ...# ###.
4 #..# #..# #..# #### ...# ...# ...#
5 #### #... ###. ...# ...# #..# .##.
6 .##. #... #... ###. #..# #..# .##.
7 #### ...# ..#. ..#. .#.. .#.. .#..
8 .##. #..# #..# .##. #..# #..# .##.
9 .##. #..# #..# .### ...# ...# .##.
"""
# Words on the diamond plates: neighbouring plates overlap, so only the 24 px between a plate's dots show.
SLIM = """
A .#. #.# #.# ### #.# #.# #.#
B ##. #.# #.# ##. #.# #.# ##.
C .## #.. #.. #.. #.. #.. .##
D ##. #.# #.# #.# #.# #.# ##.
E ### #.. #.. ##. #.. #.. ###
F ### #.. #.. ##. #.. #.. #..
G .## #.. #.. #.# #.# #.# .##
H #.# #.# #.# ### #.# #.# #.#
I # # # # # # #
K #.# #.# #.# ##. #.# #.# #.#
L #.. #.. #.. #.. #.. #.. ###
M #.# ### ### #.# #.# #.# #.#
N ##. #.# #.# #.# #.# #.# #.#
O .#. #.# #.# #.# #.# #.# .#.
P ##. #.# #.# ##. #.. #.. #..
R ##. #.# #.# ##. #.# #.# #.#
S .## #.. #.. .#. ..# ..# ##.
T ### .#. .#. .#. .#. .#. .#.
U #.# #.# #.# #.# #.# #.# ###
V #.# #.# #.# #.# #.# #.# .#.
W #.# #.# #.# #.# ### ### #.#
Y #.# #.# #.# .#. .#. .#. .#.
Z ### ..# ..# .#. #.. #.. ###
: . . # . . # .
"""
SMALL = """
A .#. #.# ### #.# #.#
B ##. #.# ##. #.# ##.
C .## #.. #.. #.. .##
D ##. #.# #.# #.# ##.
E ### #.. ##. #.. ###
F ### #.. ##. #.. #..
G .## #.. #.# #.# .##
H #.# #.# ### #.# #.#
I # # # # #
K #.# #.# ##. #.# #.#
L #.. #.. #.. #.. ###
M #.# ### ### #.# #.#
N ##. #.# #.# #.# #.#
O ### #.# #.# #.# ###
Q ### #.# #.# ### ..#
R ##. #.# ##. #.# #.#
S .## #.. .#. ..# ##.
T ### .#. .#. .#. .#.
U #.# #.# #.# #.# ###
W #.# #.# ### ### #.#
Y #.# #.# .#. .#. .#.
Z ### ..# .#. #.. ###
0 ### #.# #.# #.# ###
1 # # # # #
"""
PLANE = """
......#......
......##.....
#......##....
##.....###...
############.
##.....###...
#......##....
......##.....
......#......
"""


def table(art):
    return {line[0]: line[2:].split() for line in art.strip().splitlines()}


BIG = {**menufont.TABLE, **table(EXTRA)}
BADGE = {**BIG, "T": "### .#. .#. .#. .#. .#. .#.".split()}  # ATTACK with its usual T's fills a badge to the edge
FACES = {"big": BIG, "badge": BADGE, "slim": table(SLIM), "small": table(SMALL)}
RECTS = {}
WORDS = []


def span(text, sx=1, bold=0, gap=1, face="big"):
    """Drawn width without the trailing gap."""
    return sum(menufont.SPACE*sx if c == " " else len(FACES[face][c][0])*sx + bold + gap for c in text) - gap


def write(im, x, y, text, ink, sx=1, sy=1, bold=0, gap=1, face="big", edge=None):
    """edge: palette index of a one-pixel outline."""
    inside = set()
    for c in text:
        if c == " ":
            x += menufont.SPACE*sx
            continue
        rows = FACES[face][c]
        for j, row in enumerate(rows):
            for i, on in enumerate(row):
                if on == "#":
                    inside |= {(x+i*sx+a, y+j*sy+b) for a in range(sx+bold) for b in range(sy)}
        x += len(rows[0])*sx + bold + gap
    if edge is not None:
        for a, b in {(a+i, b+j) for a, b in inside for i in (-1, 0, 1) for j in (-1, 0, 1)} - inside:
            im.putpixel((a, b), edge)
    for p in inside:
        im.putpixel(p, ink)


def centre(im, box, text, ink, **kw):
    """Centre one line in a box, by its cap height."""
    x, y, w, h = box
    size = span(text, **{k: v for k, v in kw.items() if k in ("sx", "bold", "gap", "face")})
    high = len(FACES[kw.get("face", "big")][text[0]]) * kw.get("sy", 1)
    if size > w or high > h:
        raise ValueError(f"{text!r}: {size}x{high} px in a {w}x{h} px area")
    write(im, x + (w-size)//2, y + (h-high)//2, text, ink, **kw)


def flat(im, box, column):
    """Blank a box whose background changes only from row to row: copy one clean column across it."""
    x, y, w, h = box
    for j in range(y, y+h):
        im.paste(im.getpixel((column, j)), (x, j, x+w, j+1))


def fill(im, box, index):
    x, y, w, h = box
    im.paste(index, (x, y, x+w, y+h))


def colour(im, index):
    return im.getpalette()[3*index:3*index+3]


def used(im, box):
    x, y, w, h = box
    return Counter(im.crop((x, y, x+w, y+h)).tobytes())


def tone(im, box):
    """The commonest visible colour in a box."""
    return next(i for i, _ in used(im, box).most_common() if i)


def nearest(im, rgb, among):
    return min(among, key=lambda i: sum((a-b)**2 for a, b in zip(colour(im, i), rgb)))


def letters(size, text, points, at=None):
    """Antialiased mask of a line in Liberation Sans Bold, centred unless a position is given."""
    layer = Image.new("L", size, 0)
    font = ImageFont.truetype(FONT, points)
    a, b, c, d = font.getbbox(text)
    x, y = at or ((size[0]-(c-a))//2 - a, (size[1]-(d-b))//2 - b)
    ImageDraw.Draw(layer).text((x, y), text, 255, font)
    return layer


def stamp(im, box, mask, ink):
    """Put a mask on the picture in one flat colour."""
    x, y, w, h = box
    for j in range(h):
        for i in range(w):
            if mask.getpixel((i, j)) > 110:
                im.putpixel((x+i, y+j), ink)


# ---- title and logos ----
def title(im, box, red, dark):
    """The subtitle under PAL, red with a dark edge."""
    x, y, w, h = box
    centre(im, (x, y, w, 11), "Legend of the", red, edge=dark)
    centre(im, (x, y+11, w, 11), "Divine Dog", red, edge=dark)


def atlas(im, name):
    box = (82, 162, 92, 24)
    fill(im, box, 0)
    title(im, box, 10 if name == "opn_shadow" else 58, 2)
    RECTS[name] = [box]
    for y in (192, 224):
        for x, word, face in ((0, "BATTLE", "big"), (48, "KAMISHIMA", "small")):  # the home town
            plate = (x+6, y+4, 34, 18)
            dark = min(set(used(im, plate)) - {0}, key=lambda i: sum(colour(im, i)))
            flat(im, plate, x+5)
            centre(im, plate, word, dark, sy=2, face=face)
            RECTS[name].append(plate)


def opn_banner(im, name):
    """The banner lies on a full parchment picture: cover it with clean parchment from lower down."""
    box = (80, 98, 96, 26)
    x, y, w, h = box
    seen = set(used(im, box))
    red, dark = nearest(im, (0xe6, 0x39, 0x5a), seen), nearest(im, (8, 8, 8), seen)
    im.paste(im.crop((x, y+40, x+w, y+40+h)), (x, y))
    title(im, (x+2, y+2, w-4, 22), red, dark)
    RECTS[name] = [box]


def logo_toei(im, name):
    """The triangle is the company's mark and stays. The two company lines become their English names."""
    box = (66, 85, 186, 52)
    fill(im, box, 14)
    layer = Image.new("L", im.size, 0)
    for y, text in ((88, "TOEI VIDEO CO., LTD."), (112, "TOEI TOKYO STUDIOS")):
        layer.paste(255, None, letters(im.size, text, 17, (68, y)))
    low, high = colour(im, 14), colour(im, 15)
    for y in range(box[1], box[1]+box[3]):
        for x in range(box[0], box[0]+box[2]):
            if v := layer.getpixel((x, y)):
                im.putpixel((x, y), nearest(im, [a+(b-a)*v/255 for a, b in zip(low, high)], range(1, 16)))
    RECTS[name] = [box]


# ---- save screen ----
def save(im, name):
    where = (160, 33, 48, 13)
    fill(im, where, 0)
    write(im, 160, 35, "Location:", 202)
    RECTS[name] = [where]
    for x, y, word in ((0, 63, "FILE 1"), (96, 63, "FILE 2"), (96, 87, "FILE 3")):
        plate = (x+7, y+5, 30, 13)
        flat(im, plate, x+6)
        centre(im, plate, word, 209)
        RECTS[name].append(plate)


# ---- the page for whoever finds every item ----
PRIZE = """Congratulations!!
You have succeeded in collecting every item.
In recognition, and with our respect, we will send you a present.
The present keyword is:
"Break the chains! Bare your fangs!"
Cut the entry coupon off the label and paste it on a postcard. Write the present keyword, your address, \
postal code, name, age and phone number, add a 50-yen stamp, and send it to:
>PAL Present Desk
>Digital Soft Development Dept.
>Tohokushinsha Co., Ltd.
>Motoakasaka Bldg., 1-7-10 Motoakasaka,
>Minato-ku, Tokyo 107
Please note that presents are limited to the first 1,000 people."""


def prize(im, name):
    """A page of black letters on paper that repeats every 32 pixels. Its heading is English already."""
    x, y, w, h = box = (33, 25, 222, 192)
    im.paste(Image.new("P", (w, h)), (x, y))
    for j in range(y, y+h):
        for i in range(x, x+w):
            im.putpixel((i, j), im.getpixel((32 + i % 32, 224 + j % 32)))
    at = y + 3
    for paragraph in PRIZE.split("\n"):
        inset = 24 if paragraph[0] == ">" else 0
        for line in fit.wrap(paragraph.lstrip(">"), w-8-inset, size=span, space=menufont.SPACE+2):
            write(im, x+4+inset, at, line, 14)
            at += 11
    if at > y + h:
        raise ValueError(f"{name}: {at-y-h} rows too many")
    RECTS[name] = [box]


# ---- weighing minigame ----
def mg04(im, name):
    """Twelve 16-pixel cells: 0 to 9, ten, and the unit (kan)."""
    row = (0, 192, 192, 16)
    fill(im, row, 0)
    for n, word in enumerate([*"0123456789", "10", "kan"]):
        centre(im, (16*n, 195, 16, 11), word, 1, bold=len(word) == 1)
    RECTS[name] = [row]


# ---- menu atlases ----
def cells(im, name, words, area, width=32, face="slim"):
    """words: (old u, old v, text). Clears the kanji and packs the words into area, row by row."""
    ax, ay, aw, ah = area
    inks = [tone(im, (u, v, 16, 16)) for u, v, _ in words]
    for u, v, _ in words:
        fill(im, (u, v, 16, 16), 0)
        RECTS[name].append((u, v, 16, 16))
    if set(used(im, area)) - {0}:
        raise ValueError(f"{name}: {area} is not empty")
    RECTS[name].append(area)
    for n, ((u, v, text), ink) in enumerate(zip(words, inks)):
        x, y = ax + n % (aw//width)*width, ay + n//(aw//width)*8
        if y + 8 > ay + ah:
            raise ValueError(f"{name}: no room for {text}")
        centre(im, (x, y, width, 7), text, ink, face=face)
        WORDS.append((name, u, v, text, x, y, width, 8))


LABELS = [(96, 144, 48, "Name"), (96, 160, 48, "Element"), (144, 160, 32, "Equip"), (144, 224, 48, "Experience"),
          (192, 144, 64, "Scroll Magic"), (192, 160, 64, "Special Magic")]
STATS = {"menu1": ("Defense", "Attack", "Dexterity", "Speed"), "menu2": ("Attack", "Defense", "Speed", "Dexterity")}


def menu(im, name):
    RECTS[name] = []
    for u, v, w, text in LABELS + [(96, 176+16*n, 48, t) for n, t in enumerate(STATS[name])]:
        box = (u, v, w, 16)
        ink = tone(im, box)
        fill(im, box, 0)
        if u+2+span(text) > u+w:
            raise ValueError(f"{name}: {text} is too wide")
        write(im, u+2, v+4, text, ink)
        RECTS[name].append(box)
    if name == "menu2":
        for y, text in ((48, "Target?"), (64, "User?")):  # which member receives it, which one acts
            box = (170, y+2, 36, 12)
            fill(im, box, 9)
            centre(im, box, text, 5)
            RECTS[name].append(box)
    cells(im, name, [(48+16*n, 0, t) for n, t in enumerate(
        ("TALK", "MAGIC", "SEARCH", "ITEMS", "FIGHT", "ESCAPE", "GUARD", "COOK", "YES", "NO"))], (48, 0, 160, 16))
    cells(im, name, [(48+16*n, 40, t) for n, t in enumerate(
        ("ATTACK", "DEFEND", "HEAL", "CURIOS", "FOOD", "STATUS"))], (48, 40, 96, 16), face="big")
    cells(im, name, [(96, 64, "DONE"), (112, 64, "NONE")], (96, 64, 32, 16), face="big")
    cells(im, name, [(16*n, 224, t) for n, t in enumerate(
        ("ONI", "TASUKE", "HAYATE", "MEGAMI", "USHIRO", "KUMO"))], (0, 224, 96, 16))
    cells(im, name, [(16*n, 240, t) for n, t in enumerate(
        ("LIGHT", "FIRE", "ICE", "METAL", "THUNDER", "EARTH"))], (0, 240, 96, 16))
    cells(im, name, [(176, 160+16*n, t) for n, t in enumerate(("BARK", "TAIL", "BITE", "SNIFF"))], (176, 176, 32, 32))
    if name == "menu2":
        cells(im, name, [(192, 224, "ALL")], (192, 224, 16, 8), width=16, face="big")


def badges(im, name):
    """Target and kind badges: white plates with dark letters, in the font atlas's last kana row, which English retires."""
    area = (0, 96, 256, 12)
    fill(im, area, 0)
    RECTS[name] = [area]
    u = 0
    # Who an item works on comes in a pair (ENEMY ALL) that has to fit before the shop's money panel: narrow plates.
    for n, (text, width) in enumerate((("ATTACK", 32), ("DEFEND", 32), ("HEAL", 32), ("ENEMY", 24), ("ALLY", 24),
                                       ("ALL", 16), ("ONE", 16), ("FOOD", 32))):
        old = (96, 128+16*n, 16, 16)
        plate = (u, 97, width, 10)
        fill(im, old, 0)
        fill(im, plate, 1)
        for x in (u, u+width-1):
            for y in (97, 106):
                im.putpixel((x, y), 0)
        centre(im, plate, text, 0, face="badge" if width == 32 else "small")
        RECTS[name].append(old)
        WORDS.append((name, *old[:2], text, u, 96, width, 12))
        u += width


# ---- event pictures ----
def tablet(im, name):
    """The fang tablet: smooth the carved kanji away and carve FANG, lit from the upper left like the rest."""
    x, y, w, h = box = (103, 44, 52, 42)
    rgb = im.convert("RGB")
    seen = sorted(set(used(im, (12, 8, 232, 112))))
    # Light changes slowly over the slab: mix the two sides of the box, and take the grain from bare stone beside it.
    grain = rgb.crop((186, y, 186+w, y+h))
    soft = grain.resize((4, 3), Image.Resampling.BOX).resize((w, h), Image.Resampling.BICUBIC)
    mask = letters((w, h), "FANG", 18)

    def at(i, j):
        return mask.getpixel((i, j)) if 0 <= i < w and 0 <= j < h else 0

    def side(column, j):
        near = [rgb.getpixel((column, y+k)) for k in range(max(0, j-4), min(h, j+5))]
        return [sum(c)/len(near) for c in zip(*near)]

    out = {}
    for j in range(h):
        left, right = side(x-1, j), side(x+w, j)
        for i in range(w):
            t = i/(w-1)
            cut = (at(i, j) - at(i+1, j+1))*.2 - (at(i, j) - at(i-1, j-1))*.2
            out[i, j] = [(1-t)*a + t*b + g - s + cut for a, b, g, s in
                         zip(left, right, grain.getpixel((i, j)), soft.getpixel((i, j)))]
    for (i, j), value in out.items():
        im.putpixel((x+i, y+j), nearest(im, value, seen))
    RECTS[name] = [box]
    if name == "e095":
        mark = (0, 224, 48, 32)
        ink = tone(im, mark)
        fill(im, mark, 0)
        stamp(im, mark, letters(mark[2:], "FANG", 16), ink)
        RECTS[name].append(mark)


def e051(im, name):
    """A white brush emblem (emptiness), twice."""
    RECTS[name] = []
    for box in ((160, 128, 32, 32), (32, 160, 32, 32)):
        fill(im, box, 0)
        stamp(im, box, letters(box[2:], "VOID", 12), 5)
        RECTS[name].append(box)


# ---- town signs ----
def sign(im, name, box, text, ink, paper=None, **kw):
    if paper is not None:
        fill(im, box, paper)
        RECTS.setdefault(name, []).append(box)
    centre(im, box, text, ink, **kw)


def cloth(im, name, box):
    """Wipe the brush strokes off a hanging banner with its own two light tones."""
    x, y, w, h = box
    for j in range(y, y+h):
        for i in range(x, x+w):
            if im.getpixel((i, j)) not in (13, 14, 15):
                im.putpixel((i, j), 13 if j < y+h//3 else 15 if (i+j) % 3 == 0 else 14)
    RECTS.setdefault(name, []).append(box)


def wipe(im, name, box, ink, rim=()):
    """Take the letters (these palette indexes) off a board with a grain: refill them from the clean pixels of their row,
    rim colours left out."""
    x, y, w, h = box
    clean = []
    for j in range(y, y+h):
        row = [im.getpixel((i, j)) for i in range(x, x+w)]
        clean = [v for v in row if v not in ink and v not in rim] or clean
        for i, v in enumerate(row):
            if v in ink:
                im.putpixel((x+i, j), clean[(7*i + 3*j) % len(clean)])
    RECTS.setdefault(name, []).append(box)


def stack(im, box, lines, ink, gaps=(), **kw):
    """One short line above the other, down a tall banner. gaps: lines with a wider space before them."""
    x, y, w, h = box
    high = 5 + 1
    top = y + (h - high*len(lines) + 1 - 2*len(gaps))//2
    for n, line in enumerate(lines):
        top += 2*(n in gaps)
        centre(im, (x, top, w, 5), line, ink, face="small", **kw)
        top += high


def kamishima_store(im, name, x, y):
    box = (x+6, y+8, 52, 11)
    fill(im, (x+6, y+8, 52, 1), 10)
    fill(im, (x+6, y+9, 52, 10), 11)
    write(im, x+6, y+10, "KAMISHIMA", 6, face="slim")
    write(im, x+39, y+10, "STORE", 6, face="slim")
    RECTS.setdefault(name, []).append(box)


def round_inn(im, name, x, y):
    box = (x, y, 17, 17)
    wipe(im, name, box, {7, 11})
    centre(im, box, "INN", 7, sy=2, edge=11)


def rice(im, name, x, y):
    sign(im, name, (x, y, 16, 13), "RICE", 15, 11, face="small", sy=2)


def town(im, name):
    sign(im, name, (73, 73, 23, 11), "TANAKA", 3, 13, face="small")
    sign(im, name, (193, 105, 21, 13), "CLINIC", 9, 13, face="small")
    tub = (66, 236, 20, 11)
    for n, shade in enumerate((11, 12, 12, 13, 14, 15, 15, 15, 15, 15, 15)):
        fill(im, (tub[0], tub[1]+n, tub[2], 1), shade)
    RECTS[name].append(tub)
    sign(im, name, tub, "WATER", 3, face="small")
    cloth(im, name, (225, 79, 14, 38))
    for n, c in enumerate("SAFETY"):
        centre(im, (225, 80+6*n, 14, 5), c, 10, sx=2, face="small")
    cloth(im, name, (241, 78, 14, 42))
    for n, line in enumerate(("DO", "ONE", "KIND", "ACT", "A", "DAY")):
        centre(im, (241, 79+7*n, 14, 5), line, 10, face="small")
    # Sale notices on the stalls: the two kanji of "cheap sale", one on each stall and both on a tall board.
    for box in ((40, 80, 16, 14), (8, 128, 16, 11), (168, 162, 16, 25)):
        wipe(im, name, box, {2, 3, 12, 13})
        centre(im, box, "SALE", 2, face="slim", sy=2 if box[3] > 14 else 1)
    kamishima_store(im, name, 0, 160)
    station = (197, 156, 53, 22)
    wipe(im, name, station, {7, 8, 9})
    centre(im, (197, 156, 54, 14), "KAMISHIMA", 7, sy=2)
    centre(im, (197, 172, 54, 5), "STATION", 7, face="small")
    round_inn(im, name, 136, 230)


def bento(im, name):
    sign(im, name, (36, 205, 26, 17), "POKA", 2, 12, bold=1)      # Pokapoka Bento: the map repeats this tile
    sign(im, name, (193, 238, 28, 15), "BENTO", 2, 12)


def market(im, name):
    sign(im, name, (129, 143, 30, 8), "ANTIQUES", 11, 5, face="small")
    rice(im, name, 136, 234)


def hospital(im, name):
    sign(im, name, (67, 46, 58, 8), "WAJIN", 7, 12, bold=1)
    sign(im, name, (67, 54, 58, 8), "HOSPITAL", 7, 12, bold=1)


def store(im, name):
    """Two freestanding rooftop kanji become one lettered board over the same two tiles."""
    x, y = (0, 128) if name == "store" else (64, 96)
    box = (x, y, 64, 32)
    fill(im, box, 0)
    fill(im, (x, y+5, 64, 20), 15)
    fill(im, (x, y+6, 64, 18), 14)
    fill(im, (x, y+24, 64, 2), 12)
    for post in (6, 24, 38, 56):
        fill(im, (x+post, y+26, 3, 6), 1)
    centre(im, (x, y+6, 64, 18), "FUTAKOSHI", 5, bold=1, sy=2)  # browns of the kanji: 8 and 9 are bright red here
    RECTS[name] = [box]


def hyakudachi(im, name):
    """The kanji half of the airport sign repeats the name beside it: an aeroplane takes its place."""
    box = (103, 68, 39, 19)
    flat(im, box, 102)
    for j, row in enumerate(PLANE.split()):
        for i, on in enumerate(row):
            if on == "#":
                im.putpixel((box[0]+13+i, box[1]+5+j), 5)
    RECTS[name] = [box]


def shops(im, name):
    """The noodle signs share their right half: Suzuki | Soba and Kamishima | Soba."""
    sushi = (160, 144, 26, 13)
    wipe(im, name, sushi, {7, 8})
    centre(im, sushi, "SUSHI", 7)
    for x, word in ((70, "SUZUKI"), (96, "SOBA")):
        half = (x, 176, 26, 13)
        wipe(im, name, half, {7, 8})
        write(im, x+4, 179, word, 7, face="slim")
    if name == "shops":
        half = (134, 176, 26, 13)
        wipe(im, name, half, {7, 8})
        centre(im, (134, 176, 26, 5), "KAMI", 7, face="small")
        centre(im, (134, 183, 26, 5), "SHIMA", 7, face="small")
        kamishima_store(im, name, 0, 160)


def soba(im, name):
    """The same noodle sign on the ruined street, cut into its two halves."""
    for box, x, word in (((166, 177, 26, 11), 170, "SUZUKI"), ((160, 50, 26, 11), 164, "SOBA")):
        wipe(im, name, box, {8, 2})
        write(im, x, box[1]+2, word, 8, face="slim")


def gate(im, name):
    for y, word in ((8, "OUT"), (40, "IN")):
        box = (232, y, 16, 16)
        wipe(im, name, box, {7})
        centre(im, box, word, 7, sy=2)


def souvenirs(im, name):
    box = (171, 98, 41, 13)
    wipe(im, name, box, {9, 10, 11, 12})
    centre(im, box, "GIFTS", 9, bold=1)


def inn(im, name):
    round_inn(im, name, 72, 9)
    curtain = (88, 70, 18, 12)  # the middle cloth of a bath's doorway: the folds of its left neighbour, then the word
    im.paste(im.crop((67, 70, 85, 82)), curtain[:2])
    centre(im, curtain, "BATH", 14, sy=2, face="small")
    RECTS[name].append(curtain)


def fuji(im, name):
    """Fuji Village station/lodge plaque (Fuji / 富士 over two tiles) and the 万や wooden shop board."""
    halves = ((202, 173, 22, 15), (192, 205, 22, 15))
    whole = Image.new("P", (44, 15))
    for n, box in enumerate(halves):
        wipe(im, name, box, {9, 11})
        whole.paste(im.crop((box[0], box[1], box[0]+22, box[1]+15)), (22*n, 0))
    centre(whole, (0, 0, 44, 15), "FUJI", 9, sx=2, sy=2)
    for n, box in enumerate(halves):
        im.paste(whole.crop((22*n, 0, 22*n+22, 15)), box[:2])
    board = (196, 108, 25, 9)
    wipe(im, name, board, {6})
    centre(im, board, "SHOP", 6)


def trailhead(im, name):
    """Wooden log sign at the Mount Fuji trailhead (登山口)."""
    board = (102, 203, 50, 12)
    wipe(im, name, board, {9, 10, 11})
    centre(im, board, "TRAILHEAD", 9, face="slim")


def arcade(im, name):
    tenth, sale = (225, 66, 14, 57), (241, 66, 14, 48)
    wipe(im, name, tenth, {8, 10, 11})
    stack(im, tenth, ("10", *"YEARSALE"), 8, gaps=(1, 5), sx=2)
    wipe(im, name, sale, {8, 10, 11})
    stack(im, sale, tuple("BIGSALE"), 8, gaps=(3,), sx=2)
    if name != "arcade3":
        theatre = (165, 212, 56, 9)
        wipe(im, name, theatre, {3, 4})
        centre(im, theatre, "MINATO THEATER", 3, face="slim")
        coffee = (131, 176, 25, 8)  # the upper half of the café's board; NICE below it is the original's
        wipe(im, name, coffee, {3})
        centre(im, coffee, "COFFEE", 3, face="small")


def pier(im, name):
    way = (169, 50, 14, 5)
    wipe(im, name, way, {1})
    centre(im, way, "IN", 1, sx=2, face="small")
    board = (44, 231, 37, 10)
    wipe(im, name, board, {8, 9, 10, 11, 13, 14})
    centre(im, board, "PIER", 11, bold=1)
    can = (171, 81, 10, 5)
    for n, shade in enumerate((6, 6, 5, 5, 4)):
        fill(im, (171, 81+n, 10, 1), shade)
    centre(im, can, "BIN", 10, face="small")
    RECTS[name].append(can)


def sobastand(im, name):
    board = (2, 177, 60, 14)
    wipe(im, name, board, {8})
    centre(im, board, "SOBA STAND", 8)
    books = (100, 163, 18, 56)
    wipe(im, name, (100, 163, 18, 45), {8, 10})
    wipe(im, name, (100, 208, 18, 11), {8})
    stack(im, books, tuple("USEDBOOKS"), 8, gaps=(4,), sx=2)


def electric(im, name):
    board = (106, 240, 74, 14)
    fill(im, board, 11)
    centre(im, (106, 241, 74, 5), "NAKAZATO", 8, sx=2, face="small")
    centre(im, (106, 248, 74, 5), "ELECTRIC", 7, sx=2, face="small")  # the original's ink changes halfway down too
    RECTS[name] = [board]
    rice(im, name, 40, 234)
    curtain = (37, 36, 17, 15)                                    # an inn's doorway
    for n in range(15):
        fill(im, (37, 36+n, 17, 1), 5 if n < 4 else 4 if n < 10 else 3)
    centre(im, curtain, "INN", 8, sy=2)
    RECTS[name].append(curtain)


def inba(im, name):
    """Road sign: the arrow stays, the town's name beside it becomes INBA."""
    box = (89, 104, 21, 10)
    wipe(im, name, box, {8, 9, 12})
    centre(im, box, "INBA", 8)


def sides(im, name):
    """Lacquered door emblems of the Land of the Gods: front in one piece, back cut down the middle over two tiles."""
    carved = {2, 8, 11, 12, 13, 14}
    front = (173, 173, 39, 40)
    wipe(im, name, front, carved, {7, 10})
    centre(im, front, "FRONT", 12, bold=1, sy=2, edge=10)
    halves = ((237, 13, 19, 38), (224, 77, 19, 38))
    whole = Image.new("P", (38, 38))
    for n, box in enumerate(halves):
        wipe(im, name, box, carved, {7, 10})
        whole.paste(im.crop((box[0], box[1], box[0]+19, box[1]+38)), (19*n, 0))
    centre(whole, (0, 0, 38, 38), "BACK", 12, bold=1, sy=2, edge=10)
    for n, box in enumerate(halves):
        im.paste(whole.crop((19*n, 0, 19*n+19, 38)), box[:2])


def sanatorium(im, name):
    """One sign over two tiles that stand apart in the atlas."""
    halves = ((34, 170, 30, 16), (128, 170, 30, 16))
    whole = Image.new("P", (60, 16))
    for n, box in enumerate(halves):
        wipe(im, name, box, {7, 8})
        whole.paste(im.crop((box[0], box[1], box[0]+30, box[1]+16)), (30*n, 0))
    centre(whole, (0, 0, 60, 16), "SANATORIUM", 8, sy=2)
    whole.paste(7, (0, 6, 60, 16), whole.crop((0, 6, 60, 16)).point([255*(v == 8) for v in range(256)], "L"))
    for n, box in enumerate(halves):
        im.paste(whole.crop((30*n, 0, 30*n+30, 16)), box[:2])


def kstore(im, name):
    for x, y in ((0, 160),) if name == "kstore" else ((96, 129), (192, 1)):
        kamishima_store(im, name, x, y)


def wishes(im, name):
    """What the voice of EV_207 offers: the same words as its lines."""
    RECTS[name] = []
    for box, lines in (((0, 64, 32, 64), ("OFFICE", "WORKER")), ((32, 64, 32, 64), ("MONSTER",)),
                       ((64, 64, 32, 64), ("SCHOOL", "GIRL")), ((96, 64, 32, 64), ("OLD", "MAN")),
                       ((98, 224, 28, 28), ("BUG",))):
        x, y, w, h = box
        fill(im, box, 0)
        top = y + (h - 18*len(lines) + 2)//2
        for n, line in enumerate(lines):
            centre(im, (x+1, top+18*n, w-2, 16), line, 15, face="slim", sy=2)
        RECTS[name].append(box)


def gears(im, name):
    board = (36, 228, 56, 25)
    wipe(im, name, board, {1, 3})
    centre(im, (36, 229, 56, 9), "DANGER: GEARS", 1, face="slim")
    centre(im, (36, 242, 56, 9), "FALL HAZARD", 1, face="slim")


RICE = {"rice003": (136, 234), "rice010": (136, 74), "rice022": (104, 234), "rice023": (232, 234), "rice106": (168, 138),
        "rice111": (136, 234), "rice131": (136, 74), "rice173": (104, 234), "rice212": (232, 202), "rice267": (136, 74),
        "rice268": (136, 234)}


def rice_only(im, name):
    rice(im, name, *RICE[name])
    if name in CRATE:
        crate(im, name)


CRATE = {"rice003": (3, 18), "rice106": (3, 18), "crate244": (3, 18), "crate007": (99, 242)}


def crate(im, name):
    """A cardboard box of mandarins."""
    x, y = CRATE[name]
    box = (x+1, y+3, 25, 6)
    wipe(im, name, box, {7})
    centre(im, box, "ORANGE", 7, face="small")


PICTURES = {"opn_title": atlas, "opn_shadow": atlas, "ending_title": atlas, "opn_banner": opn_banner,
            "logo_toei": logo_toei, "save": save, "prize": prize, "mg04": mg04, "menu1": menu, "menu2": menu, "badges": badges,
            "kiba": tablet, "e095": tablet, "e051": e051, "town": town, "bento": bento, "market": market,
            "market2": market, "hospital": hospital, "store": store, "hyakudachi": hyakudachi,
            "shops": shops, "shops2": shops, "gate": gate, "souvenirs": souvenirs, "inn": inn,
            "fuji": fuji, "trailhead": trailhead, "arcade": arcade,
            "arcade2": arcade, "arcade3": arcade, "pier": pier, "rooftop": store, "sobastand": sobastand,
            "electric": electric, "sanatorium": sanatorium, "soba": soba, "kstore": kstore, "kstore2": kstore,
            "inba": inba, "sides": sides, "wishes": wishes, "gears": gears, "crate007": crate, "crate244": crate, **dict.fromkeys(RICE, rice_only)}


def table_file(path, head, rows):
    path.write_text("\n".join("\t".join(map(str, r)) for r in [head, *rows])+"\n", encoding="utf-8", newline="\n")


def main(names):
    EN.mkdir(parents=True, exist_ok=True)
    for name in names or PICTURES:
        im = Image.open(ORIG/f"{name}.png")
        PICTURES[name](im, name)
        im.save(EN/f"{name}.png")
        print(name)
    if not names:
        table_file(ROOT/"gfx/rects.tsv", ("name", "x", "y", "w", "h"),
                   [(name, *box) for name in PICTURES for box in RECTS[name]])
        table_file(ROOT/"gfx/words.tsv", ("name", "old_u", "old_v", "text", "u", "v", "w", "h"), WORDS)


if __name__ == "__main__":
    main(sys.argv[1:])
