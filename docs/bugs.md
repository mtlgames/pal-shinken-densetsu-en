# Playtest bug log

Reports from Phase 9 agent playtesters on `build/pal_en.cue` (6 parallel playtesters, 350+ turns covering cold boot,
title, settings, save/load roundtrip, all 17 story chapters `ch01`–`ch17`, battles, bosses, shops, minigames, game
over, ending epilogue, ending credits movie, and live map transitions including the largest scenario pool `DBM01_01`).
Every line must be ticked (`fixed` or `waived: reason`) before release.

## 2026-12-31 — Release candidate playtest (`build/pal_en.cue`)
- [x] `pt_ch03_save` step 0010-0023 - text - Fuji Village (`FUJ01_01`) building facade had untranslated kanji `富士` beneath `Fuji` (plus `万や` and `登山口` in `008.M` #4 and #0) - fixed: added `fuji` (`FUJI`, `SHOP`) and `trailhead` (`TRAILHEAD`) to `tools/gfx.py`, `tools/gfx_draw.py`, and `docs/re/graphics.md`; verified live in `work/qa/recheck_fuji/final.png` and `tour.py maps`
- [x] `pt_ch06` step 0007-0008 - wording - Animal Town (`EV_140C:126` / `EV_140C:130`) broke a sentence across two boxes right after the preposition `to` ("All right! Then let's go up to" -> "every beast we see around here, one after another, and get talking!") - fixed: rewrote `EV_140C:126` ("All right! Then let's go talk to the beasts around here!") and `EV_140C:130` ("We'll hit 'em all up, one after another!"), re-reviewed by Codex (`14_the_animal_town_in_the_desert`: `ok`), and re-toured in `work/qa/tour/boxes/EV_140C__02.png`
- [x] `pt_gameover` step 0001 / `pt_ch03_save` step 0004 - text - Title Screen third button reads `CONFIG` instead of `Settings` - waived: `CONFIG` is original English button art in the Japanese release (`_OPN.P`, `docs/re/graphics.md`, `docs/visual-qa-brief.md`); in-game text for `コンフィグ` uses `Settings` per `glossary.md`
- [x] `pt_ch02` step 0004 - text - CURIOS tab has a ~2 px gap before the quantity column on `Haruma Gate Key` and `Sun Valley Bento` (70 px in a 72 px column) - waived: both fit cleanly inside `PIXELS["item"] = 72` with a clear 2 px gap, and both are unique key/curio items that do not stack to two digits
