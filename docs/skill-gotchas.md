# Skill gotchas

- `references/platform-ps1.md` — mkpsxiso 2.30 combines split BIN tracks. Compare the output against the input tracks in order and add the data track's sector count to both audio indexes when checking the single-file cue.
- `references/pipeline.md` — Check both ends of fixed-width tables. Pal's enemy names start one byte after the section delimiter because of an initial LF. Reading from the delimiter silently drops the final byte of every field.
- `references/pipeline.md` — A scenario relocation ending in a Shift-JIS lead can make a text scan start before the next string. Validate the relocation against the opcode stream before classifying that overlap.
- `references/platform-ps1.md` — Pal's 12 px sprites had a 14 px default advance. Compare the ink after spaces as well as on a row of solid letters. The space branch halves the advance.
- `references/pipeline.md` — A two-byte newline drew the old blank atlas slot zero. Adding an exclamation mark there exposed a stray glyph before each menu row.
- `references/platform-ps1.md` — Check for single-byte writes to the inside of a string. Pal rewrites the second byte of a Japanese particle during damage calculation.
