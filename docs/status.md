# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started. The current build is the unedited Japanese disc.
- **Done:**
  - Phase 0 (setup): repo wired, tools fetched, original disc boots headless to the title menu (`tools/routes/boot.txt`), emulator self-check passes, guard hook verified.
  - Phase 1 (research & recon): full RE notes recorded and verified in `docs/re/` (`disc-and-compression.md`, `text.md`, `memory-and-freespace.md`, `graphics.md`, indexed in `docs/re/README.md`).
  - Phase 2 (debug tool): `python -X utf8 tools/debug/check_phase2.py` exits 0 (`48/48 ok: 45 scenes -> work/states, 3 saves`, plus string viewer across all 3 text sources).
    - `tools/debug/warp.lua` + `tools/debug/scenes.tsv`: 45 cold-boot scenes with RAM proof flags and distinct proof shots covering title, attract demo, config/controller screen, save/load, all field menus & submenus (command diamond, items + description, equip + description, status/stats/scrolls, magic/summons), shops (street stall `ROTEN_MENU`, equipment shop, restaurant), battles (party select, command diamond, Pal dog skills, battle magic/summons, battle items, Shrine boss `EV_B63`, late boss `EV_B80`), game over, 5 minigames (`EV_MG04`/`11`/`15`/`22`/`30`), all 17 major story regions/chapters (`KMS01`..`SMS01`), ending epilogue (`END01_01`), and `MOVIE.EXE` ending movie/credits (`MOV/END.STR`); plus opt-in `GOD=1`, `NOENC=1`, `FAST=1` cheats.
    - `tools/debug/make_base_save.lua` (generates `work/saves/base.mcd` in-game in `FUJ01_01`), `tools/debug/save_layout.md` (verified against `0x800246E8`/`0x80025264`: no game-level payload checksum, PS1 card directory XOR only), and `tools/debug/save.py` (CLI + `make-base` / `make-fixtures` producing `work/saves/fuj_base.mcd`, `fuj_max.mcd`, `fuj_low.mcd`, all 3 boot-verified to `FUJ01_01` map 8 via `--sav-cases`).
    - `tools/debug/string_viewer.lua` + `tools/debug/view_strings.py`: hooks `0x8002D060` via `L.on_exec`, splits multi-page strings, displays arbitrary `SLPS:`, `BATTLE:`, `SN:`, or `--tsv` IDs in the game's real dialogue box, logs `TEXT <id>` for `textcover.py`, and generates 2× cropped dialogue contact sheets.
    - Unit tests in `tests/test_debug_tools.py`; all Phase 2 RAM addresses promoted from `guess` to `verified` in `docs/re/memory-and-freespace.md`.
  - Phase 3 (identity build): `python -X utf8 tools/build.py --identity` exits 0. Both tracks match byte for byte in `build/pal_en.bin` (SHA-1 `28a22bf90202b65cb4cbb5ecdd1be35bad91cdd1`), and `build/pal_en.cue` has the correct single-file indexes. PCSX-Redux cold boot reached the title menu (`work/qa/smoke/final.png`). `tools/check.py` passed all 8 tests, including a staged edit reaching the rebuilt disc.
- **Next:** Phase 4 (Extract). Use `docs/re/text.md` to extract the executable, battle and scenario text to `script/`. Prove byte-exact decode/encode round trips and complete coverage of the text ranges. Keep the unedited disc check green.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) physical keyboard input in the PCSX-Redux window is unconfirmed: this run was unattended and only scripted input was tested, which works. To check: open `tools/pcsx/pcsx-redux.exe`, load the disc and press Enter (Start) at the title.
