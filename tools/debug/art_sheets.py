"""Every distinct picture in the game's archives on contact sheets, to look for Japanese drawn as graphics.

    python -X utf8 tools/debug/art_sheets.py     -> work/gfx/survey/<archive>_<nn>.png and index.tsv

Sheets hold four 256-pixel atlases at twice their size, captioned <archive>/<member>#<index> (tools/gfx.py SOURCES
order). index.tsv: archive, member#index, palettes, every other member that holds the same picture.
"""
import hashlib
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"tools"))
import gfx  # noqa: E402

OUT = ROOT/"work/gfx/survey"
TREE = ROOT/"work/disc/tree"
ARCHIVES = "A/MP.A", "A/EV.A", "A/CH.A", "A/PT.A", "A/MN.A"
PAGES = re.compile(rb"(?s)(?=(?:\x20\x82\x00\x00|\x20\x02\x01\x00))")


def members(exe, archive):
    """(name, sector, size) of every member."""
    row = gfx.ARCHIVES
    while True:
        count, table = struct.unpack_from("<II", exe, row)
        if exe[row+8:row+20].partition(b"\0")[0].decode() == archive:
            break
        row += 20
    for n in range(count):
        pos = table - gfx.BASE + 24*n
        yield (exe[pos:pos+16].partition(b"\0")[0].decode(), *struct.unpack_from("<II", exe, pos+16))


def candidates(data):
    """(offset, packed length) of every place the test at the top of gfx.tims() lets through."""
    if len(data) < 32:
        return []
    b = np.frombuffer(data, np.uint8).astype(np.uint32)
    word = b[:-3] | b[1:-2] << 8 | b[2:-1] << 16 | b[3:] << 24
    at = np.arange(4, len(word)-4)
    comp, raw = word[at], word[at+4]
    framed = (word[at-4] == comp+4) & (raw > 64) & (raw <= 0x20220) & (raw % 4 == 0)
    found = set(at[framed].tolist()) | {m.start()-4 for m in PAGES.finditer(data) if m.start() >= 4} | {0}
    out = []
    for pos in sorted(found):
        comp, raw = struct.unpack_from("<II", data, pos)
        if 4 < comp <= len(data)-pos-4 and 64 < raw <= 0x20220 and raw % 4 == 0:
            out.append((pos, comp))
    return out


def unpack(data, size):
    """latin.unpack(), but it gives up (None) as soon as data can't be a picture of this size."""
    out, i = bytearray(), 0
    try:
        while i < len(data) and len(out) < size:
            left, right = list(range(256)), [0]*256
            at, n = 0, data[i]
            i += 1
            while True:
                if n >= 128:
                    at += n-127
                    n = 0
                if at >= 256:
                    break
                for _ in range(n+1):
                    left[at] = data[i]
                    i += 1
                    if left[at] != at:
                        right[at] = data[i]
                        i += 1
                    at += 1
                if at == 256:
                    break
                n = data[i]
                i += 1
            count = data[i]*256 + data[i+1]
            i += 2
            text = {}

            def expand(c, depth=0):
                if c not in text:
                    if depth > 40:
                        raise ValueError
                    text[c] = bytes([c]) if left[c] == c else expand(left[c], depth+1) + expand(right[c], depth+1)
                return text[c]
            for c in data[i:i+count]:
                out += expand(c)
                if len(out) > size:
                    return None
            i += count
            if out[:4] != b"\x10\0\0\0":
                return None
    except (IndexError, ValueError):
        return None
    return bytes(out) if len(out) == size else None


def picture(block):
    tim = unpack(block[8:], struct.unpack_from("<I", block, 4)[0])
    if tim is None:
        return None
    im = coloured(tim)
    return hashlib.sha1(tim).hexdigest(), gfx.cluts(tim), im.size, im.tobytes()


def coloured(tim):
    """The atlas in RGB. The maps choose a palette per tile; here each 32x32 cell gets the one that looks drawn:
    many shades, and neighbouring pixels close to each other."""
    from PIL import Image
    views = [gfx.image(tim, n) for n in range(gfx.cluts(tim))]
    index = np.asarray(views[0])
    colour = [np.asarray(v.convert("RGB")).astype(np.float32) for v in views]
    grey = [c @ np.array([.3, .59, .11], np.float32) for c in colour]
    out = np.zeros((*index.shape, 3), np.uint8)
    for y in range(0, index.shape[0], 32):
        for x in range(0, index.shape[1], 32):
            cell = np.s_[y:y+32, x:x+32]
            used = len(np.unique(index[cell]))

            def score(n):
                g = grey[n][cell]
                shades = len(np.unique(g))
                if shades < 2 or g.std() < 4:
                    return 0
                step = np.abs(np.diff(g, axis=0)).mean() + np.abs(np.diff(g, axis=1)).mean()
                return shades/used * g.std()/(step+4)
            best = max(range(len(views)), key=score)
            out[cell] = colour[best][cell]
    return Image.fromarray(out)


def main():
    from PIL import Image, ImageDraw
    exe = (TREE/"SLPS_003.46").read_bytes()
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.png"):
        old.unlink()
    places, blocks = {}, {}
    for archive in ARCHIVES:
        whole = (TREE/archive).read_bytes()
        for name, sector, size in members(exe, archive):
            data = whole[sector*gfx.SECTOR:sector*gfx.SECTOR+size]
            for pos, comp in candidates(data):
                block = data[pos:pos+4+comp]
                key = hashlib.sha1(block).digest()
                blocks.setdefault(key, block)
                places.setdefault((archive, name), []).append((pos, comp, key))
    print(f"{len(blocks)} distinct packed blocks", flush=True)
    with ProcessPoolExecutor(8) as pool:
        done = dict(zip(blocks, pool.map(picture, blocks.values(), chunksize=4)))
    found = {}
    for (archive, name), rows in places.items():
        index, end = 0, 0
        for pos, comp, key in rows:
            if pos < end or done[key] is None:
                continue
            found.setdefault((archive, done[key][0]), (done[key], []))[1].append(f"{name}#{index}")
            index, end = index+1, pos+4+comp
    lines = []
    for archive in ARCHIVES:
        tiles = []
        for (where, _), ((_, count, size, pixels), names) in found.items():
            if where == archive:
                tiles.append((f"{archive[2:4]}/{names[0]}  palette 1 of {count}", Image.frombytes("RGB", size, pixels)))
                lines.append((archive, names[0], count, " ".join(names[1:])))
        for page in range(0, len(tiles), 4):
            sheet = Image.new("RGB", (1040, 1064), (90, 0, 90))
            draw = ImageDraw.Draw(sheet)
            for k, (caption, im) in enumerate(tiles[page:page+4]):
                x, y = k % 2*524, k//2*532
                draw.text((x+4, y+4), caption, fill=(255, 255, 0))
                im = im.crop((0, 0, min(im.width, 256), min(im.height, 256)))
                sheet.paste(im.resize((im.width*2, im.height*2), Image.NEAREST), (x, y+18))
            sheet.save(OUT/f"{archive[2:4]}_{page//4+1:03}.png")
        print(f"{archive}: {len(tiles)} distinct pictures")
    (OUT/"index.tsv").write_text("\n".join("\t".join(map(str, r)) for r in lines)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
