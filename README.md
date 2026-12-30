# Pal: Shinken Densetsu — English Translation

Unofficial English fan translation of **Pal: Shinken Densetsu** (PAL 神犬伝説; PlayStation, Tohokushinsha, 1997,
SLPS-00346): the source text, redrawn graphics, engine patches, and tools that build the patch.

**Just want to play?** Download the latest patch zip from [Releases](../../releases). This repository holds no
game data you can play; you need your own dump of the Japanese disc.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a
memory card (`.mcd`) or screenshot helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue & story (`A/SN.A`, 6,767 boxes) | Translated (100%) |
| Menus, items, curios, status, save/load, settings (`SLPS_003.46`) | Translated (100%) |
| Battles, enemy names, skills, spells, summons (`BATTLE.B`) | Translated (100%) |
| Title screen, logos, HUD icons, minigames, town signs, prize page | Translated (100%; see Known Issues for 2 kept marks) |
| Ending staff credits (`MOV/END.STR`, 23 cards) | Translated (100%) |

Verified with `jp_left.py` (`0` untranslated Shift-JIS runs across `SLPS_003.46`, `BATTLE.B`, `A/SN.A`, `MOVIE.EXE`),
full emulator visual QA, and chapter-by-chapter playtesting. Current progress: [docs/status.md](docs/status.md).

## Required base disc (Redump)

Apply the `.xdelta` patch to **Track 1 only** of the clean Japanese Redump dump of
[Pal - Shinken Densetsu (Japan)](http://redump.org/disc/46118/):

| File | Size (bytes) | CRC32 | MD5 | SHA-1 |
|---|---:|---|---|---|
| `Pal - Shinken Densetsu (Japan) (Track 1).bin` | 146,167,392 | `83D5447A` | `8fe1bda08d9ff09930a53311fe3a38ec` | `9c33a197d8083345705f1a96f9c052bd7cb495ae` |
| `Pal - Shinken Densetsu (Japan) (Track 2).bin` | 33,120,864 | `BCDC33C1` | `2152d43371551377e4a2de2608c22b98` | `e8a05b973bc929757d6686ffa5be225da9ecaa7d` |
| `Pal - Shinken Densetsu (Japan).cue` | 230 | `600718AB` | `262af088f01d67df31f91d6e9470e5a5` | `bb46ac34a8c28456108338f6f0148c83f6bd6d4c` |

## How to patch and play

1. Use [xdelta3](https://github.com/jmacd/xdelta) or [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher)
   to apply `Pal_Shinken_Densetsu_EN_vX.Y.xdelta` to `Pal - Shinken Densetsu (Japan) (Track 1).bin`.
2. Keep the patched Track 1 `.bin` in the same folder as your original `Pal - Shinken Densetsu (Japan) (Track 2).bin`
   and `Pal - Shinken Densetsu (Japan).cue` (using the Track 1 filename referenced in your `.cue`).
3. Open `Pal - Shinken Densetsu (Japan).cue` in your PlayStation emulator.
4. **Cold boot required:** always start from a cold boot (or load a regular memory card `.mcd` save). Do not load
   emulator savestates created on the Japanese disc or an older patch version.

**Tested in:** PCSX-Redux (QA fork `qa-3`) with a Japanese PlayStation BIOS (`scph5500.bin`).

## Known issues and intentional choices

- **Toei logo mark (`東映`):** The `東映` inside Toei's triangle logo on the boot card is kept as the company's
  registered mark; the company names beside it are in English (`docs/decisions.md` D15).
- **Ninja forehead mark (`忍`):** The 9-pixel `忍` character on one ninja enemy's forehead is kept as part of the
  character's face art (`docs/decisions.md` D28).
- **PS1 BIOS memory card title:** The PlayStation BIOS memory card manager reads Shift-JIS only, so the card
  directory title displays as `ＰＡＬ：Ｆ１　Ｌｖn` without the place name; the in-game Save and Load screens show
  the full English location (`docs/decisions.md` D20).
- **Credits staff name readings:** Six staff names in the ending credits use common Hepburn readings where no
  official English spelling is attested (`docs/decisions.md` D16).
- **Original game quirk (`BATTLE:1:58`):** Using the Old Plate curio in battle displays the Bamboo Sword use message,
  matching a copy-paste oversight in the original Japanese `BATTLE.B`.

## Building from source

Use Python 3.12+ on Windows with your own dump in `rom/`, [mkpsxiso v2.30](https://github.com/Lameguy64/mkpsxiso/releases/tag/v2.30)
in `tools/mkpsxiso/mkpsxiso-2.30-win64/`, [armips v0.11.0](https://github.com/Kingcom/armips/releases) in
`tools/armips/`, and [xdelta3](https://github.com/jmacd/xdelta) in `tools/xdelta3/`.

```sh
git clone https://github.com/mtlgames/pal-shinken-densetsu-en
cd pal-shinken-densetsu-en
git config core.hooksPath tools/hooks
# Copy your Japanese Redump files into rom/ (checked against rom.sha1)
python -X utf8 tools/gfx.py export
python -X utf8 tools/gfx_draw.py
python -X utf8 tools/build.py                # builds build/pal_en.cue + pal_en.bin + pal_en_track1.bin
python -X utf8 tools/check.py                # dump hash, tests, script lint, units, graphics check
```

## What's here

| Path | What it is |
|---|---|
| `messages/`, `script/` | Translated scenario boxes (`messages/`), executable and battle text (`script/SLPS`, `script/BATTLE`), and extracted Japanese reference (`script/SN`). |
| `glossary.md` | Binding names, terms, and style rules. |
| `tools/` | Python build chain, MIPS assembly hooks (`tools/english.asm`), fonts, graphics redraws, QA tours, and release script. |
| `tests/` | pytest suite. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Design rulings, progress, and phase verification checks. |
| `docs/fonts.md` | Fonts used and their licences. |
| `docs/screenshots/` | Project page screenshots. |

## Credits

- **Fonts:** Original pixel fonts authored for this project (`tools/latin.py`, `tools/menufont.py`), plus
  Liberation Sans Bold and Liberation Serif Bold (SIL Open Font License 1.1; see [docs/fonts.md](docs/fonts.md)).
- **Tools:** mkpsxiso, armips, xdelta3, PCSX-Redux.

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` and `messages/` is Tohokushinsha's and is
included only so the translation can be checked against it. Pal: Shinken Densetsu is (c) Tohokushinsha / Toei Video;
this project is unofficial and not affiliated with them. Do not share pre-patched discs.

The translation was made with extensive AI assistance (Claude by Anthropic, Codex by OpenAI, and Gemini by Google).
Corrections and bug reports are very welcome.
