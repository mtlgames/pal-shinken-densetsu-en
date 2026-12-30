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
- `AFTER/CONFIG/CONG0016.TI` was filed here by mistake: it is the prize page, see section 3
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

The pictures with odd palettes (`E106.P`, `E232.P`, `MG06.P`, `MG11.P`, `MG14.P`, `MG16.P`, `MG22.P`) were looked at in phase 6 with the palette
flattened: no text.

## 3. English redraws (phase 6)

Every row above is redrawn. `tools/gfx_draw.py` draws `gfx/en/<name>.png` and writes `gfx/rects.tsv` (what each redraw may change);
`tools/gfx_credits.py` draws the credits cards. The pictures hold original art around the English, so git has only the cards: on a clone run
`tools/gfx.py export` and `tools/gfx_draw.py` first. `python -X utf8 tools/gfx.py check` proves each picture against the original:
nothing changed outside the cleared rectangles, and no stroke of the Japanese left beside them. The skill's `rectcover.py` tests every rectangle alone and
so reports six icon cells each in `menu1` and `menu2`, whose strokes run into the next cell: that one is cleared too.
All of them pack smaller than the originals (`tools/gfx.py sizes`), and the build puts each back in place (phase 7; how: `docs/re/english.md`, "The English build"). The badge plates are 32, 24 or 16 wide (not all 32 as first planned). The notes below are what the build was made from.

| Row | Picture | English |
|---|---|---|
| GFX-01 | `logo_toei` | TOEI VIDEO CO., LTD. / TOEI TOKYO STUDIOS. **Kept Japanese:** 東映 inside the triangle, the company's registered mark |
| GFX-02 | `opn_banner` | Legend of the Divine Dog |
| GFX-03, 04, 05 | `opn_title`, `opn_shadow`, `ending_title` | the same subtitle; 戦闘 BATTLE, 守島 KAMISHIMA |
| GFX-06 | `save` | Location:, FILE 1, FILE 2, FILE 3 |
| GFX-07 | `badges` | ATTACK DEFEND HEAL ENEMY ALLY ALL ONE FOOD, 32x12 plates in the font atlas's last kana row (v=96) |
| GFX-08, 09 | `menu1`, `menu2` | labels in place; command, tab, flag, skill, god and element kanji as 32x8 words; in `menu2` 誰に？ Target? (who receives it), 誰が？ User? (who acts) |
| GFX-10 | `mg04` | 0 to 9, 10, kan |
| GFX-11 | `credits/<frame>.png` | 23 cards, from `gfx/credits.tsv` (transcription, English, frame ranges) |
| BG-01 | `kiba`, `e095` | FANG |
| BG-02 | `e051` | VOID (the picture is chunk 0 of the packed TIMs) |
| BG-03 | `town` | TANAKA, SAFETY, DO ONE KIND ACT A DAY (一日一善, read as 百番 in the survey), CLINIC, WATER |
| BG-04 | `bento` | POKA + BENTO: the sign is ぽか[ぽか]弁当, Pokapoka Bento |
| BG-05 | `market`, `market2` | ANTIQUES, RICE |
| BG-06 | `hospital` | WAJIN HOSPITAL (the script reads it ワジンびょういん) |
| BG-07 | `store`, `hyakudachi` | FUTAKOSHI (the sign is 二越, the script's ふたこしデパート); 百館 is Hyakudachi, already in letters beside it: an aeroplane |

### The prize page and unused art (phase 8)

- **`prize`** = `AFTER/CONFIG/CONG0016.TI`, the page behind the CONGRATULATION button of the settings screen, which appears once every item has
  been found. Phase 1 filed it as "icons only": its palette 0 is flat, the text shows under the others. The page is redrawn on a clean 32x32 tile
  of its paper (`gfx_draw.prize`): keyword, address and the limit of 1,000 people as in the original. In the game: `tour.py screens config_prize`.
- After that find all 435 distinct TIMs were looked at again, the 72 that palette 0 hides under every palette: no other Japanese was missed.
- **Never shown by the game:** `E338.P` (title art) and `_KIBA.P` are named by no scene, and no animation frame of `E051.P` uses its 空 emblem.
  Their redraws are harmless and stay.

### Town signs the first survey missed (phase 8)

Phase 1 looked by eye only at the 7 map tilesets the OCR had flagged. The OCR misses small signs, and one palette of 16 leaves many tiles
unreadable. In phase 8 every distinct picture of `MP.A`, `EV.A`, `CH.A`, `PT.A` and `MN.A` was put on sheets with the clearest palette for each
32x32 cell (`python -X utf8 tools/debug/art_sheets.py`) and read twice: by the agent and by codex. All of these are redrawn too:

| Picture | Tileset | Japanese -> English |
|---|---|---|
| `town` (more) | `001.M` #3 | 安 / 売 / 安売 SALE, カミシマストア KAMISHIMA STORE, 守島駅 KAMISHIMA STATION, 宿 INN |
| `shops`, `shops2` | `001.M` #7, `293.M` #3 | 寿司 SUSHI; 寿々木 SUZUKI and 守島 KAMISHIMA, which share the right half 蕎麦 SOBA; the store |
| `soba`, `kstore`, `kstore2` | `048.M` #1 and #2, `255.M` #0 | the same signs in the ruined town |
| `gate` | `005.M` #5 | 出 OUT, 入 IN |
| `souvenirs`, `inn` | `008.M` #1, #2 | 土産 GIFTS, 宿 INN |
| `arcade`, `arcade2`, `arcade3` | `014.M` #1, `268.M` #4, #1 | 10周年セール 10 YEAR SALE, 大バーゲン BIG SALE, ミナト座 MINATO THEATER |
| `pier` | `016.M` #0 | 入口 IN, ふなつきば PIER, ゴミ BIN |
| `rooftop` | `022.M` #0 | 二越 FUTAKOSHI, the same picture as `store` |
| `sobastand`, `electric` | `027.M` #1, #2 | 立食いソバ SOBA STAND, 古本買い USED BOOKS, ナカザト電器 NAKAZATO ELECTRIC, 米 RICE, 宿 INN |
| `sanatorium` | `038.M` #5 | サナトリウム SANATORIUM, over two tiles |
| `inba` | `042.M` #0 | 印旛 INBA (road sign) |
| `sides` | `085.M` #0 | 表 FRONT, 裏 BACK: door emblems of the two sides of the Land of the Gods |
| `wishes` | `094.M` #2 | サラリーマン OFFICE WORKER, モンスター MONSTER, 女子校生 SCHOOL GIRL, じじい OLD MAN, 虫 BUG, worded as in EV_207 |
| `gears` | `232.M` #1 | 歯車キケン！らっかちゅうい DANGER: GEARS / FALL HAZARD |
| `rice003` to `rice268` | 11 tilesets | 米 RICE, the plate of the rice shop |

| `inn` (more) | `008.M` #2 | 湯 BATH, the middle cloth of a doorway curtain |
| `arcade`, `arcade2` (more) | `014.M` #1, `268.M` #4 | コーヒー COFFEE, the upper half of a café's board (NICE below it is the original's) |
| `crate007`, `crate244`, `rice003`, `rice106` | `007.M` #2, `244.M` #1, `003.M` #2, `106.M` #1 | みかん ORANGE on a cardboard box (in the game: map 63) |
| `fuji`, `trailhead` | `008.M` #4, `008.M` #0 | Fuji / 富士 FUJI (split over two tiles), 万や SHOP, 登山口 TRAILHEAD (caught during phase 9 playtest of Fuji Village) |

The station sign reads 守島 in letters as KAMISHIMA, so the title atlas's 守島 button is KAMISHIMA, not ISLAND as first drawn.
The last three rows came from the visual QA and a third reading: codex looked at every atlas of all five archives at four times its size (498
pictures, six a call). Its other finds were checked by eye. Left as they are: 〒 (the postal mark, a symbol), 忍 on the forehead of the ninja
enemy `P404.P` (a face mark of 9 pixels, D28), and lettering that is only scribble in the original (posters, vending machines, small notices, the
dark blue curtain of `008.M` #0, the white board of `008.M` #4).

### What phase 7 has to do for them
- **Icon words.** `gfx/words.tsv` maps each old 16x16 cell (picture, old_u, old_v) to its word (u, v, w, h). Same texture page and palette. The sprite
  grows to 32x8 (badges 32x12): x-8, y+4 (badges y+2). Every command and face icon is drawn by one call, `0x8002D840` (`jal 0x80037930`; a2 and a3 are
  the width and height, set to 16 at `0x8002D820`/`0x8002D824`; u, v and the position come from a table through s0). A face (v=16) must keep 16x16.
  Badges are drawn at `0x8003495C`. `ALL` in `menu2` is 16x8. Tabs, gods, elements and 済 (`0x8002D8F4`) go through the hooks of `tools/english.asm` too. No code draws 無.
  The dog commands (BARK, TAIL, BITE, SNIFF) replace the usual four in the diamond's table (`0x8002D228`) when `0x800B7669` is set, which
  `0x8004AD98` does in chapters 0, 1 and 14 (chapter: `0x800B6F30`). Tours `dog_*` show them with `CHAPTER=1`.
- **Diamonds**, for placing: `0x8002D994` (0,32 48x32) and (208,200 48x32); selected one `0x80031994`; 誰が？ `0x8002E0BC` (168,64 48x16).
  Prove on a cold boot that both plates show: "User?" when choosing who acts, "Target?" (168,48 48x16) when choosing who receives it.
  Stat labels come through `0x8006DB44` from `0x800499FC`, `0x8004A3D4`, `0x8004A40C`.
- **Menu font.** `tools/menufont.py`: glyphs flush left, advance from its width table through the hook that exists already (`tools/english.asm`, sp+1C);
  digits and characters without a glyph 6 px, space 3 px. `batches.py check` measures item names, effects and choices with it, so the fixed
  6 px font would overflow.
- **`￥`** is one byte, 0x5C: put the yen glyph in the backslash's slot in both fonts.
- **`mg04`** prints the weight with a cell per digit plus 十 and 貫. In English 23 is "2 3 kan": skip the ten cell between digits, and write 10 as
  "10" (that cell alone).
- **Credits.** Encode each card over its frames in `MOV/END.STR` (still frames, so the patch stays small), keep the short fades by blending the card with
  paper white, and leave the photographs alone. おわり is written letter by letter from about frame 3905: fade "The End" in over the same frames.
- **Town tilesets** occur packed, byte for byte the same, in several maps (`town` 4, `bento` 4, `market` 8, `hospital` 9, `hyakudachi` 13, `market2` 2): replace all.
