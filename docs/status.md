# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. No build yet.
- **Done:** Phase 0 (setup): repo wired, tools fetched, the original disc boots headless to the title menu
  (`tools/routes/boot.txt`), the emulator self-check passes, the guard hook blocks the canary in session.
- **Next:** phase 1. Starting points, seen in passing and not analysed:
  - `dumpsxiso` unpacks the disc (command in AGENTS.md): `SLPS_003.46` and `MOVIE.EXE`; archives `A/*.A` (CH, EV, MN,
    MP, PT, SE, SN); `*.P` and `BATTLE.B`; `AFTER/**/*.TI`; one movie, `MOV/END.STR` (96 MB). Track 2 is CD audio.
    Guess from the names only: `EV.A` holds events and `MN.A` menus.
  - Left alone at the logos, the game goes into an attract demo with a dialogue box (about frame 1800 of a cold boot):
    a cheap place to catch the text engine drawing.
  - The title menu buttons are already English (START / CONTINUE / CONFIG). The logo's subtitle 神犬伝説, the Toei
    Video company card and the tabs on the save slots after START or CONTINUE are Japanese graphics.
  - No search for an earlier fan patch or official English names has been made yet.
- **Open bugs:** none.
- **Waiting on the user:** (not blocking) physical keyboard input in the PCSX-Redux window is unconfirmed: this run was
  unattended and only scripted input was tested, which works. To check: open `tools/pcsx/pcsx-redux.exe`, load the
  disc and press Enter (Start) at the title.
