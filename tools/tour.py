"""Phase 8 tours: every scenario box of the built disc, shown by the game itself, with the original beside it.

    python -X utf8 tools/tour.py boxes [SCENE ..]    step each scene's boxes and lists (tools/debug/boxes.lua) on
                                                     build/pal_en.cue and on the original; one sheet per 10 stops,
                                                     English left, Japanese right, in work/qa/tour/boxes/
    python -X utf8 tools/tour.py messages            every battle message and system text, and every spell, element and
                                                     party name, in the dialogue window
    python -X utf8 tools/tour.py screens [NAME ..]   menus, battles, title, save, credits, minigames: the routes in SCREENS
    python -X utf8 tools/tour.py play [SCENE ..]     scenes with redrawn pictures and minigames, running by themselves
    python -X utf8 tools/tour.py maps                the town signs, in their maps
    python -X utf8 tools/tour.py strings             build/strings.tsv: one number per translated string (textcover.py)

A box counts as shown when the bytes the game loaded are the ones the script gives for it: the run fails otherwise.
Each distinct text is shown once, in the first scene that has it; boxes with a $variable in every scene.
Runs land in work/qa/run/<en|jp>/<scene>/ and are skipped while the disc, the Lua and the scene's jobs are unchanged.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT/"tools"))
sys.path.append(str(ROOT/"tools/debug"))
from skill import SCRIPTS
sys.path.append(SCRIPTS)
import insert
import scenario_ops
from pal_text import jp_table
from pool import run_pool, run_cmd

EN = ROOT/"build/pal_en.cue"
JP = ROOT/"rom/Pal - Shinken Densetsu (Japan).cue"
RUNS = ROOT/"work/qa/run"
TOUR = ROOT/"work/qa/tour"
COVER = ROOT/"work/qa/cover"
LUA = ROOT/"tools/debug"
PY = [sys.executable, "-X", "utf8"]
WORKERS = 10  # about 65 MB each
VAR = re.compile(rb"\$....", re.S)
PRINT, CALL = 0x16, 0x4A  # opcodes: print the strings on the stack; call symbol n


def units():
    for path in sorted((ROOT/"messages").glob("*.json")):
        if path.stem != "_speakers":
            yield from json.loads(path.read_text(encoding="utf-8"))


def entries():
    """Every translated string outside the scenario: SLPS and BATTLE records."""
    for path in (ROOT/"script/SLPS/SLPS.json", *sorted((ROOT/"script/BATTLE").glob("*.json"))):
        for e in json.loads(path.read_text(encoding="utf-8")):
            if e["status"] != "data":
                yield e


def numbers():
    """id -> the number textcover.py knows it by."""
    ids = [u["id"] for u in units()] + [e["id"] for e in entries()]
    return {ident: 0x100000+n for n, ident in enumerate(ids)}


def write_strings():
    out = ROOT/"build/strings.tsv"
    out.write_text("".join(f"{i}\t{n:X}\n" for i, n in numbers().items()), encoding="utf-8", newline="\n")
    return out


def jobs():
    """{scene: [([(first op, last op), ..], name, [unit ids], [expected bytes])]}: what boxes.lua steps through."""
    program = scenario_ops.load()
    text = insert.scenario_text()
    seen, out = {}, {}
    choices = {}
    for unit in units():
        for ref in unit["refs"]:
            scene, span = ref.split(":")
            top, last = map(int, span.split("-"))
            ops, args, names = program[scene]
            value = b"".join(text[scene, i] for i in range(top, last-1, -1))
            if unit["box"] == "choice":
                choices.setdefault(scene, []).append((last, unit["id"], value))
                continue
            key = value if not VAR.search(value) else (scene, value)
            if key in seen:  # shown once, and that counts for every string with these bytes
                if unit["id"] not in seen[key][0]:
                    seen[key][0].append(unit["id"])
                    seen[key][1].append(value)
                continue
            seen[key] = [unit["id"]], [value]
            end = top+1
            if ops[end] != PRINT:
                raise SystemExit(f"{ref}: no print opcode after the box")
            out.setdefault(scene, []).append((last, end, str(top), *seen[key]))
    # A list is a run of MENUSET statements (string, integer, call, pop) and the MENU call that opens it. Options can
    # sit behind conditions, and row 0 is often empty: step the statements alone, so every option is there.
    for scene, items in choices.items():
        ops, args, names = program[scene]
        calls = {name: [i for i in range(len(ops)) if ops[i] == CALL and names[args[i]][0] == name]
                 for name in ("MENUSET", "MENU")}
        found = {at: (ident, value) for at, ident, value in items}
        begin = 0
        for end in calls["MENU"]:
            sets = [i-2 for i in calls["MENUSET"] if begin <= i < end]
            begin = end
            rows = [(at, *found[at]) for at in sets if at in found]
            key = tuple(value for _, _, value in rows)
            if rows and key in seen:
                new = [(i, v) for _, i, v in rows if i not in seen[key][0]]
                seen[key][0].extend(i for i, _ in new)
                seen[key][1].extend(v for _, v in new)
            elif rows:
                seen[key] = [i for _, i, _ in rows], [v for _, _, v in rows]
                out.setdefault(scene, []).append(
                    ([(at, at+3) for at in sets] + [(end, end)], end, f"{rows[0][0]}m", *seen[key]))
    # Shop lists give item numbers instead of strings; the game looks the names up.
    for scene, (ops, args, names) in program.items():
        begin = 0
        for end in (i for i in range(len(ops)) if ops[i] == CALL and names[args[i]][0] == "MENU"):
            sets = [i-2 for i in range(begin, end) if ops[i] == CALL and names[args[i]][0] == "MENUSET"
                    and ops[i-2] == ops[i-1] == 0x0F]
            begin = end
            key = "items", tuple(args[i] for i in sets)
            if sets and key not in seen:
                seen[key] = [], []
                out.setdefault(scene, []).append(
                    ([(at, at+3) for at in sets] + [(end, end)], end, f"{sets[0]}m", *seen[key]))
    # A box that is the scene's last opcode goes last: the interpreter leaves after it.
    return {scene: sorted((((r[0] if isinstance(r[0], list) else [(r[0], r[1])]), *r[2:]) for r in rows),
                          key=lambda r: (r[0][-1][1] == len(program[scene][0])-1, r[0]))
            for scene, rows in out.items()}, program


def digest(*parts):
    h = hashlib.sha1()
    for part in parts:
        h.update(part if isinstance(part, bytes) else str(part).encode())
    return h.hexdigest()


def disc_hash(cue, graphics=True):
    """Identity of a disc. graphics=False: only of what a box tour can show (executable, scenes, battle text)."""
    if cue == EN and not graphics:
        writes = json.loads((ROOT/"build/pal_en.writes.json").read_text(encoding="utf-8"))
        return digest(json.dumps(writes["exe"]), writes["files"]["A/SN.A"], writes["files"]["BATTLE.B"])
    data =cue.with_suffix(".bin") if cue == EN else cue.with_name(cue.stem+" (Track 1).bin")
    with open(data, "rb") as f:
        return hashlib.file_digest(f, "sha1").hexdigest()


def emu(cue, out, scripts, variables, frames, *extra):
    cmd = [*PY, str(Path(SCRIPTS)/"emu.py"), str(cue), "--out", str(out), "--debugger", "--frames", str(frames)]
    for s in scripts:
        cmd += ["--script", str(LUA/s)]
    for name, value in variables.items():
        cmd += ["--var", f"{name}={value}"]
    (ROOT/"work/logs").mkdir(exist_ok=True)
    return run_cmd([*cmd, *extra], ROOT/f"work/logs/tour_{out.parent.name}_{out.name}.log", 900)


def clean(out):
    if out.exists():
        for p in out.glob("*.png"):
            p.unlink()


def loads(log):
    """(kind, bytes) of every T line, and the lines grouped under each BOX."""
    box, out = None, {}
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        word = line.split(" ")
        if word[0] == "BOX":
            box = word[1]
            out[box] = []
        elif word[0] == "T" and box:
            out[box].append(bytes.fromhex(word[3]))
    return out


def pattern(value):
    """The scenario string as loaded: $variables filled in, trailing blanks as they are."""
    return re.compile(b"".join(b".{0,24}?" if i % 2 else re.escape(p)
                               for i, p in enumerate(re.split(rb"(\$.{4})", value, flags=re.S))), re.S)


def check_boxes(scene, rows, out):
    """Each job's own bytes must be in what the game loaded for it. Returns (ids shown, problems)."""
    shown, bad = [], []
    log = out/"log.txt"
    got = loads(log)
    earlier = b"\0".join(v for values in got.values() for v in values)
    for _, name, ids, values in rows:
        text = b"\0".join(got.get(name, []))
        for ident, value in zip(ids, values):
            # textlog.lua logs a text once: a box repeating an earlier load of this run is found there.
            if pattern(value).search(text) or pattern(value).search(earlier):
                shown.append(ident)
            else:
                bad.append(f"{scene}:{name} {ident}: expected text was not loaded")
        if not list(out.glob(f"{name}_p*.png")):
            bad.append(f"{scene}:{name}: no shot")
    return shown, bad


def boxes(wanted):
    table, program = jobs()
    if wanted:
        table = {s: table[s] for s in wanted}
    lua = b"".join((LUA/s).read_bytes() for s in ("textlog.lua", "boxes.lua"))
    number = numbers()
    strings = write_strings()
    total = sum(len(r) for r in table.values())
    print(f"{len(table)} scenes, {total} boxes and lists", flush=True)
    failed = []
    cues = {"en": EN, "jp": JP}
    disc = {lang: disc_hash(cue, False) for lang, cue in cues.items()}

    def run(job):
        lang, scene = job
        out = RUNS/lang/scene
        clean(out)
        spec = "{" + ",".join("{{%s},'%s'}" % (",".join(f"{{{a},{b}}}" for a, b in steps), name)
                              for steps, name, _, _ in table[scene]) + "}"
        return emu(cues[lang], out, ("textlog.lua", "boxes.lua"),
                   {"SCENE": f"'{scene}'", "OPS": len(program[scene][0]), "JOBS": spec}, 60000)

    def key(job):
        return digest(disc[job[0]], lua, [r[:2] for r in table[job[1]]])
    result = run_pool([(lang, s) for lang in cues for s in table], run, workers=WORKERS, key=key,
                      marker=lambda j: RUNS/j[0]/j[1]/"done", cost=lambda j: len(table[j[1]]))
    failed += [f"{lang} {s}: {r}" for (lang, s), r in result.items() if r.startswith("FAIL")]
    print(f"{len(result)-len(failed)} of {len(result)} runs ok", flush=True)
    for scene, rows in table.items():
        out = RUNS/"en"/scene
        if any(line.startswith(f"en {scene}:") for line in failed):
            continue
        shown, bad = check_boxes(scene, rows, out)
        failed += bad
        cover = COVER/"boxes"/scene
        cover.mkdir(parents=True, exist_ok=True)
        (cover/"log.txt").write_text("".join(f"TEXT {number[i]:X}\n" for i in shown), encoding="utf-8")
    print("\n".join(failed))
    if not failed:
        sheets(table)
    print(f"boxes: {len(failed)} problems; strings in {strings}")
    return bool(failed)


HOST = "KMS01_01", (97, 99)  # any scene with a box: its text is replaced
IN_WINDOW = ("battle", "cooking", "description", "scroll", "system", "dialogue", "recipe", "ailment-message")
ENEMY = "BATTLE:3:3"  # Psycho Soldier


def message_bytes(groups=IN_WINDOW):
    """[(id, English bytes, Japanese bytes)] of every message the dialogue window shows, as the game hands it over:
    a name in front of the strings the game appends to one. The macros are still in it."""
    table = jp_table()
    exe = (ROOT/"work/disc/tree/SLPS_003.46").read_bytes()
    battle = (ROOT/"work/disc/tree/BATTLE.B").read_bytes()
    out = []
    for e in entries():
        if e["box"] not in groups or e["id"].startswith("BATTLE:3") or insert.palscript.group_name(e) == "curio":
            continue
        raw = (battle if e["id"].startswith("BATTLE") else exe)[e["offset"]:e["offset"]+e["size"]]
        if e["id"].startswith("BATTLE"):
            en = insert.encode(table, insert.wrapped(e["en"], insert.fit.COLS))
        else:
            en = insert.message(table, e)
        front = b"", b""
        if insert.palscript.lead(e):
            front = b"Yamanokami", "ヤマノカミ".encode("cp932")
            if e["box"] == "ailment-message":
                en = en[1:]  # read from byte 1, past the newline
        out.append((e["id"], *(f+v.replace(b"%s", "テスト".encode("cp932") if n else b"Horse Mackerel")
                               for n, (f, v) in enumerate(zip(front, (en, raw))))))
    return out


def name_messages():
    """Each spell, element and party member by name, in the message whose macro the game fills with it: [(id, English
    message, original message, English name, original name, messages.lua's numbers for both)]."""
    message = {r[0]: r[1:] for r in message_bytes()}
    table, out = jp_table(), []
    for kind, ident in ("spell", "SLPS:0x80012BF4"), ("element", "SLPS:0x80012A00"), ("party-short", "BATTLE:1:2"):
        for n, e in enumerate(e for e in entries() if e["box"] == kind):
            names = table.encode(e["en"]), e["jp"].replace("　", "").encode("cp932")
            more = [f" {n}" if kind == "spell" else f" 0 {n}" if kind == "element" else f" 0 4 {(v+insert.FULL).hex()}"
                    for v in names]
            out.append((e["id"], *message[ident], *names, *more))
    return out


def messages(_):
    """Every battle and system message, through the game's macro expander and dialogue window."""
    number = numbers()
    write_strings()
    program = scenario_ops.load()
    rows = message_bytes()
    size = 60
    groups = {f"{n//size+1:02}": rows[n:n+size] for n in range(0, len(rows), size)}
    groups["names"] = name_messages()
    table = jp_table()
    enemy = next(e for e in entries() if e["id"] == ENEMY)
    enemy = {"en": table.encode(enemy["en"]), "jp": enemy["jp"].encode("cp932")}
    names = {"boxes.lua", "messages.lua", "textlog.lua"}
    lua = b"".join((LUA/s).read_bytes() for s in sorted(names))
    cues = {"en": EN, "jp": JP}
    disc = {lang: disc_hash(cue, False) for lang, cue in cues.items()}
    (ROOT/"work/qa/msgs").mkdir(parents=True, exist_ok=True)

    def run(job):
        lang, group = job
        out = RUNS/lang/f"messages_{group}"
        clean(out)
        feed = ROOT/f"work/qa/msgs/{lang}_{group}.txt"
        n = 1 if lang == "en" else 2
        feed.write_text("".join(r[n].hex() + "".join(r[n+4:n+5]) + "\n" for r in groups[group]), encoding="ascii")
        spec = "{" + ",".join("{{{%d,%d}},'%s'}" % (*HOST[1], safe(r[0])) for r in groups[group]) + "}"
        return emu(cues[lang], out, ("textlog.lua", "boxes.lua", "messages.lua"),
                   {"SCENE": f"'{HOST[0]}'", "OPS": len(program[HOST[0]][0]), "JOBS": spec,
                    "MSGS": f"'{feed.as_posix()}'", "ENEMY": f"'{(enemy[lang]+insert.FULL).hex()}'"}, 60000)

    result = run_pool([(lang, g) for lang in cues for g in groups], run, workers=WORKERS,
                      key=lambda j: digest(disc[j[0]], lua, groups[j[1]]),
                      marker=lambda j: RUNS/j[0]/f"messages_{j[1]}"/"done")
    failed = [f"{lang} {g}: {r}" for (lang, g), r in result.items() if r.startswith("FAIL")]
    macro = re.compile(b"|".join(re.escape(c.encode("cp932")) for c in "敵味数術具状属"))
    for group, part in groups.items():
        out = RUNS/"en"/f"messages_{group}"
        got = loads(out/"log.txt")
        earlier = b"\0".join(v for values in got.values() for v in values)
        shown = []
        for ident, value, _, *name in part:
            want = re.compile(b".{1,20}?".join(re.escape(p) for p in macro.split(name[0] if name else value)), re.S)
            if want.search(earlier) and list(out.glob(f"{safe(ident)}_p*.png")):
                shown.append(ident)
            else:
                failed.append(f"{ident}: not shown")
        cover = COVER/"messages"/group
        cover.mkdir(parents=True, exist_ok=True)
        (cover/"log.txt").write_text("".join(f"TEXT {number[i]:X}\n" for i in shown), encoding="utf-8")
    print("\n".join(failed))
    print(f"messages: {sum(map(len, groups.values()))} strings, {len(failed)} problems")
    if not failed:
        sheets({f"messages_{g}": [(None, safe(r[0]), None, None) for r in part] for g, part in groups.items()})
    return bool(failed)


SNAKE = "! " + ("down ! "*9 + "right ! " + "up ! "*9 + "right ! ")*4
TABS = ("attack", "defend", "heal", "curios", "food")
SHOPPING = "circle w40 ! "*3 + "down ! "*7 + "right w8 ! circle w20 ! circle w20 ! " + "circle w40 ! "*5  # from the greeting on
PLACES = range(30)  # rows of the place names at 0x80088CE4
SLOT_LABEL = "SLPS:0x80010784"  # the only string of the save screens that is not a prompt
DETAIL = "item_"  # these screens: one tile per item detail panel, repeats dropped
SCENES = [line.split("\t")[0] for line in (LUA/"scenes.tsv").read_text(encoding="utf-8").splitlines()
          if line and not line.startswith("#")]
# name -> (scene of warp.lua, frame it stands at, steps of screens.lua, more variables; MAX = frames before it gives up,
# CARD = memory card of work/saves put in the slot)
SCREENS = {
    **{f"item_{tab}": ("menu_field_diamond", 2350, f"left circle w40 {'right w8 '*n}circle w12 {SNAKE}", {"GAP": 7})
       for n, tab in enumerate(TABS)},
    **{f"pages_{tab}": ("menu_field_diamond", 2350,
                        f"left circle w40 {'right w8 '*n}! circle w12 ! " + "right*3 w10 ! "*4, {})
       for n, tab in enumerate(TABS)},
    "field_diamond": ("menu_field_diamond", 2350, "! left ! right ! down ! up circle w60 !", {}),
    "status": ("menu_field_diamond", 2350, "left circle w40 left w20 circle w20 ! right w20 ! right w20 ! right w20 !", {}),
    "status_max": ("menu_field_diamond", 2350,
                   "@max left circle w40 left w20 circle w20 ! right w20 ! right w20 ! right w20 !", {}),
    **{f"magic_{who}": ("menu_field_diamond", 2350, f"right circle w40 {key}circle w40 " + "! left w6 "*8, {})
       for who, key in (("top", ""), ("left", "left w8 "), ("right", "right w8 "), ("bottom", "down w8 "))},
    "magic_target": ("menu_field_diamond", 2350, "right circle w40 circle w40 circle w10 ! w10 ! w10 ! w20 ! w40 !", {}),
    "magic_heal": ("menu_field_diamond", 2350, "right circle w40 circle w40 left w8 ! circle w20 ! w20 ! circle w30 !", {}),
    "battle_diamond": ("battle_cmd", 2350, "! down ! up up ! left ! right ! down !", {}),
    "battle_party": ("battle_party", 2230, "! left ! right ! down ! up !", {}),
    "battle_fight": ("battle_cmd", 2350, "circle w30 ! circle w60 ! w60 ! circle w20 circle w20 circle w20 " + "w40 ! "*12, {}),
    "battle_cook": ("battle_cmd", 2350, "right w8 ! circle " + "w30 ! "*10, {}),
    "battle_guard": ("battle_cmd", 2350, "down w8 ! circle " + "w30 ! "*4, {}),
    "battle_escape": ("battle_cmd", 2350, "down down w8 ! circle " + "w30 ! "*6, {}),
    "battle_items": ("battle_items", 2420, "! circle w20 ! right ! circle w30 ! circle w30 ! " + "w40 ! "*6, {}),
    **{f"battle_magic_{who}": ("battle_party", 2230, f"w20 {key}circle w40 right w10 circle w40 " + "! left w6 "*8, {})
       for who, key in (("top", ""), ("left", "left w8 "), ("right", "right w8 "), ("bottom", "down w8 "))},
    "battle_dog": ("battle_dog_skills", 2420, "! " + "circle w20 ! "*2 + "w40 ! "*6, {}),
    # Pal as a dog (chapters 0, 1 and 14): the diamond holds the four dog commands.
    "dog_field": ("menu_field_diamond", 2350, "! left ! right ! down ! up ! circle w60 !", {"CHAPTER": 1}),
    **{f"dog_{what}": ("battle_party", 2230, f"w20 ! circle w40 {key} w10 ! circle w20 ! "
                       + "w16 ! "*20 + "circle w60 ! w60 ! "*4, {"CHAPTER": 1})
       for what, key in (("bark", "up"), ("tail", "left"), ("bite", "right"), ("sniff", "down"))},
    "battle_letters": ("battle_cmd", 2350, "circle w20 ! right w10 ! right w10 ! right w10 ! right w10 ! circle w60 ! w60 !", {"FIVE": 3}),
    "battle_win": ("battle_cmd", 2350, "@weak @level circle w20 circle w30 " + "@weak circle w30 ! "*30, {}),
    "shop_buy": ("shop_stall", 2480, "! " + "down ! "*8 + "right w8 ! right w8 ! circle w20 ! circle w20 ! " + "circle w40 ! "*4, {}),
    "config": ("menu_config", 2220, "! " + "down w8 ! right w8 ! right w8 ! right w8 ! "*5, {}),
    "config_prize": ("menu_config", 2220, "@found down w8 down w8 down w8 ! circle w60 ! w60 ! circle w30 !", {}),
    # Names of tables that no save holds, or that only an item nobody can get has (SWAPS and PARTIES: patches.lua).
    "effects": ("menu_field_diamond", 2350, "left circle w40 right w8 right w8 circle w12 " + "@swap down w4 up w4 ! "*4,
                {"SWAPS": "{" + ",".join(f"{{0x8008A01C,4,60,{n}}}" for n in (3, 25, 26, 58)) + "}"}),
    "odd_items": ("menu_field_diamond", 2350, "left circle w40 right w8 right w8 " + "@swap circle w12 down w4 ! cross w12 "*3,
                  {"SWAPS": "{" + ",".join(f"{{0x80089190,8,286,{n}}}" for n in (201, 284, 285)) + "}"}),
    "places": ("menu_load", 2400, "w200 ! " + "cross w200 cross w90 @swap circle w30 circle w230 ! "*len(PLACES),  # the title needs a press first
               {"CARD": "fuj_max.mcd", "MAX": 25000,"SWAPS": "{" + ",".join(f"{{0x80088CE4,12,30,{n}}}" for n in PLACES) + "}"}),
    "status_party": ("menu_field_diamond", 2350, "@party left circle w40 left w20 circle w20 ! right w20 ! right w20 ! right w20 ! "
                     + "cross w20 cross w20 @party left circle w40 circle w20 ! right w20 ! right w20 ! right w20 ! "
                     + "cross w20 cross w20 @party left circle w40 circle w20 !",
                     {"PARTIES": "{{5,6,7,8},{9,11,1,2},{10,1,2,3}}"}),
    "god_ends": ("menu_field_diamond", 2350, "cross w20 " + "@god left w40 ! w40 ! circle w40 right w40 "*4, {}),
    "save": ("menu_save", 2560, "! " + "w20 ! "*12, {}),
    "title": ("title", 1900, "! w60 ! down ! down ! w200 !", {}),
    "game_over": ("game_over", 2250, "! " + "w30 ! "*12, {}),
    **{f"names_{part+1}": ("battle_cmd", 2350, "@name circle w6 ! cross w6 "*48, {"NAMES": part}) for part in range(4)},
    "boot": ("title", 300, "! w50 "*30, {}),
    "credits": ("ending_credits", 4200, "! w190 "*90, {"MAX": 26000}),
    "card_prompts": ("menu_load", 2400, "w60 " + "@prompt circle w40 ! circle w40 circle w40 circle w40 "*17, {"PROMPTS": True}),
    "card_load": ("menu_load", 2400, "! w60 ! circle w20 ! w30 ! w60 ! w100 ! w200 !", {"CARD": "fuj_max.mcd"}),
    "card_load_low": ("menu_load", 2400, "w60 ! circle w20 ! w60 ! w300 !", {"CARD": "fuj_low.mcd"}),
    "card_save": ("menu_save", 2560, "circle w20 ! " + "w180 ! "*6 + "circle w60 ! "*3, {}),
    "card_overwrite": ("menu_save", 2560, "circle w40 ! left w10 ! circle w40 ! " + "w180 ! "*6 + "circle w60 ! "*3, {"CARD": "fuj_max.mcd"}),
    "mg04_weights": ("mg04_scale", 2360, "@weigh w2 ! "*3, {}),
    "shop_equip": ("shop_equip", 2560, "! " + "up w16 "*7 + "! left w16 ! circle w40 ! " + SHOPPING, {}),
    "shop_food": ("shop_food", 2560, "! " + "up w16 "*10 + "! left w16 left w16 up w16 up w16 ! circle w40 ! " + SHOPPING, {}),
    **{f"scene_{n}": (n, 2380, "! " + "w50 ! "*4, {}) for n in SCENES
       if n.startswith(("ch", "battle_boss", "battle_late", "attract", "ending_epi"))},
    **{n: (n, 2360, "! " + "circle w40 ! "*12, {}) for n in SCENES if n.startswith("mg")},
}


def names_table(lang, part):
    table = jp_table()
    rows = [e for e in entries() if e["id"].startswith("BATTLE:3")][part*48:part*48+48]
    values = [table.encode(e["en"]) if lang == "en" else e["jp"].replace("　", "").encode("cp932") for e in rows]
    return "{" + ",".join(f"'{(v+insert.FULL).hex()}'" for v in values) + "}"


def small(value, image):
    """The changed part of a screen, for the sheets that hold many small ones: item details, target plates."""
    if value.startswith(DETAIL):
        # The panel sits below the list, or above it while the cursor is in the lower rows. Only its frame has rows of
        # one colour.
        def frame(panel):
            pixels = panel.tobytes()
            rows = [pixels[i:i+3*250] for i in range(3*10, len(pixels), 3*panel.width)]
            return max(row.count(row[:3]) for row in rows)
        return max((image.crop((20, top, 310, top+66)) for top in (146, 58)), key=frame)
    return image.crop((90, 0, 230, 40))


def screens(wanted):
    """Every menu, shop, battle and system screen by the same button route on both discs."""
    table = {n: SCREENS[n] for n in wanted or SCREENS}
    scripts = ("warp.lua", "textlog.lua", "patches.lua", "screens.lua")
    lua = b"".join((LUA/s).read_bytes() for s in scripts)
    cues = {"en": EN, "jp": JP}
    disc = {lang: disc_hash(cue) for lang, cue in cues.items()}

    def run(job):
        lang, name = job
        scene, start, steps, more = table[name]
        out = RUNS/lang/f"screen_{name}"
        clean(out)
        variables = {"SCENE": f"'{scene}'", "START": start, "STEPS": f"'{steps}'", **more}
        frames, card = variables.pop("MAX", 9000), variables.pop("CARD", None)
        if "NAMES" in more:
            variables["NAMES"] = names_table(lang, more["NAMES"])
        if "PROMPTS" in more:
            variables["PROMPTS"] = "{" + ",".join(f"'{r[1 if lang == 'en' else 2].hex()}'"
                                                  for r in message_bytes(("save",)) if r[0] != SLOT_LABEL) + "}"
        return emu(cues[lang], out, scripts, variables, frames, *(["--sav", str(ROOT/"work/saves"/card)] if card else []))
    result = run_pool([(lang, n) for lang in cues for n in table], run, workers=WORKERS,
                      key=lambda j: digest(disc[j[0]], lua, table[j[1]]),
                      marker=lambda j: RUNS/j[0]/f"screen_{j[1]}"/"done")
    failed = [f"{lang} {n}: {r}" for (lang, n), r in result.items() if r.startswith("FAIL")]
    print("\n".join(failed))
    for name in table:
        screen_sheets(name)
    shown = cover_screens()
    print(f"screens: {len(table)} routes, {len(shown)} strings outside the scenario shown, {len(failed)} problems")
    return bool(failed)


def cover_screens():
    """Coverage log of the menu strings the screen routes drew: a string counts when it was loaded as a whole word,
    so Rice in "Rice Cake" does not."""
    lines = set()
    for log in RUNS.glob("en/screen_*/log.txt"):
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("T "):
                lines.add(bytes.fromhex(line.split(" ")[3]))
    loaded, table, number = b"\0".join(lines).replace(b"\n", b" "), jp_table(), numbers()
    word = rb"[A-Za-z0-9'&.,!?-]"
    shown = []
    for e in entries():
        if re.search("%[sd]", e["en"]):
            continue
        text = table.encode(re.sub(r"\{wait\}$", "", e["en"])).replace(b"\n", b" ").rstrip(b" \x00")
        if text and re.search(rb"(?<!%b)(?<!%b )%b(?:'s |(?! ?%b))" % (word, word, re.escape(text), word), loaded):
            shown.append(e["id"])
    cover = COVER/"screens"
    cover.mkdir(parents=True, exist_ok=True)
    (cover/"log.txt").write_text("".join(f"TEXT {number[i]:X}\n" for i in shown), encoding="utf-8")
    return shown


def paste_pairs(path, tiles, scale):
    """tiles: [(caption, English image or None, original image or None)], one pair a row."""
    from PIL import Image, ImageDraw
    w, h = max((i.size for _, *pair in tiles for i in pair if i), key=lambda s: s[0]*s[1])
    w, h = w*scale, h*scale
    sheet = Image.new("RGB", (2*w+20, len(tiles)*(h+20)), (70, 70, 70))
    draw = ImageDraw.Draw(sheet)
    for n, (caption, *pair) in enumerate(tiles):
        draw.text((4, n*(h+20)+4), f"{caption}   English | original", fill=(255, 255, 0))
        for x, image in zip((0, w+20), pair):
            if image:
                sheet.paste(image.resize((image.width*scale, image.height*scale), Image.NEAREST), (x, n*(h+20)+20))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)


def screen_sheets(name):
    from PIL import Image
    folder = TOUR/"screens"
    for old in folder.glob(f"{name}__*.png"):
        old.unlink()
    shots = [sorted((RUNS/lang/f"screen_{name}").glob("s*.png")) for lang in ("en", "jp")]
    tiny = name.startswith((DETAIL, "names_"))
    seen, tiles = set(), []
    for n in range(max(map(len, shots))):
        pair = [Image.open(s[n]).convert("RGB") if n < len(s) else None for s in shots]
        if tiny:
            pair = [small(name, i) if i else None for i in pair]
        mark = pair[0].tobytes() if pair[0] else b""
        if mark in seen:
            continue
        seen.add(mark)
        tiles.append((f"{name} shot {n+1}", *pair))
    limit = 10 if name.startswith(DETAIL) else 18 if tiny else 3
    for page in range(0, len(tiles), limit):
        paste_pairs(folder/f"{name}__{page//limit+1:02}.png", tiles[page:page+limit], 2)


# A long animation at a place of the map its caller (KKO01_01) has open: let that scene open its map, then go to its
# call.
CLOSER = {"EV_021B": {"SCENE": "'KKO01_01'", "OPS": 1237, "STEPS": "{{547,547}}", "AFTER": 266,
                      "FROM": 700, "EVERY": 100, "MAXSHOTS": 27, "LENGTH": 3400}}
# fang tablet, Pal's change, fangs, scales, opening, ending, chapter select. E338.P (title art) and _KIBA.P are on the
# disc, but no scene names them; no animation of E051.P uses its emblem.
PICTURES = ("EV_203", "EV_021B", "EV_188", "EV_191", "GHK01_03", "KKO01_04", "OPN", "END", "SELECT", "END01_01", "TYOURO")


def play(wanted):
    """The scenes with redrawn story pictures, the minigames, opening and ending as the game plays them, circle pressed
    all the way. (The other event scenes show only text, which `boxes` covers; name any scene to play it.)"""
    from PIL import Image, ImageDraw
    names = wanted or sorted(n for n in scenario_ops.load() if n.startswith("EV_MG") or n in PICTURES)
    scripts = "textlog.lua", "playscene.lua"
    lua = b"".join((LUA/s).read_bytes() for s in scripts)
    cues = {"en": EN, "jp": JP}
    disc = {lang: disc_hash(cue) for lang, cue in cues.items()}
    steps = {"MAXSHOTS": 6, "LENGTH": 2600}

    def run(job):
        lang, scene = job
        out = RUNS/lang/f"play_{scene}"
        clean(out)
        return emu(cues[lang], out, scripts, {"SCENE": f"'{scene}'", **steps, **CLOSER.get(scene, {})}, 9000)
    result = run_pool([(lang, n) for lang in cues for n in names], run, workers=WORKERS,
                      key=lambda j: digest(disc[j[0]], lua, j[1], steps, CLOSER.get(j[1])),
                      marker=lambda j: RUNS/j[0]/f"play_{j[1]}"/"done")
    failed = [f"{lang} {n}: {r}" for (lang, n), r in result.items() if r.startswith("FAIL")]
    print("\n".join(failed))
    tiles, seen = [], set()
    for name in names:
        shots = [sorted((RUNS/lang/f"play_{name}").glob("p*.png")) for lang in ("en", "jp")]
        for n, path in enumerate(shots[0]):
            image = Image.open(path).convert("RGB")
            if image.tobytes() in seen or len(image.getcolors(1000) or [0]*9) < 9:  # seen before, or a blank screen
                continue
            seen.add(image.tobytes())
            other = Image.open(shots[1][n]).convert("RGB") if n < len(shots[1]) else None
            tiles.append((f"{name} shot {n+1}", image, other))
    folder = TOUR/"play"
    folder.mkdir(parents=True, exist_ok=True)
    if not wanted:
        for old in folder.glob("*.png"):
            old.unlink()
    # Four pairs across a sheet of two columns, at 1.5 times the size.
    size, per = (480, 360), 8
    for page in range(0, len(tiles), per):
        part = tiles[page:page+per]
        sheet = Image.new("RGB", (4*size[0]+30, (len(part)+1)//2*(size[1]+20)), (70, 70, 70))
        draw = ImageDraw.Draw(sheet)
        for n, (caption, *pair) in enumerate(part):
            x, y = n % 2*(2*size[0]+20), n//2*(size[1]+20)
            draw.text((x+4, y+4), f"{caption}   English | original", fill=(255, 255, 0))
            for k, image in enumerate(pair):
                if image:
                    sheet.paste(image.resize(size, Image.LANCZOS), (x+k*(size[0]+5), y+20))
        sheet.save(folder/f"{part[0][0].split()[0]}__{page//per+1:03}.png")
    print(f"play: {len(names)} scenes, {len(tiles)} pairs, {len(failed)} problems")
    return bool(failed)


def sign_maps():
    """{map number: names of the redrawn tilesets it holds}, from the original disc."""
    import gfx
    exe, data = (ROOT/"work/disc/tree/SLPS_003.46").read_bytes(), (ROOT/"work/disc/tree/A/MP.A").read_bytes()
    members = {}
    for number in range(1, 294):
        try:
            _, sector, size = gfx.member(exe, "A/MP.A", f"{number:03}.M")
        except (KeyError, ValueError):
            continue
        members[number] = sector*gfx.SECTOR, size
    out = {}
    for name, (path, member_name, index) in gfx.SOURCES.items():
        if path != "A/MP.A":
            continue
        base, size = members[int(member_name[:3])]
        pos, comp, _ = list(gfx.tims(data[base:base+size]))[index]
        old = data[base+pos:base+pos+4+comp]
        for number, (base, size) in members.items():
            if old in data[base:base+size]:
                out.setdefault(number, []).append(name)
    return out


def maps(wanted):
    """Every map with a redrawn sign, photographed whole on both discs. The sheets show the places that differ."""
    from PIL import Image, ImageChops
    host = "HKD01_01"  # opens without dialogue; its own first map number is replaced
    ops, args, names = scenario_ops.load()[host]
    spots = [i-1 for i in range(1, len(ops)) if ops[i] == CALL and names[args[i]][0] == "MAP" and args[i-1] == 38]
    stand = [i-2 for i in range(2, len(ops)) if ops[i] == CALL and names[args[i]][0] == "CHARPOS"
             and ops[i-2] == ops[i-1] == 0x0F]
    table, held = {}, {}
    for n, sheets in sorted(sign_maps().items()):  # the same tile looks the same everywhere: three maps a tileset
        # Map 63 is a room with the orange box, which few maps of its tileset have.
        if str(n) in wanted if wanted else n == 63 or any(held.get(s, 0) < 3 for s in sheets):
            table[n] = sheets
            for s in sheets:
                held[s] = held.get(s, 0) + 1
    lua = (LUA/"mapview.lua").read_bytes()
    cues = {"en": EN, "jp": JP}
    disc = {lang: disc_hash(cue) for lang, cue in cues.items()}
    size = "{8,7}"

    def run(job):
        lang, number = job
        out = RUNS/lang/f"map_{number:03}"
        clean(out)
        return emu(cues[lang], out, ("mapview.lua",),
                   {"SCENE": f"'{host}'", "OPS": len(ops), "MAPOPS": "{" + ",".join(map(str, spots)) + "}",
                    "POSOPS": "{" + ",".join(map(str, stand)) + "}",
                    "MAPID": number, "SIZE": size}, 9000)
    result = run_pool([(lang, n) for lang in cues for n in table], run, workers=WORKERS,
                      key=lambda j: digest(disc[j[0]], lua, spots, size),
                      marker=lambda j: RUNS/j[0]/f"map_{j[1]:03}"/"done")
    failed = [f"{lang} map {n}: {r}" for (lang, n), r in result.items() if r.startswith("FAIL")]
    tiles, seen = [], set()
    for number, sheets in table.items():
        shown = 0
        shots = sorted((RUNS/"en"/f"map_{number:03}").glob("m*.png"))
        if all(max(high for _, high in Image.open(p).convert("RGB").getextrema()) < 40 for p in shots):
            failed.append(f"map {number}: black")
        for path in shots:
            twin = RUNS/"jp"/f"map_{number:03}"/path.name
            if not twin.exists():
                continue
            pair = [Image.open(p).convert("RGB") for p in (path, twin)]
            box = ImageChops.difference(*pair).getbbox()
            if not box:
                continue
            shown += 1
            if (mark := pair[0].crop(box).tobytes()) not in seen:
                seen.add(mark)
                tiles.append((f"map {number} ({'+'.join(sheets)}) {path.stem}", *pair))
        print(f"map {number:3} {'+'.join(sheets):28} {shown} screens with a redrawn sign")
    print("\n".join(failed))
    folder = TOUR/"maps"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.png"):
        old.unlink()
    for page in range(0, len(tiles), 3):
        paste_pairs(folder/f"signs__{page//3+1:02}.png", tiles[page:page+3], 2)
    print(f"maps: {len(table)} maps, {len(tiles)} pairs, {len(failed)} problems")
    return bool(failed)


def safe(ident):
    return re.sub(r"[^\w-]", "_", ident)


def sheets(table, per_page=10):
    """English | Japanese, one row per window stop; lists as whole upper screens would not fit, so they go by crop."""
    from PIL import Image, ImageDraw
    folder = TOUR/"boxes"
    folder.mkdir(parents=True, exist_ok=True)
    count = 0
    for scene, rows in table.items():
        for old in folder.glob(f"{scene}__*.png"):
            old.unlink()
        for kind, height, top, limit in (("box", 78, 150, per_page), ("list", 240, 0, 3)):
            tiles = []
            for _, name, _, _ in rows:
                if name.endswith("m") != (kind == "list"):
                    continue
                pair = [sorted((RUNS/lang/scene).glob(f"{name}_p*.png")) for lang in ("en", "jp")]
                for i in range(max(map(len, pair))):
                    tiles.append((name, i, [p[i] if i < len(p) else None for p in pair]))
            for page in range(0, len(tiles), limit):
                part = tiles[page:page+limit]
                sheet = Image.new("RGB", (1300, len(part)*(height*2+20)), (70, 70, 70))
                draw = ImageDraw.Draw(sheet)
                for n, (name, i, pair) in enumerate(part):
                    y = n*(height*2+20)
                    draw.text((4, y+4), f"{scene}:{name} stop {i+1}   English | original", fill=(255, 255, 0))
                    for x, path in zip((0, 660), pair):
                        if path:
                            shot = Image.open(path).convert("RGB").crop((0, top, 320, top+height))
                            sheet.paste(shot.resize((640, height*2), Image.NEAREST), (x, y+20))
                tag = "" if kind == "box" else "list"
                sheet.save(folder/f"{scene}__{tag}{page//limit+1:02}.png")
                count += 1
    print(f"{count} sheets in {folder}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=["boxes", "messages", "screens", "play", "maps", "strings"])
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    if args.what == "strings":
        print(write_strings())
    else:
        tours = {"boxes": boxes, "messages": messages, "screens": screens, "play": play, "maps": maps}
        sys.exit(tours[args.what](args.names))
