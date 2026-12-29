# Graphics-text survey (Phase 1)

Every TIM image across the entire disc was unpacked/decompressed (`work/scratch_extract_tims.py`, `work/scratch_scan_bpe_tims.py`), scanned with `ocr_jp.py`, and inspected on contact sheets (`work/qa/tim_survey/_sheet_standalone.png`, `_sheet_ev_0..3.png`, `_sheet_mp_signs.png`). `MOV/END.STR` was sampled with `ffmpeg`.

- **Coverage counts (verified):**
  - Standalone `.TI` (3 files): 3 TIMs — all visually inspected.
  - Standalone root `*.P` (5 files): 10 TIMs — all visually inspected.
  - `A/EV.A` (293 files): 74 TIMs (51 unique) — all 51 visually inspected + `ocr_jp.py`.
  - `A/MP.A` (293 maps): 673 BPE TIMs (196 unique) — `ocr_jp.py` flagged 7; all 7 visually inspected.
  - `A/PT.A` (9 portrait banks): 26 BPE TIMs (16 unique) — `ocr_jp.py` flagged 0.
  - `A/CH.A` (26 character banks): 90 BPE TIMs (65 unique) — `ocr_jp.py` flagged 0.
  - `A/MN.A` (282 monsters): 633 BPE TIMs (171 unique) — enemy sprites (no UI text; re-check any enemy with text during Phase 5/8 tour).
  - `MOV/END.STR`: Ending movie + Japanese staff credits cards (`320×240` MDEC + XA audio).

Per `docs/decisions.md` D3 & D5: **all UI/title/menu/card/credits graphics text is in scope for English translation** (the Japanese subtitle `【神犬伝説】` has no official English version, so translate/redraw cleanly per D5 or confirm if kept as stylized subtitle; Toei Video company card and save/battle/menu kanji are definitely in scope).

## 1. UI, title, menu, battle, minigame, and credits graphics (in scope)

| ID | Source file & chunk | Format / VRAM | Japanese text on graphic | Screen / context | Notes |
|---|---|---|---|---|---|
| GFX-01 | `_LOGO.P` chunk 1 | 4bpp TIM (256×256, BPE) | `東映` / `東映ビデオ株式会社` / `東映東京撮影所` | Boot company card (after Tohoku Shinsha) | Verified in `recon_attract` shot `f001000`. (`_LOGO.P` chunk 0 `TOHOKUSHINSHA DIGITAL SOFTWARE` is already English.) |
| GFX-02 | `_OPN.P` chunk 0 | 8bpp TIM (256×256, BPE) | `【神犬伝説】` | Title intro subtitle on parchment | Centered banner shown as `PAL` animates in (`recon_menus` `f001980`). |
| GFX-03 | `_OPN.P` chunk 1 | 8bpp TIM (256×256, BPE) | `【神犬伝説】`, `戦闘`, `守島`(?), (`PAL`, `START`, `CONTINUE`, `CONFIG`, `GAME START`, `SHOP` already English) | Title screen atlas (main color) | Verified in `recon_menus` `f002160`. Also contains buttons `戦闘` / `守島` (debug/alt menu?). |
| GFX-04 | `_OPN.P` chunk 2 | 4bpp TIM (256×256, BPE) | Duplicate 4bpp twin of GFX-03 (`【神犬伝説】`, `戦闘`, `守島`) | Title screen shadow/fade layer | Must match GFX-03 layout. |
| GFX-05 | `A/EV.A` → `E338.P` chunk 0 | 8bpp TIM (256×256, BPE) | Exact/near-exact duplicate of `_OPN.P` chunk 1 (`【神犬伝説】`, `戦闘`, `守島`) | Ending / return-to-title event? | **Duplicate copy!** Redraw identically to GFX-03 so it never reverts to Japanese. |
| GFX-06 | `AFTER/SAVE/SAVE.TI` | 8bpp TIM (256×256, BPE) | `現在地：`, `其ノ壱`, `其ノ弐`, `其ノ参` (`Lv:`, `Hp:`, `Mp:` already English) | Save / Load screen | Verified in `recon_menus` `f002880`. Replace `現在地：` → `Location:` / `Place:` and tabs `其ノ壱/弐/参` → `Slot 1/2/3` (or `File 1/2/3`). |
| GFX-07 | `_BATTLE.P` chunk 0 | 4bpp TIM (256×256, BPE) | 8 vertical 16×16 badges at `u=0x60, v=0x80..0xFF`: `攻`, `防`, `回`, `敵`, `味`, `全`, `1`, `食` | Shared small-font atlas (`8×11` ASCII+kana + `NOW LOADING` + badges) | Top half is the `0x80039140` 8×11 font (ASCII already present!). Badges drawn at `0x8003495C` (`u=0x60, v=0x80+i*16`). |
| GFX-08 | `_BATTLE.P` chunk 1 | 4bpp TIM (256×256, BPE) | Command icons: `話` `術` `査` `具` `斗` `逃` `守` `料` `可` `否`; categories: `攻` `防` `復` `謎` `食` `状`; flags: `済` `無`; stat labels: `神名`, `属性`, `防御力`, `攻撃力`, `器用さ`, `素早さ`, `装備`, `経験値`, `巻物の術`, `特殊な術`; dog skills: `吠` `尾` `咬` `匂`; summons: `鬼` `助` `疾` `目` `復` `蜘`; elements: `光` `火` `氷` `金` `雷` `土` | Primary menu & battle UI atlas (palette set 1) | Largest graphics-text task in the game. Note `LV`, `HP`, `MP`, `0-9`, `¥` are already Latin/digits. |
| GFX-09 | `_BATTLE.P` chunk 2 | 4bpp TIM (256×256, BPE) | Same UI labels as GFX-08 (slightly reordered rows: `攻撃力`/`防御力`, `素早さ`/`器用さ`) PLUS `誰に？`, `誰が？`, and `全` | Secondary / alternate-state menu & battle UI atlas (palette set 2) | **Check exact UV coordinates in `SLPS_003.46`** before redrawing both `_BATTLE.P` chunks 1 & 2! |
| GFX-10 | `A/EV.A` → `MG04.P` chunk 0 | 4bpp/8bpp TIM (BPE) | `〇一二三四五六七八九十貫` | Minigame (`MG04`) kanji counter/currency numerals | Translate/redraw as Arabic digits + unit (e.g. `0123456789` + unit) or check usage in Phase 2/6. |
| GFX-11 | `MOV/END.STR` (played by `MOVIE.EXE`) | 320×240 MDEC STR (41,304 sectors) | Full Japanese staff credits cards (black brush text on pure white background, e.g. `サウンド・プログラマー 堀川 満志`) | Ending credits movie | Per D3 (Credits: English). **Do NOT re-encode the entire 96 MB STR** (`patchaudit.py` 16 MB carry limit). Either overlay English credit cards at runtime inside `MOVIE.EXE` (0 MB video carry!) or replace only the white-background credit frames via jPSXdec if carry stays `< 16 MB`. |

### Already English (verified — no redraw needed)
- `_LOGO.P` chunk 0 (`TOHOKUSHINSHA DIGITAL SOFTWARE`)
- `_BATTLE.P` chunk 0 `NOW LOADING` banner & top-half ASCII font (`0x20..0x7E`)
- `AFTER/CONFIG/CONFIGX.TI` (`ONEhand`, `TWOhand`, `FAST`, `MIDDLE`, `SLOW`, `ON`, `OFF`, `CONGRATULATION`, `CONFIG MODE`)
- `AFTER/CONFIG/CONG0016.TI` (cursor/silhouette icons only)
- `A/EV.A` → `E1117.P` chunk 0 (`I II III IV` Roman numerals)
- `A/EV.A` → `MG11.P` chunk 0 (digital clock times `12:00`–`6:00`)

## 2. Diegetic world / background art with Japanese kanji (review in Phase 6)
Because the game is set in modern Japan, several world/environment TIMs contain in-world Japanese kanji/signs. Record them here so none are overlooked:

| ID | Source file | Japanese text | Context |
|---|---|---|---|
| BG-01 | `_KIBA.P` chunk 0 & `A/EV.A` → `E095.P` chunk 0 | `牙` (carved on stone tablet; red `牙` icon in `E095.P`) | Fang stone tablet (key story artifact) |
| BG-02 | `A/EV.A` → `E051.P` chunk 6 | `空` (white calligraphy kanji emblem) | Event effect / shrine emblem |
| BG-03 | `A/MP.A` → `001.M` (shared town tileset) | `田中`, `交通安全`, `百番`, `医院`, `水` | Modern Japanese street signs, clinic, nameplate |
| BG-04 | `A/MP.A` → `007.M` | `弁当`, `ほか...` | Bento shop sign on town map |
| BG-05 | `A/MP.A` → `014.M`, `268.M` | `古物市`, `米` (`HOTEL` already English) | Antique market & rice shop signs |
| BG-06 | `A/MP.A` → `022.M` | `和仁病院` | Wani Hospital entrance sign |
| BG-07 | `A/MP.A` → `038.M` | `三越`, `百館` (`JEWEL`, `HYAKUDACHI AIRPORT` already English) | Department store / building signs |

> [!NOTE]
> Phase 5's marker tour and Phase 2's warps (menus, shops, battle, minigames, game over, chapter transitions, ending) will confirm whether any additional runtime-generated or palette-masked TIMs (e.g. `E106.P_c6`, `E232.P`, `MG06/MG14/MG16` which use non-default palettes) contain text; add any newly discovered screen to this table before Phase 6.
