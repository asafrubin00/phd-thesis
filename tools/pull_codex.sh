#!/bin/sh
# Bring Codex's figure work (branch figures-codex) into this checkout: figure SVGs, its illus.css sections, its figtips blocks.
set -e
cd "$(dirname "$0")/.."
git fetch -q origin figures-codex:refs/remotes/origin/figures-codex
# usage: tools/pull_codex.sh 4 5 7 10   (only these figures' SVGs are taken; tips and CSS are always merged)
for n in "$@"; do f=source/book/figs/web/fig$n.svg; git show "origin/figures-codex:$f" > "$f"; done
git show origin/figures-codex:source/book/assets/illus.css > /tmp/cx-illus.css
git show origin/figures-codex:source/book/assets/figtips.js > /tmp/cx-figtips.js
python3 - <<'PY'
mine = open('source/book/assets/illus.css').read()
ch5 = mine[mine.index('/* ---- figures 20-33'):]
cx = open('/tmp/cx-illus.css').read()
if '/* ---- figures 20-33' in cx: cx = cx[:cx.index('/* ---- figures 20-33')]
open('source/book/assets/illus.css', 'w').write(cx.rstrip() + '\n\n' + ch5)
t = open('source/book/assets/figtips.js').read(); head = t[:t.index('FIGTIPS[2]')]
c = open('/tmp/cx-figtips.js').read(); c = c[c.index('FIGTIPS['):]
open('source/book/assets/figtips.js', 'w').write(head + c)
PY
rm -f /tmp/cx-illus.css /tmp/cx-figtips.js
