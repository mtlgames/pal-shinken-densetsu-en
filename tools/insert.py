"""The English build: insert messages/, script/SLPS, script/BATTLE, the fonts, the redraws and the engine hooks
into an unpacked disc tree (tools/build.py calls patch()). Never writes to script/ or to the original disc tree.

Layout rules live in fit.py, menufont.py and palscript.py; tools/batches.py lints the text with the same ones.
"""
import hashlib
import json
import re
import struct
import subprocess

import fit
import gfx
import latin
import menufont
import palscript
import strvideo
from pal_text import BASE, ROOT, SECTOR, SN_TABLE, jp_table, require, scenarios

# Retired katakana bitmaps of FONTX2 before the scenario read buffer (english.asm, 800B6100): moved strings.
FREE = (0x800B5B76, 0x800B6100)
ARENA = 0x3400
BREAKS = r"((?:\{(?:wait|reset|page)\})+)"
FULL = b"\x81\x40"  # full-width space
YEN = 0x5C
YEN_ART = "514a7c4a51"  # columns, like latin.ART
MENU_YEN = "#...# .#.#. ##### ..#.. ##### ..#.. ..#..".split()
INLINE = ("insert", "target", "enemy", "location", "name", "config-key", "card-title", "card-format")


def load(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))


def encode(table, text):
    """ASCII and the game's control codes; the yen sign takes the backslash's byte."""
    parts = []
    for token in re.findall(r"\{[^}]*\}|￥|[^{￥]+", text):
        parts.append(bytes([YEN]) if token == "￥" else table.encode(token))
    return b"".join(parts)


def wrapped(text, cols, lead=0):
    """Break each window page into lines that fit, keeping the breaks already there.

    lead: cells the game has already written on the first row.
    """
    out = []
    for i, part in enumerate(re.split(BREAKS, text)):
        if i % 2 or not part:
            out.append(part)
            continue
        lines = []
        for n, line in enumerate(part.split("{nl}")):
            ahead = lead if i == n == 0 else 0
            lines.append("{nl}".join(fit.wrap(line, cols, ahead)) if fit.size(line) + ahead > cols else line)
        out.append("{nl}".join(lines))
    return "".join(out)


def message(table, entry):
    """The bytes of one executable string that the game shows in the dialogue window."""
    text = palscript.assembled(entry, entry["en"])
    ailment = entry["box"] == "ailment-message"
    group = palscript.group_name(entry)
    if group == "curio":
        return encode(table, "{nl}".join(palscript.curio(text)))
    if ailment or group not in fit.PIXELS and group not in INLINE and not entry["max"]:
        text = wrapped(text, palscript.columns(entry), palscript.lead(entry))
    return encode(table, "{nl}" + text if ailment else text)


def operands(unit, speaker, count):
    """The text of each of a box's operands, top line first."""
    lines = [speaker] if speaker else []
    if unit["box"] == "choice":
        lines.append(unit["en"])
    else:
        for i, part in enumerate(re.split(BREAKS, unit["en"])):
            if i % 2:
                lines[-1] += part
            elif part:
                lines += wrapped(part, fit.COLS).split("{nl}")
    joined = [line + ("" if n == len(lines)-1 or re.search(BREAKS + "$", line) else "{nl}")
              for n, line in enumerate(lines)]
    if len(joined) > count:
        joined[count-1:] = ["".join(joined[count-1:])]
    joined[-1] += unit["post"]
    joined[0] = unit["pre"] + joined[0]
    return joined + [""]*(count-len(joined))


def speaker_names():
    """scene, Japanese label -> the English label the build shows there."""
    speakers = {u["jp"]: u["en"] for u in load("messages/_speakers.json")}
    local = {}
    for line in (ROOT/"messages/speaker_scenes.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        jp, scenes, en, *_ = line.split("\t")
        local.update({(jp, scene): en for scene in scenes.split("|")})
    return lambda scene, jp: jp and local.get((jp, scene), speakers[jp])


def scenario_text():
    """{(scene, operand): bytes} for every translated scenario operand."""
    table = jp_table(True)
    speaker = speaker_names()
    out = {}
    for path in sorted((ROOT/"messages").glob("*.json")):
        if path.stem == "_speakers":
            continue
        for unit in json.loads(path.read_text(encoding="utf-8")):
            require(unit["en"], f"{unit['id']}: no English")
            for ref in unit["refs"]:
                scene, span = ref.split(":")
                top, last = map(int, span.split("-"))
                name = speaker(scene, unit["speaker"])
                box = b""
                for n, text in enumerate(operands(unit, name, top-last+1)):
                    value = encode(table, text)
                    require(len(value) < 256, f"{ref}: operand over the 256-byte read buffer")
                    out[scene, top-n] = value
                    box += value
                window(ref, box, unit["en"])
    return out


def scenario_archive(exe, archive):
    """Rebuild A/SN.A: one pool record per distinct text, since a record shared by two boxes may need two."""
    text = scenario_text()
    used = set()
    rebuilt = bytearray()
    peak = (0, "")
    members = list(scenarios(exe, archive))
    for index, (name, fields) in enumerate(members):
        pos = SN_TABLE + 24*index + 16
        sector, size = struct.unpack_from("<II", exe, pos)
        base = sector*SECTOR
        end = base+size
        head = fields[0].offset if fields else end
        start = len(rebuilt)
        rebuilt += archive[base:head]
        pool = 0
        for field in fields:
            raw = archive[field.offset:field.offset+field.size]
            groups = {}
            for ref in field.refs:
                key = name[:-4], ref
                require(field.data or key in text, f"{field.id}: operand {ref} has no English")
                if key in text:
                    used.add(key)
                groups.setdefault(text.get(key, raw), []).append(ref)
            for value, refs in groups.items() or [(raw, [])]:
                words = [*refs[:-1], refs[-1] | 0x8000] if refs else [0xFFFFFFFF]
                rebuilt += value + b"\0" + struct.pack(f">{len(words)}I", *words)
                pool += len(value)+1
        require(pool < ARENA, f"{name}: {pool} bytes of strings, the arena holds {ARENA}")
        peak = max(peak, (pool, name))
        struct.pack_into("<II", exe, pos, start//SECTOR, len(rebuilt)-start)
        rebuilt += b"\xff"*(-len(rebuilt) % SECTOR)
    require(used == set(text), f"{len(set(text)-used)} translated operands not found in SN.A")
    require(len(list(scenarios(exe, rebuilt))) == len(members), "rebuilt SN.A does not parse")
    print(f"{len(text)} scenario operands, largest scene pool {peak[0]}/{ARENA} bytes ({peak[1]})")
    return rebuilt


def terminated(value, size):
    """A fixed name for the reader that stops at a full-width space (80031300, mode -1), filling its slot."""
    pad = size-len(value)
    if pad == 1:  # the reader stops at a NUL too
        return value + b"\0"
    require(pad >= 0, f"{value!r}: over {size} bytes")
    return value + FULL*(pad//2) + b" "*(pad % 2)


def right_aligned(text, value, size):
    """Equipment names end at the right edge of their eight-cell column, as the Japanese do."""
    gap = max(64-menufont.width(text), 0)
    wide, narrow = gap//8, gap % 8 // 3
    while 2*wide + narrow + len(value) > size:
        if narrow:
            narrow -= 1
        else:
            wide -= 1
    return (FULL*wide + b" "*narrow + value).ljust(size, b"\0")


def window(ident, value, text):
    """One load of the dialogue window must decode inside its buffer."""
    length = fit.loaded(value, text)
    require(length < fit.LOAD, f"{ident}: up to {length} halfwords in one window load, {fit.LOAD-1} fit")


class Writes:
    """Every write the build intends into the executable: the phase 7 check reads each one back (romdiff.py)."""
    def __init__(self, original):
        self.original = bytes(original)
        self.log = []
        self.pointers = []  # moved strings: id, pointer words, assigned address, text

    def add(self, start, new, writer):
        old = self.original[start:start+len(new)]
        self.log.append([start, old.hex(), bytes(new).hex(), writer])

    def stage(self, before, after, writer):
        """Record the runs of bytes one stage changed."""
        require(len(before) == len(after), f"{writer}: the executable changed size")
        start = None
        for i in range(len(after)+1):
            changed = i < len(after) and before[i] != after[i]
            if changed and start is None:
                start = i
            elif not changed and start is not None:
                self.add(start, after[start:i], writer)
                start = None


def exe_text(exe, writes):
    table = jp_table()
    entries = load("script/SLPS/SLPS.json")
    moved = []
    for e in entries:
        if e["status"] == "data":
            continue
        ident, box, pos, size = e["id"], e["box"], e["offset"], e["size"]
        require(e["en"], f"{ident}: no English")
        text = e["en"]
        if box == "card-title":
            # The BIOS card manager reads Shift-JIS only. The game rewrites the slot digit in the sixth character.
            value = "ＰＡＬ：Ｆ１　".encode("cp932").ljust(size, b"\x40")
            value = value[:14] + FULL*((size-14)//2)
        elif ident == "SLPS:0x80010784":
            value = "Ｌｖ%s".encode("cp932")  # english.asm passes the level alone
        elif box == "enemy-suffix":
            value = "".join(" "+c for c in text).encode("ascii")
        else:
            value = message(table, e)
        slot = size + (-(size+1)) % 4
        if box == "item" and len(value) % 2:
            value += b" "  # the list builder pads names in pairs up to 16 bytes
        if box in ("spell", "element", "party-long", "party-short"):
            slot, value = size, terminated(value, size)
        elif box == "ailment":
            require(len(value) <= 8, f"{ident}: too long")
            slot, value = 9, (value + b"\0" + FULL*4)[:8] + b"\0"
        elif box == "equipment" and e["max"]:
            slot, value = size, right_aligned(text, value, size)
        elif e["max"]:
            slot = e["max"]
        require(box != "item" or len(value) <= 16, f"{ident}: {value!r} over 16 bytes")
        window(ident, value, text)
        if len(value) <= slot:
            exe[pos:pos+slot] = value.ljust(slot, b"\0")
            writes.add(pos, value.ljust(slot, b"\0"), ident)
        else:
            require(e["ptr"] and not e["max"], f"{ident}: {len(value)} bytes in a slot of {slot}")
            moved.append((e, value))
    relocate(exe, moved, writes)


def relocate(exe, moved, writes):
    """Put strings that outgrew their slots into the retired font, and repoint their pointer words."""
    free = [list(FREE)]
    for e, _ in moved:  # their own slots become room for others
        start = BASE + e["offset"]
        free.append([start, start + e["size"] + 1 + (-(e["size"]+1)) % 4])
    free.sort()
    merged = [free[0]]
    for start, end in free[1:]:
        if start == merged[-1][1]:
            merged[-1][1] = end
        else:
            merged.append([start, end])
    for e, _ in moved:
        check_only_pointers(exe, BASE + e["offset"], {int(p, 16) for p in e["ptr"]}, e["id"])
    bounds = [tuple(r) for r in merged]  # the loop below moves each range's start forward
    for start, end in merged:
        exe[start-BASE:end-BASE] = bytes(end-start)
    for e, value in sorted(moved, key=lambda m: -len(m[1])):
        need = (len(value)+4) & ~3
        best = min((r for r in merged if r[1]-r[0] >= need), key=lambda r: r[1]-r[0], default=None)
        require(best, f"{e['id']}: no room left to move it to")
        exe[best[0]-BASE:best[0]-BASE+len(value)] = value
        for p in e["ptr"]:
            struct.pack_into("<I", exe, int(p, 16)-BASE, best[0])
            writes.add(int(p, 16)-BASE, struct.pack("<I", best[0]), f"{e['id']} pointer")
        writes.pointers.append([e["id"], e["ptr"], best[0], value.hex()])
        best[0] += need
    spare = sum(e-s for s, e in merged)
    for start, end in bounds:
        writes.add(start-BASE, exe[start-BASE:end-BASE], "moved strings")
    print(f"{len(moved)} executable strings moved, {spare} bytes spare")


def check_only_pointers(exe, address, pointers, ident):
    """A moved string must be reached through its pointer words alone: no other word, no lui/addiu, no $gp offset."""
    for pos in range(0x800, len(exe)-3, 4):
        word, = struct.unpack_from("<I", exe, pos)
        require(word != address or BASE+pos in pointers, f"{ident}: also pointed at from {BASE+pos:#x}")
    gp = address - 0x800B6E60
    low = address & 0xFFFF
    high = (address + 0x8000) >> 16
    code = struct.unpack_from(f"<{(0x80082CE0-0x80013C00)//4}I", exe, 0x80013C00-BASE)
    for i, word in enumerate(code):
        op, rs, rt, imm = word >> 26, word >> 21 & 31, word >> 16 & 31, word & 0xFFFF
        if op == 9 and rs == 28:
            require(imm != gp & 0xFFFF or not -0x8000 <= gp < 0x8000, f"{ident}: $gp reference in code")
        if op == 15 and imm == high:
            for later in code[i+1:i+8]:
                o, s, value = later >> 26, later >> 21 & 31, later & 0xFFFF
                if o == 15 and later >> 16 & 31 == rt:  # the register now holds another address
                    break
                require(not (s == rt and value == low and o in (9, 32, 36)), f"{ident}: lui/addiu reference in code")


def battle_text(data):
    """Sections are found by their FFFFFFFF delimiters and messages by counting NUL-terminated strings, and the
    loader takes its buffer's size from the file: parts 0-2 are rebuilt at any length."""
    table = jp_table()
    parts = data[4:].split(b"\xff"*4)
    for e in load("script/BATTLE/3.json"):
        if e["status"] == "data":
            continue
        require(e["en"], f"{e['id']}: no English")
        value = encode(table, e["en"])
        require(len(value) <= 16, f"{e['id']}: over 16 bytes")
        at = e["offset"] - (4 + sum(len(p)+4 for p in parts[:3]))
        pad = 16-len(value)
        parts[3] = parts[3][:at] + value + FULL*(pad//2) + b" "*(pad % 2) + parts[3][at+16:]
    for part in (0, 1, 2):
        entries = load(f"script/BATTLE/{part}.json")
        block = bytearray()
        for e in entries:
            if e["status"] == "data":
                value = data[e["offset"]:e["offset"]+e["size"]]
            else:
                require(e["en"], f"{e['id']}: no English")
                value = encode(table, wrapped(e["en"], fit.COLS))
                # 800308d8 expands the message into a 128-byte buffer.
                longest = len(value) + sum(16*value.count(k.encode("cp932")) for k in "敵味")
                require(longest < 128, f"{e['id']}: {longest} bytes expanded")
                window(e["id"], value, e["en"])
            block += value + b"\0"  # no alignment: the reader walks bytes
        parts[part] = bytes(block) + bytes(-len(block) % 4)  # the stat tables behind stay word-aligned
    body = (b"\xff"*4).join(parts)
    return struct.pack("<I", len(body)) + body


def fonts(exe):
    """Dialogue font: latin.py with a yen sign in the backslash's slot."""
    latin.font(exe)
    columns = bytes.fromhex(YEN_ART)
    bitmap = bytearray(24)
    for y in range(12):
        if y >= 1:
            bitmap[2*y] = sum(((c >> (y-1)) & 1) << (7-x) for x, c in enumerate(columns))
    start = 0x800B3AEE - BASE + (63+125+63 + YEN-32)*24
    exe[start:start+24] = bitmap


def menu_glyph(code):
    """Eight-pixel rows of one menu character, proportional letters flush left. The capitals fill rows 3 to 9 of the 12, so
    they stand in the middle of bars and plates as the Japanese does; a descender takes the last two."""
    rows = MENU_YEN if code == YEN else menufont.TABLE.get(chr(code))
    if rows is None:
        masks = list(latin.rows(code))[1:]
    else:
        masks = [sum(0x80 >> x for x, ink in enumerate(row) if ink == "#") for row in rows]
    while masks and not masks[-1]:
        masks.pop()
    require(len(masks) <= 9, f"menu glyph {code:02X} is too tall")
    return ([0]*3 + masks + [0]*12)[:12]


def menu_font(tim):
    """Write the ASCII glyphs into the menu atlas (4bpp, 256 wide, 8x12 cells, 32 a row, from '!')."""
    out = bytearray(tim)
    for code in range(33, 127):
        y, x = divmod(code-33, 32)
        for line, mask in enumerate(menu_glyph(code)):
            pos = 544 + (y*12+line)*128 + x*4
            struct.pack_into("<I", out, pos, sum(((mask >> (7-i)) & 1) << (4*i) for i in range(8)))
    return bytes(out)


# What goes on top of a redraw before it is packed: the menu glyphs live in the badge atlas.
EXTRA = {"badges": menu_font}


def icon_table():
    """old u, v -> u, v, w, h of each word sprite (gfx/words.tsv), for english.asm."""
    out = {}
    for line in (ROOT/"gfx/words.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        _, old_u, old_v, _, *new = line.split("\t")
        key, value = (int(old_u), int(old_v)), tuple(map(int, new))
        require(out.setdefault(key, value) == value, f"words.tsv: two words for cell {key}")
    return b"".join(bytes([*key, *value]) for key, value in sorted(out.items())) + b"\xff"*6


def widths_table():
    """Menu advance of ASCII 0x20..0x7E (space first)."""
    return bytes(menufont.width(chr(code)) for code in range(32, 127))


def patch(folder):
    """Patch the unpacked tree. Returns the write log the phase 7 check reads back."""
    tree = folder/"tree"
    exe_path = tree/"SLPS_003.46"
    exe = bytearray(exe_path.read_bytes())
    writes = Writes(exe)
    archive = tree/"A/SN.A"
    rebuilt = scenario_archive(exe, archive.read_bytes())
    archive.write_bytes(rebuilt)
    # scenario_archive() rewrites the scene table inside the executable.
    writes.stage(writes.original, exe, "scene table")
    exe_text(exe, writes)
    before = bytes(exe)
    fonts(exe)
    writes.stage(before, exe, "font")
    battle = tree/"BATTLE.B"
    battle.write_bytes(battle_text(battle.read_bytes()))
    gfx.insert(tree, exe, EXTRA)  # reads the executable only
    exe_path.write_bytes(exe)
    strvideo.insert(tree/"MOV/END.STR")
    (folder/"icons.bin").write_bytes(icon_table())
    (folder/"widths.bin").write_bytes(widths_table())
    subprocess.run([ROOT/"tools/armips/armips.exe", ROOT/"tools/english.asm", "-erroronwarning", "-definelabel", "FINAL", "1"],
                   cwd=folder, check=True, stdin=subprocess.DEVNULL)
    writes.stage(bytes(exe), exe_path.read_bytes(), "english.asm")
    rebuilt = {"A/SN.A", "BATTLE.B", *(path for path, _, _ in gfx.SOURCES.values())}
    return {"exe": writes.log, "pointers": writes.pointers,
            "files": {rel: hashlib.sha1((tree/rel).read_bytes()).hexdigest() for rel in sorted(rebuilt)}}
