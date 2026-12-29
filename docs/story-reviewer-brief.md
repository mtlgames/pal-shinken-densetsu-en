# Story reviewer brief - Pal: Shinken Densetsu

You read one chapter of a Japanese to English fan translation straight through, in story order, the way a player meets
it, judging what per-batch review (single lines, +-2 context) can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (paths in your dispatch)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP` / `EN`. Read ALL of it before judging,
  in passes if over ~4 KB, until you reach its last line, `## END - N entries`; state N in your report.
- `docs/synopsis.md` (plot, who is who, late reveals), `docs/style-reference.md` (voice per character), `glossary.md`
  (rulings, song, running jokes).

## This game
- Pal never speaks. A box can hold the "yes" and the "no" answer to a choice one after the other, so neighbours may
  contradict each other. Scenes are explored freely: the order of townspeople within a town means nothing.
- A box shared by several scenes is listed once, where it first appears.
- The opening 「 of a speech box is dropped on purpose. Speaker labels are translated separately.

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each on one line, starting with the full id: `id - JP gist - problem - suggested EN: "complete replacement line"`, the whole
line ready to paste, with every {code} of the Japanese, plain ASCII (￥ allowed). Write `none` under an empty heading.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
