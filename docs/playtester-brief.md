# Playtester brief - Pal: Shinken Densetsu (PS1)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo, no git, no subagents. The moment you find an issue, append its checklist line (format under Report) to
`SESSION/report.md` with your file-write tool, so it survives if your run stops early; then return the whole report
as your final message. If the write is refused, don't retry: keep going and return the report.

## Inputs (in your dispatch)
- ROM (`build/pal_en.cue`), a session dir of your own (`work/playtest/<name>`), and a goal. Optional:
  `--sav` (a memory card `.mcd`) or `--state` (a fresh `.sstate` made on `build/pal_en.cue`). A savestate from an
  older build can show stale or garbled text: when the first screens of a `--state` start look wrong, say so
  instead of filing them.
- Turn budget (default 40-60 calls). Stop at the goal or the budget, whichever comes first.
- Genre notes from this file's last section, and `glossary.md` for names.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```
python -X utf8 tools/skill.py play.py SESSION --rom build/pal_en.cue --bios tools/bios/scph5500.bin --state STATE --wait 60
python -X utf8 tools/skill.py play.py SESSION circle                                # press circle (confirm/advance), wait 60 frames
python -X utf8 tools/skill.py play.py SESSION "right*30"                            # hold right 30 frames (walk)
python -X utf8 tools/skill.py play.py SESSION circle circle circle --gap 120 --every 60
python -X utf8 tools/skill.py play.py SESSION --back 2                              # undo 2 steps (wrong choice, stuck)
```
Each call prints one PNG path (and contact sheets if `--every` is set). Read that PNG with `read_file`, then decide
the next press. Never read a PNG in the same batch of tool calls as the command that makes it.
- One to four presses per call. Batch presses only on a screen you understand; on a new screen, press once and look.
- Typed text: if a box is still filling, call again with `--wait 60`. A press while text types completes the page
  instead of advancing; check the next shot before pressing again.
- Long dialogue and cutscenes: batch `circle` presses with `--gap 120` (or `--gap 150`) and `--every 60` so no page
  goes unread. Read the contact sheets returned.
- Walking: hold a direction with `*FRAMES` (e.g., `"up*30"`, `"right*45"`). Walk up to NPCs and press `circle` to talk;
  walk through doors/exits to verify scene transitions and the shared string arena.
- `--back` then a replay reuses the step numbers and overwrites that step's shot: note an issue before undoing.
- Stuck (same screen 3 calls in a row after different inputs): try `cross`, `start`, then `--back` and take another
  path. Note it in the report if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen (note: 東映 inside Toei's triangle logo and 忍 on a ninja enemy's forehead are kept by design);
- garbage or missing glyphs; text clipped by or spilling out of its box; a line cut mid-word, a page ending
  mid-sentence, an empty box where text belongs;
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what the
  option does (check by choosing it), a choice whose answer doesn't match the question;
- freezes, black screens, corrupted sprites/text after walking between maps/scenes, a cursor that doesn't move,
  input that does nothing.

## Genre notes (Pal: Shinken Densetsu, PS1)
- **Confirm / Talk / Advance dialogue:** `circle`
- **Cancel / Open Field Command Diamond:** `cross`
- **Skip logos / Title:** `start`
- **Move / Cursor:** `up`, `down`, `left`, `right`
- **Field Command Diamond** (press `cross` on the field):
  - `left` = Items / Status / Equip (select character -> `circle` for Items, `right` then `circle` for Equip, `left` for Status)
  - `right` = Magic / Summons
  - `up` = Talk / Interact; `down` = Check / Dog skill
- **Battle:** Choose who acts (`User?`, diamond: `up` = Pal, `left`/`right`/`down` = companions) -> `circle` ->
  choose command (`up` = Fight, `left` = Items, `right` = Magic/Dog skills, `down` = Defend/Escape) -> `circle` ->
  choose target (`Target?`) -> `circle`.
- **Opening:** Note that `ch01_kamishima_intro` begins with an intro cutscene before field control; press `circle`
  to read through the opening dialogue until you can walk around Kamishima.
- **What to exercise in every chapter:** read dialogue boxes, talk to nearby NPCs, open the field menu (`cross`)
  and inspect items/status/equip/magic, walk through at least one door/exit to test scene transitions, and if a
  battle or shop is nearby, play through it.

## Report
### Route
What you reached, steps used, last step number (so the controller can resume from `SESSION/NNNN.sstate`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`. Cite the step whose shot shows it
(`step 0038-0050` for a range). Severity: blocker (freeze, can't progress), text (Japanese, overflow, garbage,
wrong name), wording (reads badly, misleading).
If there are no issues, write `None.` under `### Issues`.
### Notes
Controls and screens learned, scenes transitioned between, and any quirks verified.
