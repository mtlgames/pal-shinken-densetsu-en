# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. No build yet.
- **Done:**
  - Phase 0 (setup): repo wired, tools fetched, original disc boots headless to the title menu (`tools/routes/boot.txt`), emulator self-check passes, guard hook verified.
  - Phase 1 (research & recon): full RE notes recorded and verified in `docs/re/` (`disc-and-compression.md`, `text.md`, `memory-and-freespace.md`, `graphics.md`, indexed in `docs/re/README.md`). Key findings:
    - No earlier English fan patch exists; partial GameFAQs intro guide only.
    - All 7 `.A` archives (`A/SN.A`, `MN.A`, `MP.A`, `EV.A`, `PT.A`, `CH.A`, `SE.A`) are indexed in `SLPS_003.46` at `0x800ACB64` (24-byte `{name[16], sector, size}` tables at `0x800A0860..0x800ACBF0`).
    - Compression is standard Philip Gage BPE (`0x80075538`), used for TIM graphics and sprite chunks; **no text is compressed**.
    - All ~26,800 Japanese strings are uncompressed Shift-JIS kana + fullwidth symbols (`0x8140..0x8396`, no kanji font) across `A/SN.A` (876 `*.BIN` files, 25,114 JP strings), `BATTLE.B` (626 messages + 189 enemy names), and `SLPS_003.46` (~889 strings across `.rodata`/`.data`/`.sdata` + 11 pointer tables). Seven battle kanji (`敵`, `味`, `数`, `術`, `具`, `状`, `属`) are runtime placeholder macros (`0x800313C0`).
    - Dual text renderers verified: (1) dialogue box `0x800805F0`/`0x80080C38` using embedded `FONTX2GALMARUF` 12×12 1bpp font at `0x800B3AC4` (verified live in PCSX-Redux on attract demo frame 1850); (2) menu/HUD small font `0x80039140` using `_BATTLE.P` chunk 0 8×11 4bpp atlas (which already includes full ASCII `0x20..0x7E` in ASCII order!).
    - Critical original engine bug found: `load_sn` (`0x80014B10`) reads `A/SN.A` strings into `$sp+0x38` right below `sym_remap[256]` at `$sp+0x58` (32-byte gap) — patch to a static buffer in Phase 5.
    - Full graphics-text survey (`docs/re/graphics.md`) cataloged all UI/title/menu/battle/minigame/credits graphics (`_LOGO.P`, `_OPN.P`, `A/EV.A:E338.P`, `SAVE.TI`, `_BATTLE.P` c0/c1/c2, `A/EV.A:MG04.P`, `MOV/END.STR` credits) plus diegetic modern-Japan map signs in `A/MP.A`.
- **Next:** Phase 2 (Debug tool): build `tools/debug/warp.lua`, `tools/debug/scenes.tsv`, `tools/debug/save.py`, and string viewer (`scene_states.py regen` exits 0). Starting RAM addresses (money `0x800B7870`, map ID `0x800B7E34`, text windows `0x800D7420`, loaded scenario `0x800B72C4`, plus PAR stat addresses) are recorded in `docs/re/memory-and-freespace.md`.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) physical keyboard input in the PCSX-Redux window is unconfirmed: this run was unattended and only scripted input was tested, which works. To check: open `tools/pcsx/pcsx-redux.exe`, load the disc and press Enter (Start) at the title.
