# Translator brief - Pal: Shinken Densetsu (PlayStation, 1997)

You translate part of the Japanese script of Pal: Shinken Densetsu into English for a fan patch. It is a warm, silly
RPG: the stray puppy Pal is trained by the Seven Lucky Gods, becomes a human boy, and sets out with a god of poverty,
a mountain goddess and a lovesick schoolboy to rescue the girl who took him in from the Nostradamus Committee. Gags and
puns on nearly every screen, real feeling underneath.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents. Do not edit anything under `tools/`.
Read files over ~4 KB in parts (Read with offset/limit); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - every speaker's voice and how to do it in English. Match it.
2. `build/terms_<batch>.txt` - binding glossary rows for this batch. Read the rulings, the style rules, the song and the
   running jokes in `glossary.md` once.
3. `docs/synopsis.md` - "Who is who", "Late reveals" and the chapters your scenes belong to. Don't give a reveal away
   early.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese`, in story order. The script has no kanji: read it aloud, and use the
scene to choose between homophones. ` / ` separates the lines of one box: translate the box as one utterance.
- **form**: `speech` = the speaker's name stands above the text; `text` = narration, signs, or a speech that goes on
  (the speaker column then shows the name in brackets); `voice` = someone speaks without a name; `choice` = a menu option.
- Pal never speaks. Someone who seems to answer nobody is answering him.
- One id can be a box that several scenes share, so keep a generic line generic.
- **limit**: columns x rows, sometimes bytes. The game breaks the lines itself, so write running text. Use `{nl}` only
  where a break must fall (lists, signs, verse).

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`. The only other characters
the font has are `￥` and the `{heart}`-style codes from the input.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK.
Dry-run a long line with `python -X utf8 tools/batches.py fit "text" --id ID`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt
  wordplay so the joke still lands (no translator notes).
- Keep the speaker audible. JP register markers carry voice and must turn into English devices, not vanish. A line any
  speaker could have said is a mistake.
- Speech boxes: drop the outer 「 」, because the name above already says who speaks. A `voice` box keeps "...". Words quoted
  inside a line keep "...".
- Names and terms exactly as in the glossary. Never abbreviate to fit. There are 36 columns and three or four rows, and
  that is enough for nearly every box: if a line doesn't fit, tighten the English. If it can't fit without losing meaning,
  report it as `LONG: id`.
- Honorifics stay with a hyphen: Kaoru-chan, Zeus-sama, Yukito-san. "Yukito-san" and "Yukito-kun" must stay exactly as in
  the Japanese: the difference is a clue.
- ・・・ -> `...`, ！？ -> `!?`, full-width digits and letters -> ASCII, ３００￥ -> `￥300`.
- Codes in braces: copy every one. `{wait}`, `{page}` and the like keep their place in the sentence. No a/an right before a
  code that stands for a name.
- Sex of a speaker nobody states: avoid he/she (docs/synopsis.md says who is who).
- Townspeople: short, natural, each a little different. No "the Committee's activities are appreciated by me" calques.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
