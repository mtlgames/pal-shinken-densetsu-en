"""Pal's original script layouts. All offsets refer to the unpacked source files."""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import re
import struct

from tbl import Table

ROOT = Path(__file__).resolve().parents[1]
BASE = 0x8000F800
SN_TABLE = 0x800A0860 - BASE
SN_COUNT = 876
SECTOR = 2048


def require(ok, message):
    if not ok:
        raise ValueError(message)


def jp_table(scenario=False):
    lines = (ROOT / "tbl/jp.tbl").read_text(encoding="utf8").splitlines()
    if scenario:
        lines.append("24={var:4}")
    for i in range(0x21, 0x7F):
        if i != 0x24 or not scenario:
            lines.append(f"{i:02X}={chr(i)}")
    for i in range(0x8140, 0x8397):
        try:
            glyph = i.to_bytes(2, "big").decode("cp932")
        except UnicodeDecodeError:
            continue
        lines.append(f"{i:04X}={glyph}")
    return Table(lines)


@dataclass(frozen=True)
class Field:
    id: str
    offset: int
    size: int
    box: str
    refs: tuple = ()
    fixed: int | None = None
    data: str = ""


def scenarios(exe, archive):
    """Walk every symbol and string, including internal IDs and zero-string files."""
    cursor = 0
    names = set()
    for n in range(SN_COUNT):
        name, sector, size = struct.unpack_from("<16sII", exe, SN_TABLE + 24*n)
        name = name.partition(b"\0")[0].decode("ascii")
        require(re.fullmatch(r"[A-Z0-9_]+\.BIN", name) and name not in names, f"bad scene {name}")
        names.add(name)
        start = sector * SECTOR
        end = start + size
        cursor_next = (end + SECTOR - 1) // SECTOR * SECTOR
        require(start == cursor and end <= len(archive) and archive[start] == 0x1A,
                f"{name}: invalid archive layout")
        require(archive[end:cursor_next] == b"\xff" * (cursor_next-end), f"{name}: sector padding")
        cursor = cursor_next
        count, symbols = struct.unpack_from(">II", archive, start+1)
        code = start + 9
        p = code + 5*count
        for _ in range(symbols):
            z = archive.index(0, p, end)
            require(archive[p:z].isascii(), f"{name}: non-ASCII symbol")
            p = z + 6
        # Each PUSH string instruction owns exactly one relocation.
        remaining = {i for i, op in enumerate(archive[code:code+count]) if op == 0x10}
        fields = []
        while p < end:
            sid = f"SN:{name}:{len(fields)}"
            pos = p
            z = archive.index(0, p, end)
            raw = archive[pos:z]
            p = z + 1
            refs = []
            while True:
                require(p+4 <= end, f"{sid}: missing relocation")
                word, = struct.unpack_from(">I", archive, p)
                p += 4
                if word == 0xFFFFFFFF:
                    break
                index = word & 0x7FFF
                require(word <= 0xFFFF and index in remaining, f"{sid}: invalid relocation {word:#x}")
                refs.append(index)
                remaining.remove(index)
                if word & 0x8000:
                    break
            reason = ""
            if raw.isascii():
                reason = "internal ID" if raw.decode("ascii").isprintable() else "control only"
                if not raw:
                    reason = "empty"
            elif raw == "海賊船移動時".encode("cp932"):
                reason = "developer note"
            fields.append(Field(sid, pos, len(raw), "scenario", tuple(refs), data=reason))
        require(p == end and not remaining, f"{name}: missing operands or unparsed bytes")
        yield name, fields
    require(cursor == len(archive), "trailing scenario sectors")


BATTLE_SIZES = (3164, 3700, 18668, 3216, 3168, 4512)


def battle_fields(battle):
    require(int.from_bytes(battle[:4], "little") == len(battle)-4, "BATTLE.B length")
    parts = battle[4:].split(b"\xff"*4)
    require(tuple(map(len, parts)) == BATTLE_SIZES, "BATTLE.B section boundaries")
    start = 4
    for part, count in enumerate((60, 120, 446)):
        block = parts[part]
        p = 0
        fields = []
        while p < len(block):
            z = block.index(0, p)
            require(z > p, f"empty battle record at {start+p:#x}")
            reason = "battle marker" if block[p:z] == b"\x01" else ""
            fields.append(Field(f"BATTLE:{part}:{len(fields)}", start+p, z-p, "battle", data=reason))
            p = z+1
            while p < len(block) and p % 4 and block[p] == 0:
                p += 1
        require(len(fields) == count, f"BATTLE part {part}: expected {count} records")
        yield part, fields
        start += len(block)+4
    # Part 3 is one newline-framed table, not a sequence of C strings.
    block = parts[3]
    require(block[::17] == b"\n"*190 and block[189*17:] == b"\n\0\0", "enemy name framing")
    fields = []
    for i in range(189):
        pos = start + 17*i + 1
        raw = battle[pos:pos+16]
        require(b"\0" not in raw and b"\n" not in raw, f"enemy name {i}")
        reason = "padding" if raw == b"\x81@"*8 else ""
        fields.append(Field(f"BATTLE:3:{i}", pos, 16, "enemy", fixed=16, data=reason))
    yield 3, fields


# Addresses below omit the common 0x80000000. Each block gives the first
# byte and the last string's NUL address. Only zero alignment fill may intervene.
POOLS = (
    (0x10448, 0x104AD, "recipe"),
    (0x104C4, 0x104E4, "summon"),
    (0x10500, 0x10552, "system"),
    (0x10554, 0x106B0, "location"),
    (0x106CC, 0x106F2, "card-title"),
    (0x10730, 0x10AEE, "save"),
    (0x10E20, 0x10E5D, "dialogue"),
    (0x10EC8, 0x11B3E, "item"),
    (0x11B40, 0x11B61, "system"),
    (0x11B88, 0x11B91, "target"),
    (0x11BD8, 0x11CFA, "battle"),
    (0x11D18, 0x11D2E, "system"),
    (0x11DA8, 0x11DD6, "system"),
    (0x12880, 0x12996, "config"),
    (0x129C8, 0x12B32, "battle"),
    (0x12BCC, 0x12C24, "battle"),
    (0x12C80, 0x12CE5, "battle"),
    (0x12DB8, 0x12DC8, "dialogue"),
    (0x87527, 0x8752B, "system"),
    (0x89BEC, 0x8A018, "effect"),
    (0x8A4B0, 0x8A722, "battle"),
    (0x8AAE0, 0x8AE22, "battle"),
    (0x8AE84, 0x8AF25, "battle"),
    (0x8B558, 0x8B562, "enemy-suffix"),
    (0x8BFF8, 0x8C021, "battle"),
    (0x8C054, 0x8C090, "battle"),
    (0x8C238, 0x8C392, "scroll"),
    (0x8D8B8, 0x8E053, "dialogue"),
    (0x8E0A0, 0x8E0BA, "config"),
    (0x8E5C4, 0x8FFA0, "battle"),
    (0x90498, 0x90E9A, "cooking"),
    (0x90E9C, 0x91ABF, "description"),
    (0x91B20, 0x91C83, "battle"),
    (0xB71E8, 0xB71EE, "summon"),
    (0xB7240, 0xB7256, "character"),
    (0xB738C, 0xB755C, "item"),
    (0xB75C0, 0xB75C6, "system"),
    (0xB7694, 0xB7696, "system"),
    (0xB7894, 0xB78B0, "config"),
    (0xB78D4, 0xB78D8, "counter"),
    (0xB7958, 0xB7962, "battle"),
)

# Start, count, stride, label. A nonempty separator follows each field.
FIXED = (
    (0x8A73C, 30, 31, "ailment-message", b"\0"),
    (0x8AF54, 12, 12, "spell", b""),
    (0x8AFE4, 1, 8, "spell", b""),
    (0x8B08D, 10, 19, "party-long", b"\n"),
    (0x8B14D, 12, 13, "party-short", b"\n"),
    (0x8B5B0, 3, 9, "ailment", b""),
    (0x8B5CC, 7, 10, "element", b""),
    (0x8B612, 1, 4, "element", b""),
    (0x8E0E4, 8, 17, "equipment", b"\0"),
    (0x8E2D0, 13, 17, "stats", b"\0"),
    (0x8E3B0, 3, 16, "equipment", b""),
)

# Every word in these lists must resolve to an extracted start or a known null.
POINTERS = (
    (0x104E8, 6, 4), (0x88CE4, 30, 12), (0x89198, 285, 8),
    (0x8A01C, 60, 4), (0x8A724, 6, 4), (0x8AE24, 24, 4),
    (0x8AF2C, 10, 4), (0x8C394, 6, 4), (0x8E054, 8, 4),
    (0x8E0BC, 10, 4), (0x91C84, 13, 4), (0xB7264, 1, 4), (0xB7A28, 1, 4),
)


def exe_fields(exe):
    ptrs = defaultdict(list)
    for start, count, stride in POINTERS:
        for i in range(count):
            addr = 0x80000000 + start + i*stride
            target, = struct.unpack_from("<I", exe, addr-BASE)
            if target:
                ptrs[target].append(f"0x{addr:08X}")

    def field(pos, raw, box, fixed=None):
        ram = BASE + pos
        reason = ""
        if ram == 0x80087527:
            reason = "scenario symbol table"
        elif ram == 0x8008E358:
            reason = "status name scratch"
        elif ram == 0x800B7960:
            reason = "target macro only"
        elif not raw.replace(b"\x81@", b""):
            reason = "padding"
        elif box in ("stats", "counter") and not re.sub(rb"\x82O|\x81[@^]", b"", raw):
            reason = "numeric template"
        return Field(f"SLPS:0x{ram:08X}", pos, len(raw), box, tuple(ptrs.pop(ram, [])), fixed, reason)

    result = []
    for start, stop, box in POOLS:
        p = start-0xF800
        last = stop-0xF800
        while True:
            z = exe.index(0, p, last+1)
            require(z > p, f"empty SLPS string at {BASE+p:#x}")
            result.append(field(p, exe[p:z], box))
            if z == last:
                break
            p = (z+4) & ~3
            require(p <= last and not any(exe[z:p]), f"SLPS alignment at {BASE+z:#x}")
    for start, count, stride, box, sep in FIXED:
        p = start-0xF800
        if sep == b"\n":
            require(exe[p-1] == 10, f"{box}: no leading newline")
        for _ in range(count):
            record = exe[p:p+stride]
            require(len(record) == stride and record.endswith(sep), f"{box}: framing at {BASE+p:#x}")
            raw = record[:stride-len(sep)]
            limit = len(raw)
            if box == "ailment":
                # NUL followed by full-width space padding in a nine-byte slot.
                raw, _, padding = record.partition(b"\0")
                require(len(raw) <= 8 and padding == b"\x81@"*((8-len(raw))//2), "ailment pad")
                limit = 8
            require(b"\0" not in raw, f"{box}: unexpected NUL at {BASE+p:#x}")
            result.append(field(p, raw, box, limit))
            p += stride
    require(not ptrs, f"unresolved SLPS pointers: {dict(ptrs)}")
    return sorted(result, key=lambda field: field.offset)
