"""Render a PDF per chapter plus the full thesis with Quarto's Typst engine (no LaTeX needed)."""
import re, os, glob, shutil, subprocess, sys

ROOT = sys.argv[1]; only = sys.argv[2:]
BOOK, WORK = f'{ROOT}/book', f'{ROOT}/pdfbuild'
os.makedirs(WORK, exist_ok=True)
shutil.copytree(f'{BOOK}/images', f'{WORK}/images', dirs_exist_ok=True)
shutil.copytree(f'{BOOK}/figs', f'{WORK}/figs', dirs_exist_ok=True)
os.makedirs(f'{BOOK}/pdf', exist_ok=True)

def body(name):
    t = open(f'{BOOK}/{name}', encoding='utf8').read()
    t = re.sub(r'(?s)^---.*?---\n', '', t)                      # drop yaml
    t = re.sub(r'(?s)::: \{\.pdf-link\}.*?:::\n', '', t)          # drop download buttons
    t = re.sub(r'(?s)```\{=html\}\n<!--fig:(\d+)-->.*?\n```', lambda m: f'![](figs/fig{m.group(1)}.svg)', t)  # redrawn figures
    t = re.sub(r'(?s)::: \{#thesis-map \.tmap\}\n:::\n', '', t)
    return t

HEAD = '''---
title: "{title}"
subtitle: "Knowledge Management Determinants of Breakthrough Research Productivity"
author: "Asaf Rubin"
date: "2018-09-01"
date-format: "MMMM YYYY"
format:
  typst:
    toc: {toc}
    papersize: a4
    margin: {{x: 2.2cm, y: 2.4cm}}
    fontsize: 10.5pt
---
'''

def render(stem, title, text, toc):
    q = f'{WORK}/{stem}.qmd'
    text = re.sub(r'(?m)^# .*\n', '', text, count=1) if not toc else text   # title is in the header
    open(q, 'w', encoding='utf8').write(HEAD.format(title=title, toc=str(toc).lower()) + text)
    r = subprocess.run(['quarto', 'render', stem + '.qmd', '--to', 'typst'], cwd=WORK, capture_output=True, text=True)
    if r.returncode:
        print(stem, 'FAILED\n', r.stderr[-1500:]); return
    shutil.copy(f'{WORK}/{stem}.pdf', f'{BOOK}/pdf/{stem}.pdf')
    print(stem, 'ok')

chapters = sorted(os.path.basename(p) for p in glob.glob(f'{BOOK}/0[1-9]-*.qmd'))
for c in chapters:
    stem = c[:-4]
    if only and stem not in only: continue
    title = re.search(r'(?m)^# (.*?)( \{.*\})?$', body(c)).group(1)
    render(stem, title, body(c), False)

if not only or 'thesis' in only:
    parts = ['index.qmd', 'preface.qmd', 'glossary.qmd'] + chapters
    text = '\n\n'.join(('# Abstract {.unnumbered}\n' + body(p)) if p == 'index.qmd' else body(p) for p in parts)
    text = re.sub(r'(?m)^## Abstract \{\.unnumbered\}\n', '', text)
    render('thesis', 'PhD Thesis', text, True)
