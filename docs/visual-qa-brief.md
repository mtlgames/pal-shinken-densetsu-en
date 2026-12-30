# Visual-QA reviewer brief - Pal: Shinken Densetsu (PS1)

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only: no edits, no git, no
subagents.

## How to look
- Each tile is a pair: English on the left, the same moment of the original on the right. The yellow caption names it. A
  grey right half means the English needed one more page there.
- Read every English tile letter by letter. When something looks wrong, look at the original beside it: the same thing
  there is the game's own behaviour, `ok` with a note.

## Judge
Each tile is a pair under a yellow caption: the English build on the left, the same moment of the original Japanese game
on the right. Only the left half is judged; Japanese in the right half is normal. Read every English tile letter by
letter, and look at the original beside it before calling something a bug: what the original does too is `ok`.

An `issue` is any of:
- Japanese still visible in the English half;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: a label, a plate, an option in its cursor frame;
- garbage tiles, wrong or missing glyphs, stray pixels across letters, two words run together, a doubled space;
- broken line breaks: a word split mid-line, a page ending mid-sentence without a next page;
- an empty box or label where the original has text;
- a cursor or icon covering a letter; two choices joined on one line; a page whose first row is blank; text left over
  from the previous screen; Japanese pixels left beside English;
- a name that differs from `glossary.md`, a typo, or English that says something plainly different from the Japanese.

A defect that repeats across tiles or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor" or
"nit" is never a reason for `ok`.

Standing non-bugs, `ok`:
- a box mid-fade, a cursor or the wait arrow caught mid-blink, a map still loading after a warp;
- in `dog_*`: a blue "attacked!" without a name (the tour switches on an empty party place, same in the original), and other
  damage numbers than the original;
- a black screen behind a dialogue window or list: these tours show one box at a time without its scene;
- a speaker's name on the first row with no quotation marks: the opening bracket is dropped on purpose;
- fewer or more rows than the Japanese; text that starts at the left edge where the Japanese indents;
- a last row holding one or two words, when the text needs that many rows;
- in sheets named `messages_*`: every message has the same stand-in names and number (Yamanokami, Psycho Soldier, 99999,
  Horse Mackerel; テスト or other names in the original), so a sentence may be odd in sense ("Psycho Soldier ate the
  futon"). Judge layout, spacing, spelling and grammar;
- in sheets of single boxes a number, item or name taken from a story variable can be 0 or empty, as in the original;
- the wait arrow at the right end of the last row.

Kinds of sheets besides the single boxes:
- `messages_names`: the same message with every spell, element or party name; only the name changes.
- `screens` (menus, battles, title, credits, minigames), `maps` (town signs) and `play` (scenes running by themselves):
  both discs got the same buttons at the same frames, but English text has another length, so a pair can be some moments
  apart (another box, another pose, one side already back on the map). Judge the English half by itself then.
- menus were filled by the test: every item at 5, all members at level 99, or one name in every row of a list. `TEST?`,
  `123`, `???`, "Object unbound" and boxes about flags are the makers' own leftovers, shown on purpose.
- an enemy tag cut by the left or right edge of the picture in `battle_letters` is cut in the original too.
- checked against the original and settled: 東映 inside the triangle of the company card stays (a registered mark); the middle
  plate of the battle command diamond lies partly behind its four neighbours, and DONE lies over a face, in both; words of six
  or seven narrow letters (THUNDER, ESCAPE) fill a diamond up to its dots; in `play`, a small blue plate at the upper left
  with one or two odd characters is the game's own leftover when a scene runs by itself; leftover pieces of the title logo
  in `mg15`; scribble on posters, vending machines and notices that is no writing in the original either; 忍 on a ninja's
  forehead.
- English in the original art (START, CONFIG, FILE 1, GAME OVER, CONGRATULATION, HP/MP) stays as it is.

## Verdicts
One line per sheet: `id<TAB>ok|issue<TAB>what and where` (for an issue: which tile caption, which text, what is wrong).
