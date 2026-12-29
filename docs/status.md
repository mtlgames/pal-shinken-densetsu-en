# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translation and graphics redraws are next. The current disc is the diagnostic marker build.
- **Done:**
  - Phase 0 (setup): repo wired, tools fetched, original disc boots headless to the title menu (`tools/routes/boot.txt`), emulator self-check passes, guard hook verified.
  - Phase 1 (research & recon): full RE notes recorded and verified in `docs/re/` (`disc-and-compression.md`, `text.md`, `memory-and-freespace.md`, `graphics.md`, indexed in `docs/re/README.md`).
  - Phase 2 (debug tool): `python -X utf8 tools/debug/check_phase2.py` exits 0 (`48/48 ok: 45 scenes -> work/states, 3 saves`, plus string viewer across all 3 text sources).
    - `tools/debug/warp.lua` + `tools/debug/scenes.tsv`: 45 cold-boot scenes with RAM proof flags and distinct proof shots covering title, attract demo, config/controller screen, save/load, all field menus & submenus (command diamond, items + description, equip + description, status/stats/scrolls, magic/summons), shops (street stall `ROTEN_MENU`, equipment shop, restaurant), battles (party select, command diamond, Pal dog skills, battle magic/summons, battle items, Shrine boss `EV_B63`, late boss `EV_B80`), game over, 5 minigames (`EV_MG04`/`11`/`15`/`22`/`30`), all 17 major story regions/chapters (`KMS01`..`SMS01`), ending epilogue (`END01_01`), and `MOVIE.EXE` ending movie/credits (`MOV/END.STR`); plus opt-in `GOD=1`, `NOENC=1`, `FAST=1` cheats.
    - `tools/debug/make_base_save.lua` (generates `work/saves/base.mcd` in-game in `FUJ01_01`), `tools/debug/save_layout.md` (verified against `0x800246E8`/`0x80025264`: no game-level payload checksum, PS1 card directory XOR only), and `tools/debug/save.py` (CLI + `make-base` / `make-fixtures` producing `work/saves/fuj_base.mcd`, `fuj_max.mcd`, `fuj_low.mcd`, all 3 boot-verified to `FUJ01_01` map 8 via `--sav-cases`).
    - `tools/debug/string_viewer.lua` + `tools/debug/view_strings.py`: hooks `0x8002D060` via `L.on_exec`, splits multi-page strings, displays arbitrary `SLPS:`, `BATTLE:`, `SN:`, or `--tsv` IDs in the game's real dialogue box, logs `TEXT <id>` for `textcover.py`, and generates 2× cropped dialogue contact sheets.
    - Unit tests in `tests/test_debug_tools.py`; all Phase 2 RAM addresses promoted from `guess` to `verified` in `docs/re/memory-and-freespace.md`.
  - Phase 3 (identity build): `python -X utf8 tools/build.py --identity` exits 0. Both tracks match byte for byte in `build/pal_en.bin` (SHA-1 `28a22bf90202b65cb4cbb5ecdd1be35bad91cdd1`), and `build/pal_en.cue` has the correct single-file indexes. PCSX-Redux cold boot reached the title menu (`work/qa/smoke/final.png`). `tools/check.py` passed all 8 tests, including a staged edit reaching the rebuilt disc.
  - Phase 4 (extract): `python -X utf8 tools/extract.py --check` exits 0. Fresh unpack, coverage scan and exact byte round trips for 31,123 records (628,726 bytes) in 881 JSON files under `script/`. 26,810 translation candidates, 4,313 marked data. All 40,822 scenario references and 456 SLPS table pointers resolve. See `docs/re/text.md` for field layout, exclusions and limits.
    - Fixed the viewer's enemy and fixed-width SLPS name boundaries. All IDs resolve to the original bytes. PCSX-Redux displayed three samples (`work/qa/extract/sheet.png`). `tools/check.py` passed with 13 tests.
  - Phase 5 (engine and markers): `python -X utf8 tools/check_phase5.py` exited 0. The marker build boots, writes a save and renders all 95 printable ASCII glyphs in both fonts. Ten cold-boot routes, three viewer pages and 16 measured groups passed with zero box problems. Reclassified three SLPS rows as data. Current totals are 26,807 candidates and 4,316 data rows. `tools/check.py` passed all 17 tests.
    - `tools/build.py --marker` inserts markers and the engine. The plain build is still Japanese. See `docs/re/english.md`, `docs/boxes.tsv` and the generated ID-to-group export `work/qa/marker/ids.tsv`. The 256-byte reader and rebuilt SN archive used a peak single-file pool of 10,726/13,312 bytes. Recheck combined arena usage with final translations.
  - Phase 6 (translation and redraws): `python -X utf8 tools/check_phase6.py` exits 0.
    - All 8,528 entries are in English: dialogue in `messages/` (whole boxes, `tools/units.py`), names in `messages/_speakers.json`, the rest in `script/SLPS` and `script/BATTLE`. Codex reviewed all 59 batches and read all 22 chapters in story order; its findings, Minor ones too, are applied. Reports: `work/review/`, `work/qa/story/`.
    - 20 pictures and 23 credits cards are redrawn (`docs/re/graphics.md`, section 3). All pack smaller than the originals.
    - Decisions made on the way: D9 to D16 in `docs/decisions.md`.
- **Next:** Phase 7. Nothing of phase 6 is in the build yet. In this order:
  1. Insert `messages/` into `A/SN.A` (format: `docs/re/text.md`, "Where the English lives"). `tools/fit.py` must do the wrapping: the text was checked with it. Apply `messages/speaker_scenes.tsv`. Recheck the scenario pool in RAM with the final text.
  2. Insert the SLPS and BATTLE text. `tools/batches.py check` already holds fixed fields to their byte limits.
  3. Engine: menu font (`tools/menufont.py`), the yen sign at 0x5C in both fonts, icon words as 32x8 sprites. All three are described under "What phase 7 has to do" in `docs/re/graphics.md`.
  4. Pictures, credits movie, every copy of the town tilesets.
  5. Then `tools/check.py`, `romdiff.py` and the marker path kept apart from the real build.
- **Look at in the game (phase 8):** the twins' boxes split in two halves (EV_138, COH01_03); BATTLE:1:58 says Bamboo Sword where the item is probably the Old Plate, as in the original; `{target} gang` (SLPS:0x800B7958); Ushirogami's menu with the longest place names.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) physical keyboard input in the PCSX-Redux window is unconfirmed: this run was unattended and only scripted input was tested, which works. To check: open `tools/pcsx/pcsx-redux.exe`, load the disc and press Enter (Start) at the title.
