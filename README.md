# homiel.github.io

Portfolio of Adalyn Lou: https://homiel.github.io

Static HTML, CSS and JavaScript, no framework. `python3 tools/build.py` writes every page.

- `tools/build.py` has the page layouts and the home page copy
- `tools/toys.py` and `toys.js` are the five things you can break on the home page
- `tools/content.py`, `tools/unwrite.py`, `tools/ui_sentinel.py` and `tools/llmd.py` hold the case studies
- `tools/diagrams.py` and `tools/flowdefs.py` draw the architecture diagrams as inline SVG

Each project has one color, set in `styles.css` as a `.c-*` class, with a dark version.

Fonts are self-hosted subsets of Gabarito, Google Sans Flex and Google Sans Code (SIL Open Font License, texts in `fonts/`).
