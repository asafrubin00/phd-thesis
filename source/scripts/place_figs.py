"""Swap the scanned images of redrawn figures for the new inline SVGs (web) — marked so the PDF build can use the SVG files."""
import re, glob, json, sys, os
sys.path.insert(0, os.path.join(sys.argv[1], 'figwork'))
from figures import ALL
BOOK = sys.argv[1] + '/book'
os.makedirs(f'{BOOK}/figs', exist_ok=True)
done = 0
for path in sorted(glob.glob(f'{BOOK}/0[1-7]-*.qmd')):
    L = open(path, encoding='utf8').read().split('\n'); out = []; pend = []
    for line in L:
        if re.match(r'^!\[\]\(images/image\d+\.png\)', line.strip()) or (line.strip() == '' and pend):
            pend.append(line); continue
        m = re.search(r'\{#figure-(\d+) ', line)
        if m and int(m.group(1)) in ALL and any(p.strip() for p in pend):
            n = int(m.group(1)); f = ALL[n]()
            open(f'{BOOK}/figs/fig{n}.svg', 'w').write(f.svg(standalone=True))
            tip = '<p class="fig-tip">Hover or tap a box to highlight its links.</p>' if f.interactive else ''
            out.append(f'\n```{{=html}}\n<!--fig:{n}--><figure class="fig-svg" data-fig="{n}">{tip}{f.svg()}</figure>\n```\n')
            pend = []; done += 1
        else:
            out += pend; pend = []
        out.append(line)
    out += pend
    open(path, 'w', encoding='utf8').write('\n'.join(out))
print('figures placed', done)
