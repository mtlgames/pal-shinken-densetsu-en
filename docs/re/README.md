# Reverse-engineering notes

One file per subsystem (disc/compression, text/fonts/pointers, memory/free space, graphics text). Every finding is
marked with its verification status:

- **verified** - proven by disassembly, byte-exact roundtrip/unpack, or live emulator breakpoint/screenshot.
- **guess** - inferred from byte patterns or partial traces; promote to verified before code depends on it.

Addresses are for the original disc in `rom.sha1` (`SLPS_003.46`, Japan standard release, 1997-04-25) unless noted
otherwise.

| File | Covers | State |
|---|---|---|
| [disc-and-compression.md](disc-and-compression.md) | Prior work, disc layout, EXE headers, 7 `.A` archive tables, chunk containers, Philip Gage BPE compression | verified |
| [text.md](text.md) | Shift-JIS encoding, dual text engines (`FONTX2GALMARUF` 12×12 + `_BATTLE.P` 8×11), control codes, 7 battle placeholder kanji, `A/SN.A` scenario format, `BATTLE.B`, EXE pointer tables & text ranges | verified |
| [english.md](english.md) | Phase 5 marker disc, ASCII rendering, measured windows, in-place records and RAM constraints | verified on the marker routes |
| [qa.md](qa.md) | Phase 8: the five tours, a visual review round, the gate | verified |
| [memory-and-freespace.md](memory-and-freespace.md) | RAM map, `$gp`, BSS, double-ended bump allocator, EXE zero-run audit, free-space strategy, critical buffer limits, PAR addresses for Phase 2 | verified |
| [graphics.md](graphics.md) | Full graphics-text survey across standalone `.TI`/`.P`, `A/EV.A`, `A/MP.A`, `A/MN.A`, `A/PT.A`, `A/CH.A`, and `MOV/END.STR` ending credits | verified |

## Prior work & reference check (verified)
- **Earlier English fan patches:** None exist (verified by web search across ROMhacking.net, GameFAQs, Reddit, PSX Datacenter).
- **Partial guides:** A short English intro script guide by Thomas Lipschultz (Wyrdwad) exists on GameFAQs (~first 30 min).
- **Official Western release:** None. Romanisation follows `docs/decisions.md` D2 (official English where present on-disc — e.g. `PAL`, `START`, `CONTINUE`, `CONFIG` — else Hepburn without macrons).
- **Japanese resources:** Game Catalog @Wiki (`PAL -神犬伝説-`), Japanese PAR cheat codes (addresses recorded in [memory-and-freespace.md](memory-and-freespace.md) for Phase 2).
