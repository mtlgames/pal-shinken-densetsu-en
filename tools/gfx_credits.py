"""English staff credits: python -X utf8 tools/gfx_credits.py  ->  gfx/en/credits/<first frame>.png (320x240)

gfx/credits.tsv transcribes every text card of MOV/END.STR (15 frames a second, 4000 frames, counted from 1). start and
end are the frames where the card stands still; a short fade runs before and after it. Frames 1 to 2100 and 3658 to 3890
are photographs without text. The last card is written a letter at a time in Japanese (from about frame 3905).
A card is black on the film's paper white, so replacing these frames carries no original picture data.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "gfx/en/credits"
FONT = ROOT / "fonts/LiberationSerif-Bold.ttf"
PAPER = (244, 244, 244)
INK = (16, 16, 16)
SIZE = {"role": 13, "name": 17, "end": 28, "mark": 12}
STEP = {"role": 18, "name": 21, "end": 32}
GAP = 9  # above a second role


def cards():
    out = {}
    lines = (ROOT/"gfx/credits.tsv").read_text(encoding="utf-8").splitlines()
    for line in lines[1:]:
        start, end, kind, jp, en = line.split("\t")
        out.setdefault((int(start), int(end)), []).append((kind, jp, en))
    return out


def draw(rows):
    im = Image.new("RGB", (320, 240), PAPER)
    pen = ImageDraw.Draw(im)
    body = [r for r in rows if r[0] != "mark"]
    height = sum(STEP[k] for k, _, _ in body) + GAP*sum(k == "role" for k, _, _ in body[1:])
    y = (240-height)//2
    for n, (kind, _, text) in enumerate(body):
        font = ImageFont.truetype(FONT, SIZE[kind])
        if n and kind == "role":
            y += GAP
        width = pen.textlength(text, font)
        if width > 300:
            raise ValueError(f"{text}: {width:.0f} px")
        pen.text((160-width/2, y), text, INK, font)
        y += STEP[kind]
    for kind, _, text in rows:
        if kind == "mark":
            font = ImageFont.truetype(FONT, SIZE[kind])
            pen.text((305-pen.textlength(text, font), 206), text, INK, font)
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for (start, _), rows in cards().items():
        draw(rows).save(OUT/f"{start}.png")
    print(f"{len(cards())} cards in {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
