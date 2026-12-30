# homiel.github.io

Portfolio of Adalyn Lou: https://homiel.github.io

Static HTML, CSS and JavaScript, no framework. `python3 tools/build.py` writes every page.

- `tools/build.py` has the page layouts and `tools/home_data.py` the home page copy
- `tools/figures.py` draws the figure beside each project from that project’s results
- `tools/content.py`, `tools/unwrite.py`, `tools/ui_sentinel.py` and `tools/llmd.py` hold the case studies
- `tools/flowdefs.py`, `tools/charts.py` and `tools/diagrams.py` draw the diagrams and charts in the case studies

Each project has one color, set in `styles.css` as a `.c-*` class, with a dark version.

Fonts are self-hosted subsets of Gabarito, Google Sans Flex and Google Sans Code (SIL Open Font License, texts in `fonts/`).
