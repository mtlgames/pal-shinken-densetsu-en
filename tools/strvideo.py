"""English staff credits in MOV/END.STR: re-encode the frames of each card (gfx/en/credits), leave the rest.

    python -X utf8 tools/strvideo.py measure   write gfx/fades.tsv from the original movie (needs ffmpeg)
    python -X utf8 tools/strvideo.py decode build/pal_en.bin OUT --frames 2130,3950    frames of a movie as PNG

The movie is 4000 frames of 320x240 MDEC video (STR, version 1 bitstream) interleaved with XA audio. A frame fills
the data of the sectors it already has (8 or 9 x 2016 bytes). The cards are grey, so only luma carries detail.
gfx/fades.tsv says how strongly each replaced frame shows its card (0..32), measured once from the original fades.
Audio sectors, and every frame without text, stay as they are.
"""
import argparse
import subprocess
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import gfx_credits
from pal_text import ROOT, require

SECTOR = 2336
DATA = 2016
FADES = ROOT / "gfx/fades.tsv"
CARDS = ROOT / "gfx/en/credits"
STEPS = 32
END_CARD = 3891  # "The End", written in over frames 3905..3937
END_FROM = 3904

QUANT = np.array([
    2, 16, 19, 22, 26, 27, 29, 34, 16, 16, 22, 24, 27, 29, 34, 37, 19, 22, 26, 27, 29, 34, 34, 38,
    22, 22, 26, 27, 29, 34, 37, 40, 22, 26, 27, 29, 32, 35, 40, 48, 26, 27, 29, 32, 35, 40, 48, 58,
    26, 27, 29, 34, 38, 46, 56, 69, 27, 29, 35, 38, 46, 56, 69, 83])
ZIGZAG = [0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6,
          7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31,
          39, 46, 53, 60, 61, 54, 47, 55, 62, 63]
# The short codes of the MPEG-1 coefficient table that the format uses; every other pair is sent escaped.
VLC = {(0, 1): "11", (1, 1): "011", (0, 2): "0100", (2, 1): "0101", (0, 3): "00101", (3, 1): "00111",
       (4, 1): "00110", (1, 2): "000110", (5, 1): "000111", (6, 1): "000101", (7, 1): "000100",
       (0, 4): "0000110", (2, 2): "0000100", (8, 1): "0000111", (9, 1): "0000101"}
_COS = np.array([[np.sqrt((1 if u == 0 else 2)/8) * np.cos((2*x+1)*u*np.pi/16) for x in range(8)] for u in range(8)])


def coefficients(image):
    """DCT of the luma blocks of a 320x240 grey image, in stream order: macroblock columns, then Y1..Y4."""
    pixels = np.asarray(image, dtype=np.float64) - 128
    mbs = pixels.reshape(15, 16, 20, 16).transpose(2, 0, 1, 3)  # column, row, y, x
    blocks = mbs.reshape(300, 2, 8, 2, 8).transpose(0, 1, 3, 2, 4).reshape(300, 4, 8, 8)
    return (_COS @ blocks @ _COS.T).reshape(300, 4, 64)


def bitstream(dct, qscale):
    """(frame bytes, MDEC code count) for grey luma coefficients; chroma blocks are flat."""
    levels = dct * 8 / (QUANT*qscale)
    levels[..., 0] = dct[..., 0] / QUANT[0]
    levels = np.clip(np.rint(levels), -512, 510).astype(int)[..., ZIGZAG]  # a DC of 511 means end of frame
    bits = []
    codes = 0
    flat = "0000000000" + "10"
    for macroblock in levels.tolist():
        bits.append(flat*2)  # Cr, Cb
        codes += 4
        for block in macroblock:
            bits.append(format(block[0] & 0x3FF, "010b"))
            codes += 2
            run = 0
            for level in block[1:]:
                if not level:
                    run += 1
                    continue
                short = VLC.get((run, abs(level)))
                if short:
                    bits.append(short + ("1" if level < 0 else "0"))
                else:
                    bits.append("000001" + format(run, "06b") + format(level & 0x3FF, "010b"))
                codes += 1
                run = 0
            bits.append("10")
    stream = "".join(bits) + "0111111111"  # end of frame: the console's decoder runs on without it
    stream += "0"*(-len(stream) % 32)
    words = np.frombuffer(int(stream, 2).to_bytes(len(stream)//8, "big"), dtype=">u2")
    words_of_codes = ((codes+1)//2 + 31) // 32 * 32
    header = struct.pack("<HHHH", words_of_codes, 0x3800, qscale, 1)
    return header + words.astype("<u2").tobytes()


def encode(image, capacity):
    """The finest quantiser whose frame fits."""
    dct = coefficients(image)
    for qscale in range(1, 64):
        data = bitstream(dct, qscale)
        if len(data) <= capacity:
            return data
    raise ValueError("card does not fit its frame")


def frames(movie):
    """{frame number: [sector offsets in chunk order]}."""
    out = {}
    for pos in range(0, len(movie), SECTOR):
        if movie[pos+2] & 4:  # audio
            continue
        magic, _, chunk, chunks, number = struct.unpack_from("<HHHHI", movie, pos+8)
        if magic != 0x160:
            continue
        sectors = out.setdefault(number, [None]*chunks)
        sectors[chunk] = pos
    return out


def write_frame(movie, sectors, data):
    for n, pos in enumerate(sectors):
        struct.pack_into("<I", movie, pos+8+12, len(data))
        movie[pos+8+20:pos+8+28] = data[:8]
        movie[pos+40:pos+40+DATA] = data[n*DATA:(n+1)*DATA].ljust(DATA, b"\0")


def fades():
    """{frame: (card, strength 1..32)}."""
    out = {}
    for line in FADES.read_text(encoding="utf-8").splitlines()[1:]:
        frame, card, strength = map(int, line.split("\t"))
        out[frame] = card, strength
    return out


def card_image(card, strength, cache={}):
    if card not in cache:
        cache[card] = np.asarray(Image.open(CARDS/f"{card}.png").convert("L"), dtype=np.float64)
    paper = gfx_credits.PAPER[0]
    return np.rint(paper + (cache[card]-paper)*strength/STEPS)


def planned(movie):
    """The original movie with every frame of the plan encoded into it."""
    movie = bytearray(movie)
    found = frames(movie)
    done = {}
    plan = fades()
    for frame, (card, strength) in plan.items():
        sectors = found[frame]
        key = card, strength, len(sectors)
        if key not in done:
            done[key] = encode(card_image(card, strength), len(sectors)*DATA)
        write_frame(movie, sectors, done[key])
    print(f"{len(plan)} credits frames encoded ({len(done)} distinct)")
    return movie


def insert(path):
    path.write_bytes(planned(path.read_bytes()))


def raw_sectors(movie, sectors):
    """2352-byte sectors, which is what ffmpeg's STR reader wants."""
    sync = b"\0" + b"\xff"*10 + b"\0"
    return b"".join(sync + b"\0\x02\0\x02" + movie[p:p+SECTOR] for p in sectors)


def decode(movie):
    """Every video frame as grey 320x240 arrays, decoded by ffmpeg."""
    work = ROOT / "work/credits"
    work.mkdir(parents=True, exist_ok=True)
    source = work / "video.str"
    found = frames(movie)
    source.write_bytes(raw_sectors(movie, [p for n in sorted(found) for p in found[n]]))
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "psxstr", "-i", source, "-map", "0:v", "-fps_mode", "passthrough",
                          "-vf", "scale=in_range=full:out_range=full", "-pix_fmt", "gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True, stdin=subprocess.DEVNULL).stdout
    source.unlink()
    pictures = np.frombuffer(out, np.uint8).reshape(-1, 240, 320)
    require(len(pictures) == len(found), f"ffmpeg decoded {len(pictures)} of {len(found)} frames")
    return pictures


def measure():
    pictures = decode((ROOT/"work/disc/tree/MOV/END.STR").read_bytes())
    cards = sorted(gfx_credits.cards())
    paper = float(np.median(pictures[cards[0][0]]))

    def white(n):  # a text card or its fade, not a photograph
        return np.mean(pictures[n-1] > paper-12) > 0.7

    def ink(n):
        # The paper is shaded a few levels: count only what is clearly darker than it.
        # The film's edge carries black lines, so they are left out too.
        return float(np.clip(paper-12-pictures[n-1][8:232, 8:312].astype(float), 0, None).mean())

    out = {}
    text = [c for c in cards if c[0] != END_CARD]
    for i, (start, end) in enumerate(text):
        full = ink((start+end)//2)
        for n in range(start, end+1):
            out[n] = start, STEPS
        # The fades run outwards until the ink stops falling, a photograph shows, or the next card takes over.
        for edge, step, limit in ((start-1, -1, text[i-1][1] if i else 0),
                                  (end+1, 1, text[i+1][0] if i+1 < len(text) else len(pictures))):
            n, last = edge, 1.0
            while n != limit and white(n):
                share = min(ink(n)/full, 1.0)
                if share > last+0.02 or n in out:
                    break
                strength = round(share*STEPS)
                if not strength:  # blank paper: the original frame stays
                    break
                out[n] = start, strength
                n, last = n+step, share
    for n in range(END_FROM+1, len(pictures)+1):
        out[n] = END_CARD, min(STEPS, round((n-END_FROM)*STEPS/32))
    FADES.write_text("frame\tcard\tstrength\n" + "".join(f"{n}\t{c}\t{s}\n" for n, (c, s) in sorted(out.items())),
                     encoding="utf-8", newline="\n")
    print(f"{len(out)} frames in {FADES.relative_to(ROOT)}; paper level {paper}")


def movie_from_image(image):
    """END.STR cut out of a built BIN (2352-byte sectors), found by its ISO 9660 record."""
    data = Path(image).read_bytes()
    at = data.find(b"END.STR;1") - 33
    require(at >= 0, "no END.STR in the image")
    lba, = struct.unpack_from("<I", data, at+2)
    size, = struct.unpack_from("<I", data, at+10)
    return b"".join(data[(lba+n)*2352+16:(lba+n)*2352+2352] for n in range(size//2048))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["measure", "decode"])
    parser.add_argument("image", nargs="?")
    parser.add_argument("out", nargs="?")
    parser.add_argument("--frames", default="")
    args = parser.parse_args()
    if args.command == "measure":
        measure()
        return
    pictures = decode(movie_from_image(args.image))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for n in map(int, args.frames.split(",")):
        Image.fromarray(pictures[n-1]).save(out/f"f{n:06}.png")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
