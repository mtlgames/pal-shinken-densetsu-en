# Memory map, free space, buffer limits, and debug addresses

## RAM map (`SLPS_003.46`, verified by crt0 `0x8006951C` & heap init `0x80074438`)

| RAM Range | Size | Purpose |
|---|---:|---|
| `0x80000000–0x8000FFFF` | 64 KB | PS1 BIOS / kernel |
| `0x80010000–0x80013BFF` | ~15 KB | `.rodata` (strings, jump tables, PSYQ SDK strings) |
| `0x80013C00–0x80082CDF` | ~444 KB | `.text` (main game code + PSYQ libs) |
| `0x80082CE0–0x8008750F` | 18,480 B | **LIVE runtime buffers in `.data`** (zero-filled in EXE; includes expanded dialogue string buffer at `0x80082CF0` — verified live in `work/qa/recon_attract/log.txt`) |
| `0x80087510–0x800B3AC3` | ~182 KB | `.data` (scenario opcode buffer `0x80087510`, string tables, item/map tables, 7 archive directory tables `0x800A0860..0x800ACBF0`) |
| `0x800B3AC4–0x800B663D` | 11,130 B | `FONTX2GALMARUF` 12×12 1bpp bitmap font (462 slots × 24 B + 42 B header) |
| `0x800B6640–0x800B6E5F` | 2,080 B | Ordering table arrays (`0x800B6640`, `0x800B6A40`, 256 words each) |
| `0x800B6E60–0x800B7BA3` | 3,396 B | `.sdata` (`$gp = 0x800B6E60`) |
| `0x800B7BA4–0x800D9F5F` | ~140 KB | Static BSS (includes VRAM glyph cache `0x800D6DAC..0x800D741F`, 5 text windows `0x800D7420..0x800D89D7`, etc.) |
| `0x800D9F60–0x801B735F` | 906,240 B (`0xDD400`) | **Double-ended bump allocator heap** (`0xC98($gp)` low → up, `0xC9C($gp)` high → down; peak min free tracked at `0xCA4($gp)`) |
| `0x801B7360–0x801F6CF3` | ~260 KB | Upper static BSS (scenario operand array `0x801B9A7C`, **scenario string arena `0x801E7E68` size `0x3400`**) |
| `0x801F6CF4–0x801F7FEF` | ~4.8 KB | Gap between BSS end and stack bottom (confirm before use — `_stacksize = 0x8000` at `0x800B2DF8`) |
| `0x801F7FF0–0x801FFFF0` | 32 KB | Stack (`sp = 0x801FFFF0`) |

## Free space audit (verified)
1. **Zero runs inside `SLPS_003.46`:** Every zero run `>= 256` bytes in `SLPS_003.46` was checked for `lui`/`addiu`/`$gp` code references and data pointers (`work/scratch_freespace.py`). **All of them are live BSS/zero-initialized runtime arrays EXCEPT blank glyph slots inside `FONTX2GALMARUF` (`0x800B4508`, `0x800B483A`, `0x800B5D24`).** Never write into `0x80082CE0..0x80087510` or other `.data` zero runs!
2. **Safe free space for Phase 5 ASM hooks & English font/strings:**
   - **Inside `FONTX2GALMARUF` (`0x800B3AC4..0x800B663D`, 11,130 bytes):** Once English text uses ASCII glyphs (~96 glyphs × 24 B = 2,304 bytes, or 1,536 bytes for 8×12), **~8.5 KB inside `0x800B3AC4..0x800B663D`** is guaranteed unused by any other subsystem (only `0x80081A08` references `0x800B3AC4`). Note: keep the 9 custom icon glyphs (`0x8240..0x8248`) and heart (`0x81B8`), and keep original JP glyphs only if needed during marker/hybrid stages.
   - **Top of the bump-allocator heap (`0x801B7360`):** `0x80074448` initializes `0xC9C($gp) = 0x801B7360` and clears `0xDD400` bytes from `0x800D9F60`. By lowering `0x801B7360` (and clear length `0xDD400`) by e.g. 32–64 KB (after checking peak minimum free heap `0xCA4($gp)` across scenes in Phase 2/5), we gain a contiguous RAM block for relocated EXE strings and ASM hooks, loaded from disc at boot if larger than the `FONTX2` budget.
   - **Disc space (CD-ROM):** Effectively unlimited (`mkpsxiso` rebuilds `A/SN.A`, `BATTLE.B`, and all `.P`/`.TI` files cleanly; update sector offsets & byte sizes in the 7 archive tables at `0x800A0860..0x800ACB64`).

## Critical buffer limits to enforce in Phases 4–7 (verified)
1. **ORIGINAL ENGINE BUG — Scenario string read buffer (`0x80014B10`):**
   - `load_sn` reads each NUL-terminated string from `A/SN.A` into `$sp + 0x38`, while `uint16_t sym_remap[256]` starts at **`$sp + 0x58`** — only **32 bytes (`0x20`)** above it!
   - Even the original Japanese game has 2,527 strings of 32–38 bytes that overflow into `sym_remap[0..3]` (surviving only because `$` variable references in those files used higher symbol indices).
   - **Action for Phase 5:** Patch `0x80014B10` (and `0x80014C44`/`0x80014C54`) to use a dedicated 256-byte static buffer instead of `$sp + 0x38`, eliminating the stack clobber permanently.
2. **Scenario string arena (`0x801E7E68`):** Fixed size **`0x3400` (13,312 bytes)** (`0x80014C64`), with garbage collection at `0x80015D4C`. Max original single-file pool is 6,858 bytes (`DBM01_01.BIN`). With 1-byte ASCII English, English strings will be **shorter in bytes** than 2-byte Shift-JIS Japanese (typically ~65–80% of JP byte size), giving generous headroom.
3. **Dialogue window decoded buffer (`0x800D7444`):** Fixed **512 halfwords** (`0x200` chars) per window (`0x80080644`).
4. **`BATTLE.B` enemy names (Part 3, `0x63CC`):** Fixed **17-byte stride** (16 bytes + `0x0A`). Check reader (`0x800496BC`) before changing stride or switching to 1-byte ASCII.
5. **EXE inline status/element tables:** `0x8008B5B0` (stride 9) and `0x8008B5CC` (stride 10) — enforce length or switch to pointer table / 1-byte ASCII in Phase 5.

## Useful RAM addresses for Phase 2 debug tool
- **Verified from `SLPS_003.46`:**
  - `$gp`: `0x800B6E60`
  - Money (`u32`): `0x800B7870` (verified by code at `0x80060E7C` and PAR cheat)
  - Text window structs (5 × `0x458`): `0x800D7420` (active flag `+0x03`, wait flag `+0x04`, decoded text `+0x24`)
  - Loaded scenario filename ptr: `0x800B72C4` (`0x80014768`)
  - Peak minimum free heap: `0x800B7B04` (`0xCA4($gp)`)
  - Current map ID / loader: `0x800B7E34` (`0xFD4($gp)`, `0x8002067C`)
- **From Japanese PAR codes (guess — verify in Phase 2):**
  - Pal stats block: `0x8008B1EC` (Max HP `+0`, Max MP `+2`, Base Atk/Def/Spd/Dex `+4..+A`, Cur HP `+C`, Cur MP `+E`, Atk/Def/Spd/Dex `+10..+16`, Level `0x8008B215`, EXP `0x8008B218`)
  - Pal magic scroll levels: `0x8008A45C..0x8008A461` (Light, Fire, Ice, Gold, Thunder, Earth), `0x800B75A4` (Onigami), `0x800B75A5` (Tasukegami).
  - Save file header: `bu00:BISLPS-00346PAL1` (`0x800106B4`), title string `0x800106CC`.
