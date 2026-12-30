# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D5 are the owner's standing answers, copied from the owner's other translation repos; nobody was asked again for
this game. D6-D8 come from this run's instructions.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-30 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first) |
| D2 | 2026-12-30 | Romanization source for names | official, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons |
| D3 | 2026-12-30 | Credits | stay Japanese, translate | English |
| D4 | 2026-12-30 | Abbreviations | engine work first (default), abbreviate | Skill default: full names and terms, engine work before shortening |
| D5 | 2026-12-30 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards); the Japanese logo stays only if it has no official English version |
| D6 | 2026-12-30 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking |
| D7 | 2026-12-30 | Review agent | claude, codex, opencode, antigravity | codex |
| D8 | 2026-12-30 | Publishing (replaced by D31) | - | Push to main; never `gh release create`, never change the repo's visibility. The run ends at a verified release zip |

## Decided by the phase 6 agent (unattended run, D6). The owner can overrule any of them

| # | Date | Question | Options | Decision and reason |
|---|---|---|---|---|
| D9 | 2026-12-30 | Names with no official spelling | Hepburn; readings that keep the joke | Real people by their usual English names (Nostradamus, Curie, Da Vinci). Invented names in Hepburn, or as the English word they borrow (Apple, Hotter). Gods keep Japanese names (Binbogami, Yamanokami); the meaning is told once, in EV_022. `glossary.md` lists all |
| D10 | 2026-12-30 | Opening 「 of every speech | "..." around each speech; drop | Dropped: the speaker's name already stands above the box, and an unclosed quote looks like an error in English |
| D11 | 2026-12-30 | What a translator sees | one string per line; one whole box | One box (`messages/`): the game stores each line as its own operand, and lines translated alone read badly. The build wraps the English again |
| D12 | 2026-12-30 | Item names too wide for the menu | abbreviate; narrower letters | A proportional menu font (`tools/menufont.py`), so names stay whole (D4) |
| D13 | 2026-12-30 | ￥ | "yen" after the number; ￥ in front | ￥300. It takes the byte of the backslash, which the English never uses |
| D14 | 2026-12-30 | Single-kanji icons (commands, tabs, elements) | keep the kanji; initials; whole words | Whole words, 32x8: an initial is an abbreviation (D4), a kanji is Japanese left in (D5) |
| D15 | 2026-12-30 | 東映 inside Toei's triangle | redraw; keep | Kept: it is the company's registered mark. The company names beside it are English |
| D16 | 2026-12-30 | Staff names in the credits | keep kanji; common readings | Common Hepburn readings. No source gives the staff's own spelling. **Uncertain:** Kazutoshi Fujiwatari 藤渡和聡, Yuri Hagiwara 萩原由理 (a database has Ogiwara), Hironobu Ito 伊藤央叙, Saiu Yanagi 柳済宇, Hiroshi Nakamitsu 中光洋, Joji Asahi 朝日城児 |
| D17 | 2026-12-30 | A box whose full English needs more than four rows (the chant in EV_165) | shorten; extra pages | Extra pages, split with `{wait}{reset}`: titles stay whole (D4). `batches.py` allows it in scenario boxes only |
| D18 | 2026-12-30 | When a review counts | once per batch; again after each change | Only for the exact text it read (`tools/review.py` keeps the hash). A changed line is read again, also when only its label or a name for certain scenes (`messages/speaker_scenes.tsv`) changed. Critical and Important findings need a fix or a written waiver in `docs/polish.md`; Minor ones may wait there until phase 8 |

## Decided by the phase 7 agent (unattended run, D6). The owner can overrule any of them

| # | Date | Question | Options | Decision and reason |
|---|---|---|---|---|
| D19 | 2026-12-30 | Target badges in pairs (ENEMY ALL) overlap at 32 px each | abbreviate; stack; narrower letters | Three-pixel letters on 24 and 16 px plates, moved between the effect text and the shop's money panel: whole words (D4) |
| D20 | 2026-12-30 | Memory card title (seen only in the BIOS card manager, Shift-JIS only) | full-width location; drop the location | `ＰＡＬ：Ｆ１　Ｌｖn`: a full-width English place name does not fit the 24 bytes the game leaves. The in-game save screen shows the place |
| D21 | 2026-12-30 | Credits movie | runtime overlay; re-encode the text frames | Re-encode only the frames that hold text (`tools/strvideo.py`); photographs and audio stay byte for byte |

## Decided by the phase 8 agent (unattended run, D6). The owner can overrule any of them

| # | Date | Question | Options | Decision and reason |
|---|---|---|---|---|
| D22 | 2026-12-31 | Words on the command diamonds touch the next plate | shorten; narrower letters | Three-pixel letters: the words stay whole (D4) |
| D23 | 2026-12-31 | Item effect ？？？ (item with no effect) | "???"; "---" | "---": the original menu font draws that character as a dash, so the player never saw question marks |
| D24 | 2026-12-31 | Small signs in the maps (shops, banners) that phase 1 missed | leave as scenery; redraw | Redraw all that can be read as writing (D3, D5). Scribble stays. A sign keeps its size, so long texts are worded short: 立食いソバ SOBA STAND, 10周年セール 10 YEAR SALE, 古本買い USED BOOKS |
| D25 | 2026-12-31 | 守島 on the title atlas | ISLAND; KAMISHIMA | KAMISHIMA: the station sign in the town gives this reading |
| D26 | 2026-12-31 | The prize page behind CONGRATULATION (send a postcard for a present) | leave it; replace it by a note that the offer is over; translate | Translate it as it is, address included (D5): it is the reward for finding every item |
| D27 | 2026-12-31 | Texts no screen of the game shows | leave Japanese; translate and list | Translated all the same, listed with the reason in `docs/text_unshown.tsv` |
| D28 | 2026-12-31 | 忍 ("ninja") on a ninja enemy's forehead, 9 pixels high | redraw as letters; leave | Left: part of the character's face, not a label, and no word fits. The owner can overrule |

## Decided by the phase 9 agent (unattended run, D6). The owner can overrule any of them

| # | Date | Question | Options | Decision and reason |
|---|---|---|---|---|
| D29 | 2026-12-31 | `patchaudit.py` carry limit (23.1 MB uncompressed > 16 MB default) | degrade credits qscale to ~10; raise `MAX_CARRY_MB` to 24 | Raised `MAX_CARRY_MB` to 24 in `tools/release.py`: `patchaudit.py` reports 0 bytes of original data carried verbatim; the 23.1 MB uncompressed carry is 100% translation-authored content (19.9 MB across 1,491 repeated frames of 88 freshly rendered greyscale English credit cards per D21 with zero original footage/audio, 2.2 MB of redrawn map tilesets, 0.8 MB of translated scenario text) and compresses to a 2.3 MB `.xdelta` patch |
| D30 | 2026-12-31 | Split-track PS1 Redump release format | patch combined BIN (carries 33 MB Track 2 audio); patch Track 1 only | Patch `Pal - Shinken Densetsu (Japan) (Track 1).bin` only (`build/pal_en_track1.bin`): Track 2 CD-DA audio is byte-identical to the original and stays untouched alongside the player's original `.cue` (`references/platform-ps1.md` §Release) |

## Decided by the owner after the run

| # | Date | Question | Options | Decision and reason |
|---|---|---|---|---|
| D31 | 2026-12-31 | Publish v1.0 | - | "publish then clean up": repo made public and `v1.0` released on GitHub, as the sibling repos were, then `clean.py`. A later release still needs the owner's word |
