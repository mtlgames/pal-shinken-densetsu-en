# Skill gotchas

- `references/platform-ps1.md` — mkpsxiso 2.30 combines split BIN tracks. Compare the output against the input tracks in order and add the data track's sector count to both audio indexes when checking the single-file cue.
- `references/pipeline.md` — Check both ends of fixed-width tables. Pal's enemy names start one byte after the section delimiter because of an initial LF. Reading from the delimiter silently drops the final byte of every field.
- `references/pipeline.md` — A scenario relocation ending in a Shift-JIS lead can make a text scan start before the next string. Validate the relocation against the opcode stream before classifying that overlap.
