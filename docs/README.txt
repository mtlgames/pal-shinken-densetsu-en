Pal: Shinken Densetsu (PS1, SLPS-00346) — English Translation v{VERSION}
========================================================================

Unofficial English fan translation of Pal: Shinken Densetsu (PAL 神犬伝説;
PlayStation, Tohokushinsha / Toei Video, 1997). No game data is included;
you must supply your own clean dump of the Japanese disc.

Translation Status
------------------
- Dialogue & story:        100% translated (6,767 boxes)
- Menus, items & system:   100% translated
- Battles & minigames:     100% translated
- Graphics & town signs:   100% translated (see Known Issues for 2 kept marks)
- Ending staff credits:    100% translated (23 cards)

Base Disc (Redump: Pal - Shinken Densetsu (Japan))
--------------------------------------------------
Patch target (Track 1 only):
  Pal - Shinken Densetsu (Japan) (Track 1).bin
  {BASE}

Unmodified companion files (keep alongside the patched Track 1):
  Pal - Shinken Densetsu (Japan) (Track 2).bin
  33,120,864 bytes, CRC32 BCDC33C1, SHA-1 e8a05b973bc929757d6686ffa5be225da9ecaa7d

  Pal - Shinken Densetsu (Japan).cue
  230 bytes, CRC32 600718AB, SHA-1 bb46ac34a8c28456108338f6f0148c83f6bd6d4c

Expected Patched Track 1
------------------------
  {PATCHED}

How to Patch and Play
---------------------
1. Apply Pal_Shinken_Densetsu_EN_v{VERSION}.xdelta to your clean
   "Pal - Shinken Densetsu (Japan) (Track 1).bin" using xdelta3 or Delta Patcher:
     xdelta3 -d -s "Pal - Shinken Densetsu (Japan) (Track 1).bin" \
       Pal_Shinken_Densetsu_EN_v{VERSION}.xdelta \
       "Pal - Shinken Densetsu (EN) (Track 1).bin"
2. Put the patched Track 1 .bin in the same folder as your original
   "Pal - Shinken Densetsu (Japan) (Track 2).bin" and
   "Pal - Shinken Densetsu (Japan).cue" (rename the patched Track 1 to match
   the FILE line in your .cue, or update that single FILE line in your .cue).
3. Load the .cue file in your PlayStation emulator.
4. Cold boot required: start a new game or load a normal memory card (.mcd)
   save. Do not load emulator savestates from the Japanese disc or an older
   patch version.

Tested Emulator
---------------
PCSX-Redux (QA fork qa-3) with a Japanese PlayStation BIOS (scph5500.bin).

Known Issues & Notes
--------------------
- The registered mark 東映 inside Toei's triangle logo on the boot card is
  kept as original; the company names beside it are in English.
- The 9-pixel 忍 mark on one ninja enemy's forehead is kept as part of the
  character's face art.
- The PS1 BIOS memory card manager reads Shift-JIS only, so the card directory
  title reads "ＰＡＬ：Ｆ１　Ｌｖn" without the place name. The in-game Save
  and Load screens display the full English location.
- Six staff names in the ending credits use common Hepburn readings where no
  official English spelling is attested.
- Using the Old Plate curio in battle prints the Bamboo Sword use message,
  matching an oversight in the original Japanese BATTLE.B.

Credits & Disclosure
--------------------
Project source, tools, and issue tracker:
  https://github.com/mtlgames/pal-shinken-densetsu-en

Fonts: Project-authored pixel fonts and Liberation Sans/Serif Bold (SIL OFL 1.1).
This translation was made with extensive AI assistance (Claude by Anthropic,
Codex by OpenAI, and Gemini by Google). Bug reports and corrections are welcome.

Pal: Shinken Densetsu is (c) Tohokushinsha / Toei Video. This is an unofficial
fan translation. Do not distribute pre-patched disc images.
