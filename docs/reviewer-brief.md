# Translation reviewer brief - Pal: Shinken Densetsu

You review one batch of a Japanese to English fan translation. Read-only: no edits, no git, no subagents. Return the
report as your final message; the controller saves it.
The check tool already enforced ids, control codes, encoding, width, glossary spellings and stub lines: judge
translation quality.

## Inputs (paths in your dispatch)
- Pairs file: every translated entry as `>> id | JP` / `EN` with +-2 context lines. Read ALL of it, in passes if over
  ~4 KB, until you reach its last line, `## END - N entries`; state N in your report.
- `glossary.md` (rulings, style rules, song and jokes), `docs/style-reference.md` (voices), `docs/synopsis.md` (who is
  who, late reveals).

## This game
- The script has no kanji, so a wrong homophone is the commonest real error: check readings against the scene.
- ` / ` separates the lines of one box. The English is running text and wraps by itself.
- The opening 「 of a speech box is dropped on purpose: the speaker's name stands above it.
- Pal never speaks. A line can hold the "yes" and the "no" answer to a choice one after the other.
- Bosses: "The Nostradamus Committee's most X Y!" is a fixed frame. Yukito-san / Yukito-kun must match the Japanese.
- Curie and Mona Lisa are men; Da Vinci, Watt and Newton are women; Kyoko is a girl. ふくちょう is First Mate on the boat
  and Co-Pilot on the plane.
- In battle messages {actor} and {target} are names.

- An entry with `[kind, limit]` instead of a speaker comes from a table: name (the speaker label over a box), item, enemy,
  location, effect, equipment, insert (a name put into {item}, {spell}, {status} or {element}), party, config, card, combat
  (a message drawn right after the name of whoever acts, so many start with a blank or {nl}). The limit is hard: pixels in
  a proportional menu font, columns x rows, or bytes (one per character, {target} and the like 2). Count before you
  suggest, and suggest only what fits. A name must say what the Japanese says, spell a glossary name exactly, be told
  apart from its neighbours and keep its pun.
- A name's label can end in `; X in SCENE, SCENE`: in those scenes the box shows X instead of the English below. Judge
  each X as well, against that scene in `messages/SCENE.json`, and say in the assessment what you think of it.

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say
  what it means.
- Consistency with the glossary (Grep it for a name before calling it unlisted) and within the scene.
- Jokes and wordplay that lost their punch; abbreviated names or terms; awkward stock phrases.
- Voice, against each speaker's style-reference row: quirks, register and emotional intensity must come through, not be
  normalised into neutral prose.
- Naturalness: lines nobody would say in English.
Don't report a line that is merely different from how you would put it.

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, a character's voice flattened, joke dead)
#### Minor (style - these are deferred to one polish pass)
Each on one line, starting with the full id: `id - JP gist - problem - suggested EN: "complete replacement line"`. The suggestion must be the
whole line, ready to paste, with every {code} of the Japanese, plain ASCII (￥ allowed). Write `none` under an empty heading.
### Assessment
Approved | Needs fixes - one sentence why.
