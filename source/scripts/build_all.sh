#!/bin/bash
# Full rebuild: chapters -> book sources -> ids/nav -> map data -> site -> header move
set -e
cd "$(dirname "$0")/.."
python3 scripts/build_book.py . >/dev/null
python3 scripts/enrich.py .
python3 scripts/build_map.py . >/dev/null
python3 scripts/place_figs.py .
[ "$1" = "pdf" ] && python3 scripts/build_pdfs.py .
cd book && quarto render 2>&1 | grep -iE "error|warn" || true
cd .. && python3 scripts/postrender.py book/_site
