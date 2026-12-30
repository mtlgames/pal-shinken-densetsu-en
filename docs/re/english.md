# English engine and marker disc

Run `python -X utf8 tools/check_phase5.py` from the repo root with the skill, original dump, armips and emulator installed. To rebuild just the test disc, run `python -X utf8 tools/build.py --marker`. Plain and identity builds still use the original tree. The marker build deliberately replaces prose with diagnostic text. Do not distribute it.

## Reading the probe results

- `work/qa/marker/ids.tsv` maps each script ID to its measured group, marker (including controls) and encoded bytes. Markers use base 36 in original file order, including skipped rows. SN has three digits, SLPS two, and BATTLE has a B prefix. Short fields may omit brackets. The card prefix, location/level format, suffix letters and very short fragments use their available space. Search with the source and scene as well as the tag.
- `work/qa/marker/text.tsv` is the input to `boxes.py`. Its columns are ID, group, displayed Japanese and displayed probe. Use the group mapping from this export for batching. The phase 4 JSON boxes describe the source tables. In particular, an SN string followed by the integer opcode and call 6 is a list choice. The `travel` warp exercises the USI_MENU list.
- [Box measurements](../boxes.tsv) give **English character counts**. Each ASCII cell is six pixels. For `px` groups the original small font uses eight pixels per kana, so the checker compares English against the measured pixel span instead of counting Japanese as two Latin letters. `self` means pre-wrap at stored breaks in English. The game counts half cells and can split words. Some Japanese battle lines rely on that behaviour. Keep the original wait, page, reset and newline structure across adjacent operands. Window 0 starts at (36,160), has four rows, and leaves the wait arrow outside column 36. The speaker occupies a row in this same window.
- Proofs and traces live in `work/qa/marker/<scene>/`. The save and config checks substitute full-width stress strings at the display call. The travel route also substitutes printable ASCII, then restores the list. `view/sheet.png` shows the viewer's three pages separately. The gate compares the glyphs in the raw dialogue and menu frames to the source bitmaps at their exact coordinates. The attract and battle routes exercise normal dialogue and button waits. A game-written card goes in `test.mcd`. The directory title is verified from the card itself, as the in-game save slot only displays the location and stats.

## Verified engine changes

`tools/english.asm` is assembled by armips in the disposable build directory. `tools/debug/disasm.py` prints original instruction ranges with Capstone, e.g. `python tools/debug/disasm.py 14b10-14b28`.

- Window input already accepts 7-bit bytes. Keep the ASCII code in the decoded window and map printable ink to FONTX2 slots starting at 8281 during drawing. The 12 px sprites normally advance **14** horizontally, or 12 in save windows. The patch uses 12 for double cells, six for space and Latin, and counts Latin as one half cell even on the wrap path. The 5-column art in `tools/latin.py` leaves a clear column between letters. The heart, badges and numeric glyphs survive. The patch reuses Japanese slots and requires a fully inserted script.
- The menu atlas uses slot zero for `!` and slot 32 for A. The original 89FC newline fell through to a blank sprite at zero. Skip drawing on both newline paths. The advance and row start use the spare word at sp+1C. The list builder pads to 16 bytes in **pairs**, then appends a space and quantities or prices. Keep item storage even (pad odd names), and align the numeric column by the row byte offset. The atlas is the first compressed TIM in `_BATTLE.P`. The build round-trips its recompressed data and preserves the remaining chunks.
- The scenario reader now uses 256 bytes at 800B6100 in the retired font, including the second entry path at 80014CD0. Code occupies 800B6200–800B64FF. No heap changes. Each SN member is repacked with the original operand references, new sector and byte count, and FF sector fill. The largest probe pool uses 10,726 of 13,312 bytes. This is a per-member bound. Live objects can share that arena, so test transitions with final English as well.
- 80049AC4 copies 12 bytes from party-short to the party-long slots. 80049FBC then fills the status scratch field 8008E358. End fixed names with 8140 where the reader is 80031300 mode -1, including spells and elements. The enemy reader also stops at LF. The target box centres at three pixels per ASCII byte, with up to 16 letters plus a two-byte disambiguator. 800517B8 used to mutate a Japanese particle in the damage string. The English hook removes that write.
- Slot metadata is formatted separately from the memory-card directory. At 80026838 the game rewrites the title at byte 14, then changes the low nibble of byte 11 to the slot number. Keep seven fullwidth characters in the prefix including a fullwidth digit at position six. Budget **24 bytes total** for location, separator and level in the directory. Validate the final card in addition to the menu.

## The English build (phase 7, verified by `tools/check_phase7.py`)

`tools/build.py` calls `tools/insert.py`, which holds the whole insertion. `english.asm` is assembled with `FINAL` defined for the hooks the marker disc does not have.

- **Scenario:** `SN.A` is rebuilt with one pool record per distinct text, because a record shared by two boxes may need two English texts.
- **Yen:** byte 0x5C in both fonts. The loader skips a `$` that follows 0x5C (80014B54); that check is removed.
- **Executable strings:** written in place. The ones that outgrow their slot (pointer-table strings only, proven free of code references) move to the freed slots and the retired font at 800B5B76-800B60FF.
- **`BATTLE.B`:** messages are found by counting NUL-terminated strings and the loader sizes its buffer from the file, so parts 0-2 grow as needed. 800308D8 expands a message into a 128-byte buffer: `insert.py` checks it.
- **Icons:** the calls at 8002D840 (commands, faces), 80036908 (item tabs) and 80034990/349E8/34B20/34B44 (badges) go through a stub that swaps a listed 16x16 cell for its word. The DONE mark in battle has its own call, 8002D8F4, through a second stub. The badge pair (ENEMY ALL) uses narrow plates; it starts at the original x (0xAC) and only its second plate moves (80034B38), so it clears the shop's money panel.
- **Enemy name plate:** 80039458 makes each letter's background as wide as the letter; 8002F1F4 calls `tag_width`, which adds up the real letter widths to centre the plate.
- **Card title:** `ＰＡＬ：Ｆ１　Ｌｖn`. The BIOS card manager reads Shift-JIS only, so the location is left out of the directory title (80026830 passes the level to the format).
- **Redraws** go back at the same length (`gfx.packed_to`: empty BPE blocks pad the stream), so no archive table changes and every copy of a town tileset is replaced by bytes.
- **Credits:** `tools/strvideo.py` re-encodes the frames listed in `gfx/fades.tsv` (the cards cut without fades). A frame must end with the 10-bit code `0111111111`, or the console's decoder stops the movie.

- **Window length:** the loader (800805F0) decodes one string into 512 halfwords but then stores zero at halfword 255 (8008079C). The Japanese never passes 213, the English does (Komainu's scroll tutorial, `SLPS:0x8008D8B8`, 361). The store is NOPped; nothing else touches halfwords 255-511. `insert.py` refuses a load that could reach 512 after wrapping and substitution (`fit.loaded`).
- **Appended strings:** the game copies a party name (or `Team <name>`), then writes a second string at the returned length: ailments (80048e00, 8004d180), stat changes (80048fc0), battle actions (8003054c, 80039ea0), the magic wall (80051158). `palscript.lead()` reserves those cells on the first row, in lint and in the build. A new caller of this kind needs a line there.
- **Ailment records** (30 of 31 bytes at 8008A73C) are read from byte 1, past the Japanese newline. The build keeps the newline and puts the space at byte 1.
- **Item pad:** the space that makes an item name even is dropped when the name is copied into a message (80031550).
- **Waits:** `{wait}` sets the window byte 800D7424 to 1 and the caller's loop acknowledges it with 2 (8008203C). The field examine box never does, so `view_strings.py --whole` writes it, to replay a string as one load.
- **Write log:** the build saves `build/pal_en.writes.json`. The check reads every executable write back (`tools/romdiff.py`), follows each moved string's pointers, compares the other rebuilt files by hash and each credit frame with a fresh encoding.

- **Variables in scenario text** (phase 8): the formatter 80014040 writes normal letters and digits instead of full-width ones, and the scales
  minigame (8005A5B0) prints its weight as a number. `{number}` in a battle message (800314C4) is squeezed to normal digits after
  the game wrote it. All in `tools/english.asm`. The money and status screens keep the menu font's own digits.
- **Menu letters** (phase 8): capitals fill rows 3 to 9 of the 12-row cell (`insert.menu_glyph`), so they stand in the middle of bars and
  plates like the Japanese. The game drew only 11 rows of a cell; 80039400 and 80039430 now say 12, for the descenders.
- **Curio panel:** the 60 descriptions from 8009108C on are drawn in the menu font, two rows of 264 px. `palscript.curio` wraps them in pixels; a
  third row would land on the frame.
- **End of a summon:** `%s's effect wore off!` (80010500) goes into the dialogue window; the counters are halfwords at 800885C8.

## Limits for translation and insertion

Measure every final line after expanding macros. The probe reserves 18 cells for an actor or target, 16 for a scenario variable, 14 for a number (seven full-width digits, 800314C0), 12 for an item, 10 for a spell and eight for status or element. These are stress values. Trace the actual substitutions and suffixes during insertion, especially mixed numeric formats and messages assembled across records. Battle message buffers can be only 128 bytes. The marker disc keeps the loader's cut at halfword 255; the English build removes it (above).

Screen space and storage are separate. The probe stays within the original static fields and preserves BATTLE record starts, separators and section sizes. Do not truncate a translation to the marker's length. Relocate short pools with verified references or change their readers. Preserve all control operands and script data. Encode literal brackets as ASCII bytes directly, since the extraction table treats a bracketed pair of hex digits as a raw byte. Reserve the scenario dollar sign for interpolation.

The gate covers the extracted IDs and representative layouts. It cannot prove every call site, all shared-arena peaks, English line composition, graphic lettering or video frames. Redraws, final insertion and the complete translation tour remain separate phases.
