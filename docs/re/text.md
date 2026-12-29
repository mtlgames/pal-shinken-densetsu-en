# Text encoding, fonts, renderers, control codes, and text ranges

All findings below are **verified** by disassembly of `SLPS_003.46`, full parsing of all 876 `A/SN.A` files and `BATTLE.B`, and live PCSX-Redux breakpoint verification (`work/qa/recon_attract/log.txt`).

## Encoding overview (verified)
- **Standard Shift-JIS (CP932)**, **kana + fullwidth ASCII/symbols ONLY (`0x8140..0x8396`)** — **no kanji font exists** anywhere in the game (nor any PS1 BIOS `Krom2RawAdd` `B0:51`/`B0:53` calls).
- Battle/system messages use **7 runtime placeholder macros** expanded by `0x800313C0`. Extraction also found literal `不明` in `BATTLE.B` and the executable, plus one unused developer note (`海賊船移動時`) in `A/SN.A`.
- **No text is compressed.** All ~26,800 Japanese strings live uncompressed in `A/SN.A` (scenario files), `BATTLE.B`, and `SLPS_003.46`.

## Dual text renderers & fonts (verified)

### 1. Dialogue & main box renderer (`0x800805F0` load, `0x80080C38` draw, `0x800819F4` init)
- **Verified live** via `L.on_exec(0x800805F0)` and `L.on_exec(0x80081D1C)` on the attract demo (frame 1850: `でんれいへい\n「ノストラダムスさま！` at `0x80082CF0`, glyph bitmap reads inside `FONTX2GALMARUF`).
- **Font:** Embedded `FONTX2` double-byte 1bpp bitmap font at **`0x800B3AC4`** (file `0xA42C4`), named `GALMARUF`, **12×12 px** (24 bytes/glyph, 462 slots total, 386 non-blank, data at `0x800B3AEE..0x800B663E` = 11,088 bytes):
  - 6 Shift-JIS ranges: `8140-817E`, `8180-81FC`, `8240-827E`, `8280-82FC`, `8340-837E`, `8380-8396`.
  - Contains fullwidth punctuation, `０-９` (`824F-8258`), `Ａ-Ｚ` (`8260-8279`), `ａ-ｚ` (`8281-829A`), hiragana (`829F-82F1`), katakana (`8340-8396`), plus **custom icon glyphs**:
    - `0x81B8`: `♥` (heart; also `81B9`/`81BA`)
    - `0x8240..0x8248`: 9 inverted-box badges `[攻]` `[防]` `[回]` `[食]` `[味]` `[敵]` `[自]` `[1]` `[全]`
- **VRAM glyph cache:** 441 slots (`21 × 21` grid of 12×12 4bpp glyphs in one 256×256 texture page), hash table at `0x800D6E70`, refcounts at `0x800D71E4`. On miss, `0x80081D1C` converts 1bpp → 4bpp (with drop shadow/outline) into `0x800D73A0` and uploads via `LoadImage` (`0x80063B90`).
- **Window array:** 5 text windows at `0x800D7420`, stride `0x458` (1,112 bytes). Each window holds a 512-halfword (`0x400`-byte) decoded character buffer at `+0x24` (`0x800D7444`).
- **Drawing (`0x80080C38`):** Emits one `SPRT` (`0x8006E7A4`) per character at `(box_x + cur_x, box_y + cur_y)`.
  - `0x0020` (ASCII space): advances `cur_x += width >> 1` (6 px).
  - `0x8140` (fullwidth space): advances `cur_x += width` (12 px).
  - Normal glyph: draws 12×12 sprite and advances `cur_x += 0xD39($gp)` (12 px).
  - **Phase 5 English VWF opportunity:** Because every character is an independent `SPRT` uploaded from a 1bpp bitmap font, adding 1-byte ASCII (`0x20..0x7E`) support + per-glyph VWF advance widths in `0x800805F0` / `0x80081400` / `0x800816CC` is clean and self-contained.

### 2. Menu / HUD / list small-font renderer (`0x80039140`, 21 callers)
- **Font:** Pre-rendered 4bpp sprite atlas in **`_BATTLE.P` chunk 0** (`tpage` at `0x800B81A4`, `clut` at `0x800B8084`, VRAM `(0x140, 0x100)`).
- **Grid:** **32 columns per row**, **8×12 cell stride** (draws **8×11 px** sprites via `0x8006E7A4` / `0x80037930`), fixed **8 px horizontal advance** (`0x800394BC: addiu $s2, $s2, 8`).
- **Built-in ASCII atlas!** Rows 0–2 (`0x00..0x5E`) already contain complete **8×11 half-width ASCII `0x20..0x7E`** in exact ASCII order (`idx = byte - 0x20`), followed by hiragana (`0x6C..0xBE`) and katakana (`0xBF..0x115`).
- **Current decoder (`0x80039224..0x80039374`):** Handles 1-byte control codes `0x01` (CLUT +12), `0x02`/`0x03` (CLUT +3), `0x0A` (newline, Y += `0x8B4($gp)`), and reads **all other bytes as 2-byte Shift-JIS** (`8140`, `824F-8258`, `8260-8279`, `8281-829A`, `829F-82F1`, `8340-8396`, `815E` `/`, `818F` `¥`, `89FC`).
- **Phase 5 English opportunity:** Adding a single `< 0x80` branch (`idx = b - 0x20`, advance `src` by 1) immediately unlocks 1-byte 8×11 ASCII in every menu, item list, equipment screen, and battle HUD using the game's own native font (and can optionally add VWF for tight fixed-width columns).

## Control codes & placeholder macros (verified)

### Dialogue engine control codes (`0x800805F0` jump table at `0x80013C6C` + `0x80080DD8`)
| Byte(s) | Args | Meaning |
|---|---:|---|
| `0x00` | 0 | End of string |
| `0x01`–`0x06` | 0 | Select text color CLUT `0..5` |
| `0x07` | 0 | Wait for button press (replaced in buffer by `0xFFFF` once acknowledged) |
| `0x0A` | 0 | Newline (`\n`) |
| `0x0B` | 0 | Heart glyph (mapped to `0x81B8`) |
| `0x0C` | 0 | Clear window / page break |
| `0x11`–`0x19` | 0 | Custom icon glyph `0x8240..0x8248` (`byte + 0x822F`: `[攻][防][回][食][味][敵][自][1][全]`) |
| `0x1A <b1> <b2>` | 2 | Trigger callback `0x8001974C(b1-1, b2-1)` (SE/animation; ORs `0x8000` in buffer so it fires once) |
| `0x1B` | 0 | Window/scroll reset |
| `0x1C`–`0x1E` | 0 | Ignored / skipped by `0x800805F0` |
| `0x20` | 0 | Half-width space (6 px) |
| `0x81 0x40` | 0 | Full-width space (12 px) |

### Scenario `$` variable interpolation (`A/SN.A`, `0x80014B2C..0x80014C38`)
- Unescaped `$` (`0x24`, not preceded by `\` `0x5C`) is followed by **4 bytes** (`b1, b2, f_hi, f_lo`) encoding a 16-bit symbol index with NUL-avoidance flags (`flags = (f_hi<<8)|f_lo`; if `flags & 0x200`, `b1 -= 1`; if `flags & 0x100`, `b2 -= 1`; `sym_idx = (b1<<8)|b2`).
- At scenario load time, `0x80014B2C` remaps `sym_idx` to the runtime symbol table ID and re-encodes the 4 bytes with the same NUL-avoidance flags.
- **396 occurrences** across `A/SN.A` (e.g. item counts, money amounts, variable names). Extractors MUST preserve the 5-byte `$XXXX` sequence intact (decoded as a token like `{var:XXXX}`).

### Battle / system placeholder kanji (`0x800313C0..0x80031644`)
Before battle/system strings reach `0x800805F0`, `0x800313C0` scans for these **7 Shift-JIS kanji** and expands them in place:

| SJIS | Char | Replaced with | Source |
|---|---|---|---|
| `0x9347` | `敵` | Target / enemy name | `0x800496BC(dst, 0x7F1($gp))` |
| `0x96A1` | `味` | Actor / ally name | `0x800496BC(dst, 0x7F0($gp))` |
| `0x9094` | `数` | Numeric value (damage/HP/etc.) | `0x80031B70(dst, 0x7F8($gp), 7, 2)` |
| `0x8F70` | `術` | Spell / scroll name | `0x8004B7B8(dst, 0x7F2($gp))` |
| `0x8BEF` | `具` | Item name | `*(0x80089190 + idx*8)` (`0x7FC($gp)`) |
| `0x8FF3` | `状` | Status ailment name | `0x8008B5B0 + idx*9` (`0x7F3($gp)`) |
| `0x91AE` | `属` | Element name | `0x8008B5CC + idx*10` (`0x7F4($gp)`) |

Note: `SLPS_003.46` also uses standard `sprintf` `%s` / `%d` placeholders in a handful of `.rodata` strings (e.g. `0x80010448`: `ユキトは\n%sを　おぼえた！\x07\x0c`).

## Text sources, formats, and pointer tables (verified)

### 1. `A/SN.A` — 876 scenario bytecode files (`*.BIN`)
- **Loader:** `0x80014764..0x80014D00` (reads via `0x80028344`/`0x800283FC`/`0x80028440`/`0x8002847C`).
- **Binary format (876/876 parsed with 0 trailing bytes):**
  1. `u8 magic = 0x1A`
  2. `u32_be code_cnt` (bytecode instruction count; cumulative max `0xF00`)
  3. `u32_be sym_cnt` (symbol count; max `0x200`)
  4. `u8 opcodes[code_cnt]` (loaded into `0x80087510 + base`)
  5. `u32_le operands[code_cnt]` (loaded into `0x801B9A7C + base*4`; opcodes `0x11..0x14` relocate by `+base`)
  6. `sym_cnt` symbol records: `cstr name` + `u32_be value` + `u8 type`
  7. **String pool (until EOF):** repeating records of:
     - `cstr text` (NUL-terminated Shift-JIS or internal ASCII identifier)
     - One or more `u32_be reloc` words: patches `operands[base + (reloc & 0x7FFF)] = pool_offset`; terminates when `(reloc & 0x8000) != 0` or `reloc == 0xFFFFFFFF`.
- **Volume:** 29,362 strings. Of the 25,114 Shift-JIS records, one is a developer note. The other 4,248 records are 4,211 ASCII IDs, 23 empty strings and 14 wait/page sequences.
- **Pointer/size flexibility:** Because strings are self-delimited with explicit bytecode relocations and `A/SN.A` entries have sector/size tables in `SLPS_003.46`, strings can grow freely on disc **subject to two RAM limits** (see [memory-and-freespace.md](memory-and-freespace.md): the `0x20`-byte stack buffer bug at `0x80014B10` and the `0x3400`-byte shared string arena at `0x801E7E68`).

### 2. `BATTLE.B` — Battle messages & enemy names (36,452 bytes)
- **Loader:** `0x8004C92C..0x8004CA54` strips the 4-byte length header (`0x8E60`), scans for `FF FF FF FF` delimiters, and stores pointers to the sections in `$gp`:
  - **Part 0** (`0x0004`, 3,164 B, `0x0F44($gp)`): 60 NUL-separated cooking-failure battle messages (uses `敵`, `味`)
  - **Part 1** (`0x0C64`, 3,700 B, `0x0F68($gp)`): 120 NUL-separated item-use battle messages (uses `味`)
  - **Part 2** (`0x1ADC`, 18,668 B, `0x0F7C($gp)`): 446 NUL-separated enemy-attack / special battle records including 41 single-byte `01` markers (uses `敵`, `味`)
  - **Part 3** (`0x63CC`, 3,216 B, `0x1454($gp)`): leading `0x0A`, then **189 enemy names** starting at `0x63CD`, fixed 17-byte stride (16 bytes `　`-padded + `0x0A`, first & last blank), then two NULs.
  - **Part 4** (`0x7060`, 3,168 B, `0x110C($gp)`) & **Part 5** (`0x7CC4`, 4,512 B, `0x144C($gp)`): binary battle stat tables (not text)

### 3. `SLPS_003.46` — Executable text (946 records, 24,025 payload bytes)
| Section | RAM range | File range | Count | Contents |
|---|---|---|---:|---|
| `.rodata` | `0x80010448–0x80012DC8` | `0x00C48–0x035C8` | 324 | Recipe messages, place and item names, memory card prompts, config, battle/system lines, save title (`0x800106CC`) |
| `.data` | `0x80087527–0x80091C83` | `0x77D27–0x82483` | 550 | `なし`, effects (`80089BEC`), battle messages (`8008A4B0`), names, scrolls, tutorial/shop help (`8008D8B8`), cooking effects (`80090498`) |
| `.sdata` (`$gp`) | `0x800B71E8–0x800B7962` | `0xA79E8–0xA8162` | 72 | Short labels, item and character names (`めがみ`, `シイラ`, `インバ`, `ハルマ`), `敵たち`, `敵` |

**32-bit RAM pointer tables verified in `SLPS_003.46`:**
- `0x800104E8–0x800104FC` (4 ptrs): Summon gods
- `0x80088CE4–0x80088E40` (30 ptrs, stride 12): Location / map names
- `0x80089198–0x80089A78` (284 ptrs, stride 8): Item & equipment table (`{u32 name_ptr, u32 flags/data}`)
- `0x8008A01C–0x8008A108` (60 ptrs, stride 4): Effect / status names
- `0x8008A724–0x8008A738` (6 ptrs, stride 4): Pal special attack names
- `0x8008AE24–0x8008AE80` (24 ptrs, stride 4): Battle stat-change messages
- `0x8008AF2C–0x8008AF50` (9 ptrs, stride 4): Battle action templates (uses `具`, `術`)
- `0x8008C394–0x8008C3A8` (6 ptrs, stride 4): 6 elemental scroll cast descriptions
- `0x8008E054–0x8008E070` (8 ptrs, stride 4): Config menu labels
- `0x8008E0BC–0x8008E0E0` (10 ptrs, stride 4): Config menu descriptions
- `0x80091C84–0x80091CB4` (13 ptrs to 11 distinct strings): Battle/cooking misc messages
- Plus direct `lui`/`addiu` and `$gp`-relative code references (e.g. `0x800B7264 -> 0x800106CC` memory card title, `0x800B7A28 -> 0x80012DB8`).
- **Fixed-stride inline tables (no pointers):**
  - `0x8008B5B0` (stride 9): Status ailment names (`どく`, `こうねつ`, `こごえ`)
  - `0x8008B5CC` (stride 10): Seven padded fields starting with two copies of `ひかり`, then a short final `ぜん` at `0x8008B612`.
  - `0x8008A73C` (30 × 31 bytes): status messages. Keep the initial newline. Code at `0x8004D164` uses the second set at `0x8008A873`, skipping that newline.
  - `0x8008AF54` holds 12 × 12 bytes for spells/summons followed by an 8-byte fallback. Party names start after an initial newline at `0x8008B08D` (10 × 19) and `0x8008B14D` (12 × 13), with LF separators.
  - `0x8008E0E4` (8 × 17), `0x8008E2D0` (13 × 17), `0x8008E3B0` (3 × 16) hold equipment and status fields including numeric templates.
- **ASCII/halfwidth-to-SJIS conversion data** at `0x80088410..0x800885C3` is excluded (used by `0x800194AC`).

## Where the English lives (phase 6)

- **Scenario:** `messages/<scene>.json`, one entry per dialogue box, made by `tools/units.py` (its docstring describes the fields). `script/SN` stays the
  record of the original operands. A box is a run of consecutive `10` operands pushed last line first; identical boxes in all scenes share one entry, and
  `refs` names every occurrence as SCENE:first-last operand. The build puts `pre` and `post` back around the text, wraps the English with `tools/fit.py`
  (36 cells, 4 rows, 3 under a speaker's name) and spreads the lines over the operands; more pages than the original go in one operand with `{wait}{reset}`.
- **Speaker names:** `messages/_speakers.json`, once per name; exceptions by scene in `messages/speaker_scenes.tsv` (ふくちょう is Co-Pilot on the plane, しゅふ is Househusband in MNT01_03).
- **Everything else:** the `en` fields of `script/SLPS/SLPS.json` and `script/BATTLE/*.json`.
- `tools/batches.py lint` checks all of it: every line translated, control codes, widths, byte limits of fixed fields, glossary, encoding.

## Phase 4 extraction and checks

Run `python -X utf8 tools/extract.py --check` from the repository root. It checks both dump hashes, unpacks to a temporary directory, decodes and re-encodes each field and compares the Japanese and source metadata against `script/`. It ignores translations, notes and translation progress but checks the data flags. Without `--check` it generates the script and refuses to overwrite existing files unless explicitly forced. `--lang` selects the translation field (default `en`).

Each JSON file contains an ordered list with the IDs accepted by `tools/debug/view_strings.py`. An empty scene has an empty list. `offset` is absolute in the unpacked source file (including the sector offset in SN.A). `size` is the original payload byte count, excluding terminators and framing. `max` is a fixed field's byte capacity or null for variable strings. It says nothing about screen width or relocation safety. `box` is a provisional group for the marker pass. Keep spaces and control tokens intact. Scenario `{var:XXXXXXXX}` carries the four raw argument bytes, including the flags.

- SN `ptr` lists zero-based operand indexes within the scene. The 40,822 relocations match every opcode `10` exactly once. All 876 members parse to their declared ends, including 63 with no strings. The archive gaps contain only sector fill (`FF`).
- SLPS `ptr` lists RAM addresses of pointer **words** in the tables above. The check resolves 456 non-null words. An empty list can still have code references via immediates, base arithmetic or `$gp`. Check these before relocating. Two apparent unaligned pointers at `8008B6E9` and `8008B74D` straddle battle parameter bytes. Neither is a string pointer.
- BATTLE uses part and ordinal, with no individual pointer words. Preserve the empty space between records. Some consecutive messages share an aligned group.
- `status: data` keeps IDs, control-only entries, blank fields, numeric templates and the developer note in sequence. Skip them during translation and marker insertion.
- Phase 5 also excludes 80087527 (inside the original symbol list between YEN and I_NAME), 8008E358 (status scratch overwritten by the party name), and 800B7960 (only the target macro). See [the English engine notes](english.md) for the revised box mapping and renderers.

The independent scan checks for Shift-JIS runs across the three full binaries and single glyphs in the three SLPS ranges. Exclusions cover the conversion and FONTX2 tables, post-NUL status padding and isolated byte pairs in stat data. The SN scan accounts for relocations whose low bytes resemble a Shift-JIS lead before the next record. The check cannot identify text assembled by code, prove a record is displayed, or cover lettering drawn as graphics or movie frames. See [graphics.md](graphics.md) for that survey.
