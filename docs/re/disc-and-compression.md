# Disc layout, executables, archives, and compression

All findings below are **verified** from `dumpsxiso` (mkpsxiso 2.30), disassembly of `SLPS_003.46`, and Python unpack/decompression tests against the original disc (`rom.sha1`).

## Disc layout (`work/disc/tree/`)
- **Track 1 (Mode 2 data):** ISO-9660 volume `SCEN_00346`, publisher `TOHOKUSHINSHA`, creation date `1997-03-07`.
- **Track 2 (CD-DA):** `CDDA/DUMMY.WAV` (32,768,108 bytes; referenced in ISO tree as `CDDA/DUMMY.DA`).
- **`SYSTEM.CNF`:** `BOOT = cdrom:\SLPS_003.46;1`, `TCB = 4`, `EVENT = 16`, `STACK = 801FFF00`.

### Identity build (verified)
`python -X utf8 tools/build.py --identity` checks the dump hashes, extracts to a fresh temporary directory with
`dumpsxiso -x tree -s layout.xml`, and runs mkpsxiso 2.30 there. The relative XML paths keep the working copy
independent of `work/disc/tree`. The test in `tests/test_build.py` also checks that a temporary edit reaches the BIN.

The output combines the original track files in order. All 62,146 data sectors and 14,082 audio-track sectors
match the originals byte for byte, including the 150-sector audio pregap. The single-file cue uses absolute
times of `13:48:46` and `13:50:46` for track 2 indexes 00 and 01. The combined BIN is 179,288,256 bytes
(SHA-1 `28a22bf90202b65cb4cbb5ecdd1be35bad91cdd1`). This check treats the game archives as opaque files.

### Top-level files
| File | Size (bytes) | Purpose |
|---|---:|---|
| `SLPS_003.46` | 690,176 | Main PS-X EXE (`0x80010000..0x800B8000`, `file_off + 0x8000F800 = RAM`) |
| `MOVIE.EXE` | 124,928 | Standalone PS-X EXE (`0x80010000..0x8002E000`, `pc0=0x8001B1C4`) that plays `\MOV\END.STR;1`; 0 Japanese text runs |
| `BATTLE.B` | 36,452 | Uncompressed battle messages, enemy names, and battle stat tables (`[u32 0x8E60]` + 6 `FFFFFFFF`-delimited sections) |
| `_LOGO.P` | 6,316 | Boot company logos (2 BPE-compressed 4bpp TIMs: Tohoku Shinsha, Toei Video) |
| `_OPN.P` | 42,825 | Title screen & intro art (3 BPE-compressed TIMs + sprite/anim chunks) |
| `_BATTLE.P` | 62,255 | Shared UI/menu/battle HUD atlases & 8×11 font (4 BPE-compressed 4bpp TIMs + sprite chunks) |
| `_KIBA.P` | 27,503 | Fang stone tablet art (1 BPE-compressed 8bpp TIM + anim chunks) |
| `_ALLEFF.P` | 91,050 | Shared visual effect sprites/animations (238 chunks, 0 TIMs) |
| `AFTER/CONFIG/CONFIGX.TI` | 12,182 | Config menu art (1 BPE-compressed 8bpp TIM, 66,080 B unpacked) |
| `AFTER/CONFIG/CONG0016.TI` | 23,566 | Config menu overlay (1 BPE-compressed 4bpp TIM, 33,312 B unpacked) |
| `AFTER/SAVE/SAVE.TI` | 13,151 | Save/load menu art (1 BPE-compressed 8bpp TIM, 66,080 B unpacked) |
| `MOV/END.STR` | 96,486,144 | Ending movie + Japanese staff credits roll (41,304 × 2,336-byte Mode 2 sectors; 320×240 MDEC video + XA audio, ~4.5 min) |

## Executable headers (verified)
- **`SLPS_003.46`**: `PS-X EXE`, `pc0 = 0x8006951C`, `gp0 = 0` (crt0 sets `$gp = 0x800B6E60` at `0x80069598`), `t_addr = 0x80010000`, `t_size = 0xA8000` (`file_end = 0xA8800`), `sp = 0x801FFFF0`.
  - armips `.open "SLPS_003.46", 0x8000F800` maps file offset `0x800` to RAM `0x80010000`.
- **`MOVIE.EXE`**: `PS-X EXE`, `pc0 = 0x8001B1C4`, `t_addr = 0x80010000`, `t_size = 0x1E000`, `sp = 0x801FFFF0`.

## The 7 `.A` archives (verified)
All 7 archives under `A/` are indexed by a hardcoded master table in `SLPS_003.46` at **`0x800ACB64`** (file `0x9D364`), read by the archive loader at `0x80057F80..0x80058578`.

- **Master record format** (20 bytes = `0x14` per archive, terminated by `count = 0xFFFFFFFF` at `0x800ACBF0`):
  - `+0x00`: `u32 count` — number of entries
  - `+0x04`: `u32 tbl_ptr` — RAM pointer to entry table in `SLPS_003.46`
  - `+0x08`: `char name[12]` — NUL-padded archive path (e.g. `"A/SN.A"`)
- **Entry record format** (24 bytes = `0x18` per entry, followed by 1 sentinel entry):
  - `+0x00`: `char name[16]` — NUL-padded filename (lookup compares 12 bytes via `strncmp` at `0x800582C8`)
  - `+0x10`: `u32 sector` — 2048-byte sector offset within the `.A` file
  - `+0x14`: `u32 size` — exact byte size (each entry is padded to a 2048-byte sector boundary on disc)

| Archive | Count | Table RAM addr | Disk size | Contents |
|---|---:|---|---:|---|
| `A/SN.A` | 876 | `0x800A0860` | 3,203,072 | `*.BIN` scenario bytecode + uncompressed Shift-JIS script strings |
| `A/MN.A` | 282 | `0x800A5A98` | 6,053,888 | `*.P` monster sprites & animations (633 BPE TIMs, 171 unique) |
| `A/MP.A` | 293 | `0x800A7520` | 13,148,160 | `*.M` map geometry & tilesets (673 BPE TIMs, 196 unique) |
| `A/EV.A` | 293 | `0x800A90B0` | 2,095,104 | `*.P` event graphics/minigames (74 BPE TIMs, 51 unique) |
| `A/PT.A` | 9 | `0x800AAC40` | 331,776 | `*.CB` portrait/party sprite banks (26 BPE TIMs, 16 unique) |
| `A/CH.A` | 26 | `0x800AAD30` | 1,486,848 | `*.CB` field character banks (90 BPE TIMs, 65 unique) |
| `A/SE.A` | 294 | `0x800AAFB8` | 14,858,240 | `*.H` (109 VAB headers `pBAV`), `*.B` (109 VAB bodies), `*.S` (76 SEQ songs) |

All 7 tables verified: every entry's `sector * 2048 + size` stays within disk size with trailing padding `< 2048` bytes.

## Chunk container format (verified)
- **Standalone `.TI` files** (`AFTER/**/*.TI`): `[u32 comp_len][u32 uncomp_len][BPE stream]` where `comp_len == file_size - 4`.
- **Standalone root `*.P` files** (`_LOGO.P`, `_OPN.P`, `_BATTLE.P`, `_KIBA.P`, `_ALLEFF.P`): `[u32 total_len]` (`file_size - 4`) followed by concatenated sub-chunks `[u32 chunk_len][payload]`.
- **Archive `*.P` / `*.M` / `*.CB` files**: stream of `[u32 chunk_len][payload]` chunks (no outer `total_len`; `chunk_len == 0` denotes an empty slot). Sub-chunks can nest containers, raw sprite/palette records (starting with `u32 0x40`), or BPE-compressed blocks (`[u32 comp_len][u32 uncomp_len][BPE stream]` where `comp_len == chunk_len - 4`).
- The in-memory stream reader lives at `0x80074F70..0x80075530`; `loade` (`0x80076814`) and `_loade` (`0x80076940`) are the **only** two callers of the decompressor (`0x80075538`).

## Compression: Philip Gage BPE (`0x80075538`) (verified)
Verified by full disassembly of `0x80075538..0x800757F4` and exact decompression of all `.TI`, root `.P`, `A/EV.A`, `A/MP.A`, `A/MN.A`, `A/PT.A`, and `A/CH.A` TIM blocks (every TIM's unpacked byte count matches `uncomp_len` and begins with PS1 TIM magic `10 00 00 00`).

- **Algorithm:** Standard Philip Gage (1994) Byte Pair Encoding (BPE), operating in sequential blocks until `comp_len - 4` input bytes are consumed:
  1. Initialize `left[0..255] = 0..255`, `right[0..255] = 0`.
  2. Read pair-table header for `c = 0..255`:
     - Read byte `b`. If `b >= 128`, advance `c += b - 127` and set `cnt = 0`; else `cnt = b`.
     - If `c >= 256`, stop.
     - Repeat `cnt + 1` times: `left[c] = next_byte()`; if `left[c] != c`, `right[c] = next_byte()`; `c += 1`.
  3. Read 16-bit **big-endian** `size` (packed symbol count for this block).
  4. Expand `size` symbols using a 32-byte stack (`$sp+0x200`): while `stack` non-empty or `size > 0`, pop `sym` (or read next byte and decrement `size`). If `sym == left[sym]`, emit `sym`; else push `right[sym]`, then push `left[sym]`.
- **Recompression note for Phase 3/7:** Standard BPE (or literal-only pass-through BPE blocks with `0xFF, 0xFF`? Note `0xFF` skips `255-127 = 128` entries, so two `0xFF` bytes = 256 literal entries + 2-byte big-endian block length + raw bytes) is trivially valid for `0x80075538`, and a greedy BPE compressor recovers full compression ratio when size matters.
