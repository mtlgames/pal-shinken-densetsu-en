# Skill gotchas

- `references/platform-ps1.md` — mkpsxiso 2.30 combines split BIN tracks. Compare the output against the input tracks in order and add the data track's sector count to both audio indexes when checking the single-file cue.
- `references/pipeline.md` — Check both ends of fixed-width tables. Pal's enemy names start one byte after the section delimiter because of an initial LF. Reading from the delimiter silently drops the final byte of every field.
- `references/pipeline.md` — A scenario relocation ending in a Shift-JIS lead can make a text scan start before the next string. Validate the relocation against the opcode stream before classifying that overlap.
- `references/platform-ps1.md` — Pal's 12 px sprites had a 14 px default advance. Compare the ink after spaces as well as on a row of solid letters. The space branch halves the advance.
- `references/pipeline.md` — A two-byte newline drew the old blank atlas slot zero. Adding an exclamation mark there exposed a stray glyph before each menu row.
- `references/platform-ps1.md` — Check for single-byte writes to the inside of a string. Pal rewrites the second byte of a Japanese particle during damage calculation.
- `references/translation.md` - When a game stores one operand per window line, `batches.py` needs whole boxes: assemble units first (`tools/units.py`), deduplicate them, and keep the operand references on each unit.
- `assets/batches.py` - `story()` sees only the files its adapter names. Lists with no story order (names, menus) must be left out of the "in no chapter" count, or `chapters` never exits 0.
- `assets/batches.py` - The leading-blank rule rejects a line whose hanging indent under a dropped opening quote is dropped as well.
- `scripts/review_agent.py` - Codex takes about 160 s for 120 entries at high effort. A pool of 16 at once ran without errors; a report without "### Assessment" is a cut-off run.
- `references/translation.md` - Ask reviewers for `suggested EN: "whole line"`: findings then become `batches.py fix` rows with no retyping, and Minor findings cost nothing to apply at once.
- `assets/batches.py` - `split` skips rows that already have English, and `chapters` leaves out names and menus: tables translated in the terms pass are then reviewed by nobody (843 lines here). Count the ids of all pairs files and chapters against the script.
- `scripts/qa_gate.py` - `verdict` can turn an old report into a verdict for text the reviewer never saw. Store the hash of the reviewed file beside the report and refuse the report once the file differs (`tools/review.py`).
- `scripts/rectcover.py` - It tests each rectangle alone, so touching icon cells fail although the neighbour is cleared too. Test the strokes against all cleared cells together (`leftovers()` in `tools/gfx.py`).
- `references/graphics.md` - A redrawn tileset still carries the original art. Keep it out of git and commit the script that draws it.
