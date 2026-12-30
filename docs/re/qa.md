# QA in the emulator (phase 8)

`python -X utf8 tools/check_phase8.py` is the gate. It needs the tours, sheets and verdicts in `work/qa/`, which are not in git.

## The tours (`tools/tour.py`)

Each runs both discs headless with the same input and pastes English | original pairs into `work/qa/tour/<kind>/`. A run is skipped while the
disc, the Lua and its jobs are unchanged. Every text a run shows is logged, for `textcover.py`.

| Tour | Shows | How |
|---|---|---|
| `boxes` | every scenario box and choice list (6,436 distinct, 550 scenes) | steps the scenario's own print calls, `tools/debug/boxes.lua` |
| `messages` | every battle message and system text; every spell, element and party name | feeds them to the dialogue window, `messages.lua` |
| `screens` | menus, battles, shops, title, save and settings screens, credits, minigames, enemy names, place names | button routes in `SCREENS`, `screens.lua`, `patches.lua` |
| `play` | scenes with redrawn pictures, minigames, opening, ending | the scene runs by itself, `playscene.lua` |
| `maps` | the town signs | photographs whole maps, `mapview.lua`; keeps the places that differ |

A route name replays only that route: `tour.py screens config_prize`.

## A review round

    python -X utf8 tools/build.py
    python -X utf8 tools/tour.py strings
    python -X utf8 tools/tour.py maps      (then screens, play, messages, boxes)
    python -X utf8 tools/skill.py qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build build/pal_en.bin
    python -X utf8 tools/skill.py qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --size 200 --out-dir work/qa/chunks
    python -X utf8 tools/skill.py vqa.py codex work/qa/chunks/chunk_*.txt --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md --glossary glossary.md --batch 8 --jobs 10
    python -X utf8 tools/check_phase8.py

- Run `init` before the reviewers: a verdict counts only when it is newer than the sheet's entry in the manifest.
- `vqa.py` sends the brief from its line `## Judge` on.
- Check every issue against the original beside it. Fix it and tour again, or, when it is no defect, write `id<TAB>ok<TAB>reason` in a later file
  `work/qa/verdicts/recheck_N.tsv`. A case that comes back goes into `docs/visual-qa-brief.md`, with the reason.
- An unchanged sheet keeps its verdict across builds, so after a fix only the changed ones are read again.

## What the QA found

Beyond wording: the menu font stood 2 px high and lost the last row of its descenders, curio descriptions ran onto their frame, the scenario
wrote numbers and shop names in full-width letters, enemy name plates were off centre, and Japanese was left on the prize page and on about thirty
town signs. All fixed; details in `english.md` and `graphics.md`.
