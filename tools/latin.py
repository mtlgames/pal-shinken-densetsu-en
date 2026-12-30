"""Original 5-column Latin pixel font. Hex pairs are columns, LSB at the top."""
import struct
from collections import Counter

from pal_text import require


# ASCII order, eight glyphs per row. Baseline at bit 6, descenders shifted below it.
ART = """
0000000000 00005f0000 0007000700 147f147f14 242a7f2a12 2313086462 3649552250 0000030000
001c224100 0041221c00 14083e0814 08083e0808 0040300000 0808080808 0000600000 2010080402
3e5149453e 00427f4000 6251494946 2241494936 1814127f10 2745454539 3e49494930 0161110907
3649494936 064949493e 0000360000 0040360000 0008142241 1414141414 4122140800 0201590906
3e415d551e 7e0909097e 7f49494936 3e41414122 7f4141221c 7f49494941 7f09090901 3e41495172
7f0808087f 00417f4100 2040413f01 7f08142241 7f40404040 7f020c027f 7f0408107f 3e4141413e
7f09090906 3e4151215e 7f09192946 2649494932 01017f0101 3f4040403f 1f2040201f 3f4038403f
6314081463 0304780403 6151494543 007f414100 0204081020 0041417f00 0402010204 4040404040
0001020000 2054545478 7f48444438 3844444428 384444487f 3854545418 00087e0902 062929291f
7f08040478 00447d4000 001020201f 7f10284400 00417f4000 7c04180478 7c08040478 3844444438
7f09090906 060909097f 7c08040408 4854545424 043f444020 3c4040207c 1c2040201c 3c4030403c
4428102844 072828281f 4464544c44 0008364100 00007f0000 0041360800 0804081008
""".split()


def rows(code):
    columns = bytes.fromhex(ART[code-32])
    require(len(columns) == 5, f"bad glyph {code}")
    drop = 2 if chr(code) in "gjpqy" else 0
    for y in range(12):
        bit = y-1-drop
        mask = sum(((c >> bit) & 1) << (7-x) for x, c in enumerate(columns)) if bit >= 0 else 0
        if code == ord("j") and y == 1:
            mask = 8
        yield mask


def font(exe):
    require(len(ART) == 95, "incomplete Latin font")
    start = 0xb3aee - 0xf800 + (63+125+63)*24
    bitmaps = []
    for code in range(32, 127):
        bitmap = bytes(b for row in rows(code) for b in (row, 0))
        require(not any(b & 7 for b in bitmap), "glyph wider than five pixels")
        bitmaps.append(bitmap)
    require(len(set(bitmaps)) == 95, "duplicate glyph")
    exe[start:start+95*24] = b"".join(bitmaps)


def unpack(data, limit=1 << 20):
    """Decode the game's block-wise BPE into a TIM. RuntimeError past limit bytes: data that is no picture can expand for ever."""
    it = iter(data)
    out = bytearray()
    for first in it:
        left, right = list(range(256)), [0]*256
        i, n = 0, first
        while True:
            if n >= 128:
                i += n-127
                n = 0
            if i >= 256:
                break
            for _ in range(n+1):
                left[i] = next(it)
                if left[i] != i:
                    right[i] = next(it)
                i += 1
            if i == 256:
                break
            n = next(it)
        for _ in range(next(it)*256 + next(it)):
            stack = [next(it)]
            while stack:
                if len(stack) > 256 or len(out) > limit:
                    raise RuntimeError("not a packed picture")
                c = stack.pop()
                if left[c] == c:
                    out.append(c)
                else:
                    stack.extend((right[c], left[c]))
    return out


def pack(data, size=2048):
    out = bytearray()
    for start in range(0, len(data), size):
        block = bytes(data[start:start+size])
        free = sorted(set(range(256))-set(block), reverse=True)
        pairs = {}
        for symbol in free:
            (pair, count), = Counter(zip(block, block[1:])).most_common(1) or [(None, 0)]
            if count < 5:
                break
            pairs[symbol] = pair
            block = block.replace(bytes(pair), bytes([symbol]))
        i = 0
        while i < 256:
            if i in pairs:
                n = 1
                while n < 128 and i+n in pairs:
                    n += 1
                out.append(n-1)
            else:
                skip = 1
                while skip < 128 and i+skip < 256 and i+skip not in pairs:
                    skip += 1
                out.append(127+skip)
                i += skip
                n = int(i < 256)
            for _ in range(n):
                out.extend(pairs.get(i, (i,)))
                i += 1
        out.extend(struct.pack(">H", len(block)))
        out.extend(block)
    require(unpack(out) == data, "font TIM did not round trip")
    return out


def menu_font(path):
    data = path.read_bytes()
    size, comp, raw = struct.unpack_from("<III", data, 4)
    tim = unpack(data[16:8+size])
    require(len(tim) == raw == 33312 and size == comp+4, "unexpected menu atlas")
    # The native A is slot 32, zero is 15, space is never drawn.
    for code in range(33, 127):
        y, x = divmod(code-33, 32)
        for line, mask in enumerate(rows(code)):
            pos = 544 + (y*12+line)*128 + x*4
            pixels = sum(((mask >> (7-i)) & 1) << (4*i) for i in range(8))
            struct.pack_into("<I", tim, pos, pixels)
    stream = pack(tim)
    tail = data[8+size:]
    path.write_bytes(struct.pack("<IIII", 12+len(stream)+len(tail), 8+len(stream),
                                 4+len(stream), raw) + stream + tail)
