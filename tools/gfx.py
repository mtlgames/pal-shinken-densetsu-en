"""Graphics text: export the original TIMs as indexed PNGs and put redrawn ones back.

    python -X utf8 tools/gfx.py export      work/gfx/orig/<name>.png from work/disc/tree (palette index = pixel value)
    python -X utf8 tools/gfx.py check       every gfx/en/*.png: same size and depth, no index the format can't hold,
                                            pixels changed only inside the rectangles of gfx/rects.tsv, and no
                                            stroke of the Japanese left beside them
    python -X utf8 tools/gfx.py sizes       packed bytes before and after each redraw

SOURCES names each image: file, archive member (or none), and which TIM of that file in stream order. gfx/en/<name>.png
holds the English version (tools/gfx_draw.py draws it). The build inserts it: put() the picture into its TIM and pack()
that. The town tilesets are packed again, byte for byte the same, in other maps: replace every copy.
"""
import argparse
import struct
import sys
from collections import Counter
from pathlib import Path

from latin import pack, unpack
from pal_text import BASE, SECTOR, require

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT / "work/gfx/orig"
EN = ROOT / "gfx/en"
ARCHIVES = 0x800ACB64 - BASE
SOURCES = {
    "logo_toei": ("_LOGO.P", None, 1),
    "opn_banner": ("_OPN.P", None, 0),
    "opn_title": ("_OPN.P", None, 1),
    "opn_shadow": ("_OPN.P", None, 2),
    "ending_title": ("A/EV.A", "E338.P", 0),
    "save": ("AFTER/SAVE/SAVE.TI", None, 0),
    "prize": ("AFTER/CONFIG/CONG0016.TI", None, 0),
    "badges": ("_BATTLE.P", None, 0),
    "menu1": ("_BATTLE.P", None, 1),
    "menu2": ("_BATTLE.P", None, 2),
    "mg04": ("A/EV.A", "MG04.P", 0),
    "kiba": ("_KIBA.P", None, 0),
    "e095": ("A/EV.A", "E095.P", 0),
    "e051": ("A/EV.A", "E051.P", 0),
    # Town tilesets. Every other map holding the same packed image gets the same redraw (replace() finds the copies).
    "town": ("A/MP.A", "001.M", 3),
    "bento": ("A/MP.A", "007.M", 4),
    "market": ("A/MP.A", "014.M", 3),
    "hospital": ("A/MP.A", "022.M", 2),
    "store": ("A/MP.A", "038.M", 1),
    "hyakudachi": ("A/MP.A", "038.M", 2),
    "market2": ("A/MP.A", "268.M", 5),
    # Signs the first survey missed (phase 8, docs/re/graphics.md).
    "shops": ("A/MP.A", "001.M", 7),
    "shops2": ("A/MP.A", "293.M", 3),
    "gate": ("A/MP.A", "005.M", 5),
    "souvenirs": ("A/MP.A", "008.M", 1),
    "inn": ("A/MP.A", "008.M", 2),
    "fuji": ("A/MP.A", "008.M", 4),
    "trailhead": ("A/MP.A", "008.M", 0),
    "arcade": ("A/MP.A", "014.M", 1),
    "arcade2": ("A/MP.A", "268.M", 4),
    "arcade3": ("A/MP.A", "268.M", 1),
    "pier": ("A/MP.A", "016.M", 0),
    "rooftop": ("A/MP.A", "022.M", 0),
    "sobastand": ("A/MP.A", "027.M", 1),
    "electric": ("A/MP.A", "027.M", 2),
    "sanatorium": ("A/MP.A", "038.M", 5),
    "soba": ("A/MP.A", "048.M", 1),
    "kstore": ("A/MP.A", "048.M", 2),
    "kstore2": ("A/MP.A", "255.M", 0),
    "inba": ("A/MP.A", "042.M", 0),
    "sides": ("A/MP.A", "085.M", 0),
    "wishes": ("A/MP.A", "094.M", 2),
    "gears": ("A/MP.A", "232.M", 1),
    # The orange box alone.
    "crate007": ("A/MP.A", "007.M", 2),
    "crate244": ("A/MP.A", "244.M", 1),
    # The rice shop's plate alone (and the orange box in two of them).
    "rice003": ("A/MP.A", "003.M", 2),
    "rice010": ("A/MP.A", "010.M", 2),
    "rice022": ("A/MP.A", "022.M", 5),
    "rice023": ("A/MP.A", "023.M", 3),
    "rice106": ("A/MP.A", "106.M", 1),
    "rice111": ("A/MP.A", "111.M", 1),
    "rice131": ("A/MP.A", "131.M", 1),
    "rice173": ("A/MP.A", "173.M", 1),
    "rice212": ("A/MP.A", "212.M", 0),
    "rice267": ("A/MP.A", "267.M", 2),
    "rice268": ("A/MP.A", "268.M", 2),
}


def tims(data):
    """(offset of comp_len, comp_len, tim) for every packed TIM, in file order."""
    pos = 0
    while pos + 16 < len(data):
        comp, raw = struct.unpack_from("<II", data, pos)
        # A packed block sits in a chunk four bytes longer than itself, or fills a .TI file. Test that before the slow
        # unpacking: trying every offset took minutes on one map.
        framed = comp == len(data)-4 if pos == 0 else int.from_bytes(data[pos-4:pos], "little") == comp+4
        # Maps keep their block lengths elsewhere: go by the unpacked size of a full 4bpp or 8bpp page.
        if (framed or raw in (0x8220, 0x10220)) and 4 < comp <= len(data)-pos-4 and 64 < raw <= 0x20220 and raw % 4 == 0:
            try:
                out = unpack(data[pos+8:pos+4+comp], raw)
            except (StopIteration, IndexError, RuntimeError):
                out = b""
            if len(out) == raw and out[:4] == b"\x10\0\0\0":
                yield pos, comp, bytes(out)
                pos += 4 + comp
                continue
        pos += 1


def member(exe, archive, name):
    """Table row address, sector and size of one archive member."""
    row = ARCHIVES
    while True:
        count, table = struct.unpack_from("<II", exe, row)
        require(count != 0xffffffff, f"no archive {archive}")
        if exe[row+8:row+20].partition(b"\0")[0].decode() == archive:
            break
        row += 20
    for n in range(count):
        pos = table - BASE + 24*n
        if exe[pos:pos+16].partition(b"\0")[0].decode() == name:
            return (pos+16, *struct.unpack_from("<II", exe, pos+16))
    raise ValueError(f"no {name} in {archive}")


def load(tree, source):
    path, name, index = source
    data = (tree/path).read_bytes()
    if name:
        _, sector, size = member((tree/"SLPS_003.46").read_bytes(), path, name)
        data = data[sector*SECTOR:sector*SECTOR+size]
    return data, list(tims(data))


def image(tim, clut=0):
    """Indexed picture whose pixel values are the TIM's palette indexes."""
    from PIL import Image
    flags, = struct.unpack_from("<I", tim, 4)
    require(flags in (8, 9), f"TIM type {flags}")
    size, _, _, colours, rows = struct.unpack_from("<IHHHH", tim, 8)
    pos = 8 + size
    _, _, _, width, height = struct.unpack_from("<IHHHH", tim, pos)
    pixels = tim[pos+12:pos+12+width*2*height]
    count = 256 if flags == 9 else 16
    if flags == 8:
        pixels = bytes(v for b in pixels for v in (b & 15, b >> 4))
    picture = Image.frombytes("P", (width*(2 if flags == 9 else 4), height), pixels)
    palette = []
    for c in struct.unpack_from(f"<{count}H", tim, 20 + 2*count*clut):
        palette += [(c >> s & 31)*255//31 for s in (0, 5, 10)]
    picture.putpalette(palette + [0]*(768-len(palette)))
    return picture


def cluts(tim):
    size, _, _, colours, rows = struct.unpack_from("<IHHHH", tim, 8)
    return colours*rows // (256 if tim[4] == 9 else 16)


def put(tim, picture):
    size, = struct.unpack_from("<I", tim, 8)
    pos = 8 + size + 12
    pixels = picture.tobytes()
    if tim[4] == 8:
        pixels = bytes(a | b << 4 for a, b in zip(pixels[::2], pixels[1::2]))
    require(pos + len(pixels) <= len(tim), "picture larger than the TIM")
    return tim[:pos] + pixels + tim[pos+len(pixels):]


def export(tree):
    ORIG.mkdir(parents=True, exist_ok=True)
    cache = {}
    for name, source in SOURCES.items():
        if source[:2] not in cache:
            cache[source[:2]] = load(tree, source)
        _, found = cache[source[:2]]
        tim = found[source[2]][2]
        picture = image(tim)
        picture.save(ORIG/f"{name}.png")
        print(f"{name}\t{source[0]} {source[1] or ''} #{source[2]} of {len(found)}\t{picture.size} "
              f"{'8' if tim[4] == 9 else '4'}bpp, {cluts(tim)} palettes")


def rects():
    out = {}
    for line in (ROOT/"gfx/rects.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        name, *box = line.split("\t")
        out.setdefault(name, []).append(tuple(map(int, box)))
    return out


def problems(name, old, new, boxes):
    """A redraw must keep the picture's size and depth, change something in every box and nothing outside them."""
    if new.mode != "P" or new.size != old.size:
        return [f"{name}: {new.mode} {new.size}, original {old.mode} {old.size}"]
    out = []
    a, b, width = old.tobytes(), new.tobytes(), old.width
    if max(b) > max(15, 255 if max(a) > 15 else 0):
        out.append(f"{name}: colour index {max(b)} in a 16-colour picture")
    changed = [(i % width, i//width) for i, (p, q) in enumerate(zip(a, b)) if p != q]
    outside = [p for p in changed if not any(x <= p[0] < x+w and y <= p[1] < y+h for x, y, w, h in boxes)]
    if outside:
        out.append(f"{name}: {len(outside)} pixels changed outside its rectangles, first at {outside[0]}")
    out += [f"{name}: nothing changed in {box}" for box in boxes
            if not any(box[0] <= x < box[0]+box[2] and box[1] <= y < box[1]+box[3] for x, y in changed)]
    return out


def leftovers(old, boxes, pad=4):
    """[(box, pixels, joins_art)]: strokes of the original that start in a box and run on where no box clears them.

    The rule of the skill's rectcover.py, on all boxes of a picture together: icon cells touch, so a stroke that runs
    into the next cleared cell is no leftover. joins_art: it reaches the edge of the margin, so it is the picture's own
    line, not a letter's.
    """
    rgb = old.convert("RGB")
    px, width, height = rgb.load(), *old.size
    cleared = {(i, j) for x, y, w, h in boxes for i in range(x, x+w) for j in range(y, y+h)}
    out = []
    for x, y, w, h in boxes:
        x0, y0, x1, y1 = max(x-pad, 0), max(y-pad, 0), min(x+w+pad, width), min(y+h+pad, height)
        ink = set()
        for j in range(y0, y1):
            columns = range(x0, x1)
            margin = [i for i in columns if not x <= i < x+w] if y <= j < y+h else columns
            paper = Counter(px[i, j] for i in margin or columns).most_common(1)[0][0]
            ink |= {(i, j) for i in columns if px[i, j] != paper}
        seen = {p for p in ink if x <= p[0] < x+w and y <= p[1] < y+h}
        todo = list(seen)
        while todo:
            i, j = todo.pop()
            near = {(i+a, j+b) for a in (-1, 0, 1) for b in (-1, 0, 1)} & ink - seen
            seen |= near
            todo += near
        if left := sorted(seen - cleared):
            out.append(((x, y, w, h), left, any(i in (x0, x1-1) or j in (y0, y1-1) for i, j in left)))
    return out


def check():
    """Against the originals when they have been exported; the files' own consistency always."""
    from PIL import Image
    import gfx_credits
    boxes, out = rects(), []
    for name in SOURCES:
        path = EN/f"{name}.png"
        if not path.exists() or name not in boxes:
            out.append(f"{name}: not redrawn")
        elif (ORIG/f"{name}.png").exists():
            old = Image.open(ORIG/f"{name}.png")
            out += problems(name, old, Image.open(path), boxes[name])
            out += [f"{name}: {len(left)} pixels of the original lettering left beside {box}, first at {left[0]}"
                    for box, left, art in leftovers(old, boxes[name]) if not art]
        else:
            out.append(f"{name}: no original exported (run: python -X utf8 tools/gfx.py export)")
    out += [f"{name}: rectangles for an unknown picture" for name in boxes if name not in SOURCES]
    for start, _ in gfx_credits.cards():
        path = EN/f"credits/{start}.png"
        if not path.exists() or Image.open(path).size != (320, 240):
            out.append(f"credits card {start}: missing or not 320x240")
    return out


def empty_block(length):
    """A BPE block that expands to nothing, `length` bytes long (5, or 7..132)."""
    if length == 5:
        return b"\xff\x80\xfe\0\0"
    # one literal entry at 128, then `m` literal entries from 129, then skip the rest
    m = length-6
    require(1 <= m <= 126, f"no empty block of {length} bytes")
    return bytes([0xff, 0x80, m-1, *range(129, 129+m), 127+127-m, 0, 0])


def padding(length):
    out = b""
    while length:
        step = length if length <= 132 else 100
        out += empty_block(step)
        length -= step
    return out


def packed_to(data, length):
    """data packed into exactly `length` bytes, so it can replace the original in place."""
    # Empty blocks cannot make up 1-4 or 6 bytes: another block size then changes the stream's length.
    for size in range(2048, 64, -1):
        stream = pack(data, size)
        gap = length-len(stream)
        if gap == 0 or gap == 5 or gap >= 7:
            break
        require(size < 2048 or gap >= 0, f"redraw packs {-gap} bytes larger than the original")
    require(gap == 0 or gap == 5 or gap >= 7, "cannot fit the redraw exactly")
    stream = bytes(stream) + padding(gap)
    require(len(stream) == length and unpack(stream) == data, "redraw does not round trip")
    return stream


def insert(tree, exe, extra):
    """Put every gfx/en picture back, in place. extra: {name: function(tim) -> tim} applied after its redraw.

    exe is the executable being built; only its archive table is read (no member moves or changes size).
    """
    from PIL import Image
    missing = [name for name in SOURCES if not (EN/f"{name}.png").exists()]
    require(not missing, f"run tools/gfx.py export and tools/gfx_draw.py: no redraw of {missing}")
    files = {}
    found = {}
    for name, (path, member_name, index) in SOURCES.items():
        if path not in files:
            files[path] = bytearray((tree/path).read_bytes())
        base = member(exe, path, member_name)[1]*SECTOR if member_name else 0
        if (path, member_name) not in found:
            size = member(exe, path, member_name)[2] if member_name else len(files[path])
            found[path, member_name] = list(tims(bytes(files[path][base:base+size])))
        pos, comp, tim = found[path, member_name][index]
        new = put(tim, Image.open(EN/f"{name}.png"))
        if name in extra:
            new = extra[name](new)
        old = bytes(files[path][base+pos:base+pos+4+comp])
        block = old[:8] + packed_to(new, comp-4)
        # The town tilesets are stored again, byte for byte, in other maps.
        at, copies = files[path].find(old), 0
        while at >= 0:
            files[path][at:at+len(old)] = block
            copies += 1
            at = files[path].find(old, at+len(old))
        require(copies, f"{name}: original picture not found")
        print(f"{name}: {copies} cop{'y' if copies == 1 else 'ies'}")
    for path, data in files.items():
        (tree/path).write_bytes(data)


def sizes(tree):
    """Packed bytes before and after, for the build: a longer image needs its archive member moved."""
    from PIL import Image
    for name, source in SOURCES.items():
        _, comp, tim = load(tree, source)[1][source[2]]
        size = len(pack(put(tim, Image.open(EN/f"{name}.png")))) + 4
        print(f"{name}\t{comp}\t{size}\t{size-comp:+d}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["export", "check", "sizes"])
    command = parser.parse_args().command
    if command == "export":
        export(ROOT/"work/disc/tree")
    elif command == "sizes":
        sizes(ROOT/"work/disc/tree")
    else:
        found = check()
        print("\n".join(found) or f"{len(SOURCES)} pictures and the credits cards: ok")
        return 1 if found else 0
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
