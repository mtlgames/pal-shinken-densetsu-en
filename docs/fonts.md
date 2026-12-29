# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `tools/menufont.py` | Original pixel drawings for this project | Project-authored, no third-party font | Yes | Proportional menu text; words drawn into graphics (`tools/gfx_draw.py`) | - |
| `fonts/LiberationSans-Bold.ttf` | https://github.com/liberationfonts/liberation-fonts, 2.1.5 | SIL Open Font License 1.1 (`fonts/Liberation-LICENSE.txt`) | Yes, drawn into pictures | Company card, fang tablet, emblem | Rendered to pixels |
| `fonts/LiberationSerif-Bold.ttf` | same release | SIL Open Font License 1.1 | Yes, drawn into pictures | Staff credits (`tools/gfx_credits.py`) | Rendered to pixels |
| `tools/latin.py` | Original pixel drawings for this project | Project-authored, no third-party font | Yes | Printable ASCII in windows and menu sprites | Five columns, 6 px advance, descenders below baseline |
