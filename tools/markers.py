"""Phase 5 probe disc. Never writes to script/ or to the original disc tree."""
import re
import struct
import subprocess
from dataclasses import replace

import latin
from pal_text import (ROOT, SN_TABLE, SECTOR, battle_fields, exe_fields, jp_table,
                      require, scenarios)


def tag(n):
    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return (tag(n//36) if n >= 36 else "") + alphabet[n % 36]


def sample(label, length):
    if length < len(label)+2:
        return label[:length].ljust(length)
    return (f"[{label}] The quick brown fox jumps over a lazy dog." * 10)[:length].rstrip().ljust(length, "W")


def group(f):
    if f.box == "config":
        help_text = any(0x8008e0bc <= int(p, 16) <= 0x8008e0e0 for p in f.refs)
        return "config-help" if help_text else "config-key"
    if f.box == "save":
        return "card-format" if f.id.endswith("10784") else "card-prompt"
    if f.box in ("character", "party-short", "stats"):
        return "party"
    if f.box in ("target", "enemy"):
        return "target"
    if f.box in ("battle", "cooking", "description", "scroll", "ailment-message"):
        return "combat"
    if f.box in ("spell", "element", "ailment", "party-long", "summon", "enemy-suffix"):
        return "insert"
    return {"scenario": "story", "system": "dialogue", "recipe": "dialogue"}.get(f.box, f.box)


def limits():
    rows = (ROOT/"docs/boxes.tsv").read_text("utf8").splitlines()
    return {k: int(n) for k, _, n, *_ in (l.split("\t") for l in rows if l and not l.startswith("#"))}


def drawn(text):
    text = re.sub(r"\{(?:nl|wait|reset|page)\}", "\n", text)
    text = re.sub(r"\{(?:callback:\w+|color\d+)\}", "", text)
    sizes = {"target": 18, "actor": 18, "item": 12, "status": 8, "element": 8,
             "spell": 10, "number": 14, "var": 16, "heart": 2}
    text = re.sub(r"\{(\w+)(?::\w+)?\}", lambda m: "W"*sizes[m[1]], text)
    return text.replace("%s", "W"*12)


def marker(field, jp, n, widths):
    sn = field.box == "scenario"
    label = tag(n).zfill(3 if sn else 2)
    if field.id.startswith("BATTLE"):
        label = "B"+label
    if field.box == "enemy-suffix":
        # Indexed by letter, two bytes per entry.
        return " A B C D E"
    if field.box == "card-title":
        return "ＰＡＬ：Ｎ１　" + "　"*12
    if group(field) == "card-format":
        return "%s/L%s"
    limit = widths[group(field)]
    if field.box == "choice":
        return sample(label, limit)
    if sn:
        # Each line is a separate operand. Preserve control flow, including
        # callback operands and all symbol relocations.
        tokens = re.findall(r"\{[^}]+\}", jp)
        width = limit
        width -= sum(16 if t.startswith("{var:") else 2 if t == "{heart}" else 0 for t in tokens)
        prefix = "".join(t for t in tokens if t.startswith("{callback:"))
        suffix = "".join(t for t in tokens if not t.startswith("{callback:"))
        return prefix + sample(label, width) + suffix
    if field.box in ("spell", "element", "party-long", "party-short", "equipment", "stats"):
        # 31300(-1) stops at a *double* space. Terminate in the slot.
        size = min(field.size-2, limit, 8 if field.box == "element" else 10)
        return sample(label, size) + "　"*((field.size-size)//2)
    # Preserve framing, inline controls and printf arguments in static pools.
    parts = re.split(r"(\{(?:nl|wait|reset|page)\})", jp)
    for i in range(0, len(parts), 2):
        line = re.split(r"(\{[^}]+\}|%s)", parts[i])
        available = limit - len(drawn("".join(line[1::2])))
        for j in range(0, len(line), 2):
            size = len(line[j].encode("cp932"))
            if field.id.startswith("BATTLE:") and size > available:
                # Part indexes rely on the original NUL runs. Split an
                # overlong probe without changing its total encoded length.
                first = max(0, available-1)
                line[j] = sample(label, first) + "{nl}" + sample(label, size-first-1)
            else:
                line[j] = sample(label, min(size, max(0, available)))
            available -= len(line[j])
        parts[i] = "".join(line)
    return "".join(parts)


def patch(folder):
    tree = folder/"tree"
    exe_path = tree/"SLPS_003.46"
    battle_path = tree/"BATTLE.B"
    archive_path = tree/"A/SN.A"
    exe = bytearray(exe_path.read_bytes())
    battle = bytearray(battle_path.read_bytes())
    archive = archive_path.read_bytes()
    tables = [jp_table(), jp_table(True)]
    widths = limits()
    records = []

    def encode(f, data, n, sn=False):
        raw = bytes(data[f.offset:f.offset+f.size])
        if f.data:
            return raw
        table = tables[sn]
        jp, _ = table.decode(raw, length=len(raw))
        en = marker(f, jp, n, widths)
        value = b"".join(table.encode(t) if t.startswith("{") else t.encode("cp932")
                         for t in re.findall(r"\{[^}]+\}|[^{}]+", en))
        require(len(value) <= f.size if not sn else len(value) < 256, f"{f.id}: {value!r}")
        if not sn and len(value) < f.size:
            require(not f.id.startswith("BATTLE:"), f"{f.id}: would shift NUL run")
            require(not f.fixed or f.box == "ailment-message", f"{f.id}: short fixed field")
            value = value.ljust(f.size, b"\0")
        records.append((f, jp, en, value))
        return value

    for data, fields in ((exe, exe_fields(exe)),
                         (battle, [f for _, group in battle_fields(battle) for f in group])):
        for n, f in enumerate(fields):
            data[f.offset:f.offset+f.size] = encode(f, data, n)

    rebuilt = bytearray()
    peak = count = 0
    for idx, (name, fields) in enumerate(scenarios(exe, archive)):
        pos = SN_TABLE+24*idx+16
        sector, size = struct.unpack_from("<II", exe, pos)
        cursor = sector*SECTOR
        end = cursor+size
        code = cursor+9
        ops = struct.unpack_from(">I", archive, cursor+1)[0]
        operands = code+ops
        start = len(rebuilt)
        pool = 0
        for f in fields:
            # String, integer, call 6 = one row in a selectable list.
            if any(archive[code+i+1:code+i+3] == b"\x0f\x4a" and
                   struct.unpack_from("<I", archive, operands+4*(i+2))[0] == 6
                   for i in f.refs):
                f = replace(f, box="choice")
            value = encode(f, archive, count, True)
            count += 1
            rebuilt.extend(archive[cursor:f.offset])
            rebuilt.extend(value)
            cursor = f.offset+f.size
            pool += len(value)+1
        require(pool < 0x3400, f"{name}: string arena full")
        peak = max(peak, pool)
        rebuilt.extend(archive[cursor:end])
        struct.pack_into("<II", exe, pos, start//SECTOR, len(rebuilt)-start)
        rebuilt.extend(b"\xff"*(-len(rebuilt) % SECTOR))
    require(sum(len(fs) for _, fs in scenarios(exe, rebuilt)) == count, "lost SN records")
    latin.font(exe)
    latin.menu_font(tree/"_BATTLE.P")
    exe_path.write_bytes(exe)
    battle_path.write_bytes(battle)
    archive_path.write_bytes(rebuilt)
    for name in ("widths.bin", "icons.bin"):
        (folder/name).write_bytes(b"")  # armips opens these even though the marker build skips that block
    subprocess.run([ROOT/"tools/armips/armips.exe", ROOT/"tools/english.asm", "-erroronwarning"],
                   cwd=folder, check=True, stdin=subprocess.DEVNULL)
    print(f"{len(records)} probes, peak scenario pool {peak}/13312 bytes")
    return records
