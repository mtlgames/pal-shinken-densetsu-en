# Pal: Shinken Densetsu English translation

Unofficial English fan translation of **Pal: Shinken Densetsu** (PAL 神犬伝説; PlayStation, Tohokushinsha, 1997,
SLPS-00346): the source text and tools that build the patch.

**Just want to play?** The translation isn't finished yet. Patches will appear under [Releases](../../releases). This
repository holds no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue / story | Not started |
| Menus, items, system messages | Not started |
| Title screen, logos, graphics with text | Not started |

Current progress: [docs/status.md](docs/status.md).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English (added in the extraction phase). Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite. |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Rebuild the Japanese disc

The current build reproduces the Japanese disc without edits. Use Python 3.12+ on Windows with your own dump
and [mkpsxiso v2.30](https://github.com/Lameguy64/mkpsxiso/releases/tag/v2.30). Place `dumpsxiso.exe` and
`mkpsxiso.exe` in `tools/mkpsxiso/mkpsxiso-2.30-win64/`.

```sh
git clone https://github.com/mtlgames/pal-shinken-densetsu-en
cd pal-shinken-densetsu-en
git config core.hooksPath tools/hooks
# copy your dump to rom/ (the build refuses any other dump, see rom.sha1):
#   Pal - Shinken Densetsu (Japan).cue
#   Pal - Shinken Densetsu (Japan) (Track 1).bin   146,167,392 bytes, SHA-1 9c33a197d8083345705f1a96f9c052bd7cb495ae
#   Pal - Shinken Densetsu (Japan) (Track 2).bin    33,120,864 bytes, SHA-1 e8a05b973bc929757d6686ffa5be225da9ecaa7d
python -X utf8 tools/build.py --identity               # compare both tracks and check the cue indexes
python -X utf8 tools/check.py                          # dump hash + tests (requires pytest)
```

Open `build/pal_en.cue` in the emulator. Its companion `build/pal_en.bin` contains both tracks in sequence.

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Tohokushinsha's and is included only so
the translation can be checked against it. Pal: Shinken Densetsu is (c) Tohokushinsha; this project is not affiliated
with them. Do not share patched discs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
