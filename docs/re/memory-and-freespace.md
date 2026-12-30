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

## Useful RAM addresses for Phase 2 debug tool (all verified)
- **Main state & dispatch (`SLPS_003.46`):**
  - `$gp`: `0x800B6E60`
  - Main game mode (`u8`): `0x800B78EC` (`0`=title, `1`=field, `2`=battle, `9`=config, `10`=event/menu; jump table `0x80012C3C`)
  - Title controls: brightness `0x800B772C` (`u16`, `0x80` ready), confirm `0x800B772E` (`u8`), cursor `0x800B772F` (`1`=START, `2`=CONTINUE/`SELECT`, `3`=CONFIG)
  - Initial scenario ptr: `0x800B72C4` (`0x464($gp)` -> `0x80010DE4` `"KMS01_01"`); active scenario name buffer `0x80082EF0`
  - Exit / ending / game-over flag (`u32`): `0x800B6F28` (`10` + `0x800B7614=-1` = Game Over; `0x64` = `LoadExec("cdrom:\MOVIE.EXE;1")`; `MOVIE.EXE` loads `0x03` at `0x8001B1C4` vs `0x00` in `SLPS_003.46`)
  - Field / menu / battle sub-handler ptr (`u32`): `0x800B81F4` (`0x8002C8B4`=field, `0x8002CA7C`=field diamond, `0x80033E7C`/`0x8003402C`=items/equip/status, `0x80039574`/`0x80039724`=magic, `0x8002E668`=battle party, `0x8002E850`=battle commands)
  - Overlay callback (`u32`): `0x800B731C` (`0x80026A24`=Save/Load screen; `0x800B725C` `0`=Save, `1`=Load)
  - NPC / Gate triggers on field: `0x800B6F6A` (NPC ID), `0x800B6F6B` (Gate ID), busy flag `0x800B7954`
  - Current map ID (`u8`): `0x800B7E34`; active item/status tab (`u16`): `0x800B8108` (`0`..`4` items/equip, `5`=Status)
  - Random encounter enables (`u32`): `0x800B7904`, `0x800B7908` (set both to `0` for `NOENC`)
  - Text windows (5 × `0x458`): `0x800D7420` (active `+0x03`, wait `+0x04`, typing speed `+0x08` `<0` = instant, cur/total `+0x1C/+0x20`, decoded text `+0x24`); config text speed `0x800B7891` (`0`=fastest); dialogue prep hook `0x8002D060(str_ptr)`
  - Peak minimum free heap: `0x800B7B04` (`0xCA4($gp)`)
- **Tables the tours swap or fill (phase 8, `tools/debug/patches.lua`, `messages.lua`):**
  - Pointer tables: items `0x80089190` (286 rows of 8 bytes; +5 = "found once"), effects `0x8008A01C` (60 of 4), places `0x80088CE4` (30 of 12), config help `0x8008E0BC` (row*3+option; row 3 = prize page)
  - Equipment names `0x8008E0E4` (17-byte rows; row 0 is overwritten from `0x8008E3B0` +0/16/32 for member 0/9/10); party per chapter `0x8008C43C` + chapter*4, chapter `0x800B6F30`
  - Message macros: actor 味 `gp+7F0`, enemy 敵 `gp+7F1`, spell 術 `gp+7F2` (names `0x8008AF54`), ailment 状 `gp+7F3`, element 属 `gp+7F4` (`0x8008B5CC`), number `gp+7F8`, item `gp+7FC`; battle name records `0x8008B08D` (19 bytes), filled from `0x8008B14D` (13 bytes a row) at `0x80049A50`
  - Enemy kinds of a fight `0x800B761C` (5 bytes); `0x800320C4` writes their names and the letters A to E
  - Camera `0x800B81D8`/`0x800B81E0`; scenario loop `0x80015164`, PC `0x800B800C`, opcode count `0x800B806C`
- **Party, inventory, and save state (verified by `save_pack` `0x800246E8` & live saves):**
  - Money (`u32`): `0x800B7870`
  - Active party flags (`u8[4]`, stride 4): `0x800D8648`
  - Party stats (4 × `0x48` = `0x120` B): `0x8008B1EC` (combat copy `0x801BE6DC`): MaxHP `+0x00`, MaxMP `+0x02`, Base Atk/Def/Spd/Dex `+0x04..+0x0A`, CurHP `+0x0C`, CurMP `+0x0E`, Eff Atk/Def/Spd/Dex `+0x10..+0x16`, Level `+0x29`, EXP `+0x2C`, NextEXP `+0x30`
  - Item quantities (`u8[284]`, stride 8): `0x8008918D` (indices `0`, `201`, `283` are `0xFF` sentinels)
  - Magic scroll unlock/level (`u8[6]`): `0x8008A474` / `0x8008A45C` (Light, Fire, Ice, Gold, Thunder, Earth); summon god levels `0x800B75A4..0x800B75A9`
  - Save file header: `bu00:BISLPS-00346PAL1..3` (`0x800106B4`), full layout in `tools/debug/save_layout.md` (no game-level checksum; PS1 card directory XOR only).
