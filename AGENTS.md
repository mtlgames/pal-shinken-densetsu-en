# Pal: Shinken Densetsu (PS1, SLPS-00346) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `<SKILL_DIR>/SKILL.md`; `python tools/skill.py` prints the directory holding its SKILL.md). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Once per clone: `git config core.hooksPath tools/hooks`
- Setup:    `python -X utf8 tools/doctor_check.py`  (phase 0 check, boots the original disc)
- Check:    `python -X utf8 tools/check.py`  (dump hash, tests, lint; the pre-commit hook runs this)
- Extract:  `python -X utf8 tools/extract.py --check`  (fresh unpack, coverage, round trips and script comparison; omit `--check` only for initial generation)
- Build:    `python -X utf8 tools/build.py`  -> build/pal_en.cue + .bin, the English disc (checks the dump first; needs the redraws, see Graphics). `--identity` rebuilds without edits and compares both tracks and cue indexes; `--marker` is the phase 5 probe disc.
- Disc check: `python -X utf8 tools/check_phase7.py`  (check, build, and no byte written outside what the build owns)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/pal_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke` (original: `"rom/Pal - Shinken Densetsu (Japan).cue"`)
- Warp:     `python -X utf8 tools/skill.py emu.py build/pal_en.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 2500 --sheet` (names: `tools/debug/scenes.tsv`; cheats: `GOD=1`, `NOENC=1`, `FAST=1`; never ask the user to play to a scene)
- States:   `python -X utf8 tools/debug/check_phase2.py [--rom build/pal_en.cue] [--resume]` (regenerates `work/saves/*.mcd`, `work/states/*.sstate` + proof shots via `scene_states.py regen`, and tests the string viewer)
- Save:     `python -X utf8 tools/debug/save.py edit work/saves/base.mcd work/saves/out.mcd --money 999999 --level 99 --all-items 9` (layout: `tools/debug/save_layout.md`; generate base: `save.py make-base`)
- Viewer:   `python -X utf8 tools/debug/view_strings.py --out work/qa/sv --id SLPS:0x80010E20 --id BATTLE:0:0 --id SN:KMS01_01.BIN:2 --sheet`
- Text:     `python -X utf8 tools/batches.py lint` (every rule); change lines with `batches.py fix FILE --since none` (id, tab, English); `tools/repeats.py` lists one Japanese line worded two ways; after any text change run `tools/review.py story` and `tools/review.py tables` (codex reads only what changed), settle the findings in the script or in `docs/polish.md`, then `tools/review.py status`. Dialogue is in `messages/` (made by `tools/units.py`), the rest in `script/SLPS` and `script/BATTLE`
- Graphics: `python -X utf8 tools/gfx.py export`, then `tools/gfx_draw.py` (redraws, not in git), then `tools/gfx.py check`; credits: `tools/gfx_credits.py`
- Tours:    `python -X utf8 tools/tour.py maps|screens|play|messages|boxes [NAME ..]` (sheets in `work/qa/tour/`, English | original; `boxes` takes 8 minutes: run it in the background and don't build meanwhile), `tour.py strings`, then `qa_gate.py init|todo`, `vqa.py codex` (usage: `docs/re/qa.md`)
- QA check: `python -X utf8 tools/check_phase8.py`  (build, smoke, verdicts on this disc, text coverage, review status, centring)
- Release:  `python -X utf8 tools/release.py --version X.Y`  (written in phase 9; never publish without the user)
- Clean:    `python -X utf8 tools/skill.py clean.py`  (lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original disc: `rom/Pal - Shinken Densetsu (Japan).cue` + `(Track 1).bin` (data) + `(Track 2).bin` (CD audio) (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Unpacked disc: `work/disc/tree`, layout `work/disc/layout.xml`: `tools/mkpsxiso/mkpsxiso-2.30-win64/dumpsxiso.exe -x work/disc/tree -s work/disc/layout.xml "rom/Pal - Shinken Densetsu (Japan).cue"` (keep `-x` relative).
- Emulator: this repo's own copy in `tools/pcsx/` (PCSX-Redux QA fork qa-3, https://github.com/mtlgames/pcsx-redux/releases/tag/qa-3), BIOS `tools/bios/scph5500.bin`. Other tools: mkpsxiso v2.30, armips v0.11.0, xdelta3 v3.1.0. All gitignored; restore with `python -X utf8 tools/skill.py fetch_emu.py pcsx|psx-bios|mkpsxiso|armips|xdelta3 [--version V]`.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose. Independent reviews: codex, through the skill's `review_agent.py`.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- `emu.py` runs on its own, never piped (the guard blocks it): redirect to `work/logs/` and read the exit code.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
