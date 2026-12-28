"""Put redesigned figures (source/book/figs/web/figN.svg) into the book source (qmd) and the built site (docs).
Usage: python3 tools/inject_figs.py 2 10 18   (no numbers = every file in figs/web)
Each figure stays on its own line: <!--fig:N--><figure ...><svg ...>...</svg></figure>. The figure's opening tag is kept."""
import glob, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, 'source/book/figs/web')
nums = sys.argv[1:] or sorted(re.findall(r'fig(\d+)\.svg', ' '.join(os.listdir(WEB))), key=int)
files = glob.glob(os.path.join(ROOT, 'source/book/*.qmd')) + glob.glob(os.path.join(ROOT, 'docs/*.html'))
for n in nums:
    svg = open(os.path.join(WEB, f'fig{n}.svg')).read()
    svg = re.sub(r'<\?xml[^>]*>|<!--(?!fig:).*?-->', '', svg, flags=re.S)
    svg = re.sub(r'\s+xmlns="http://www.w3.org/2000/svg"', '', svg, count=1)
    svg = re.sub(r'>\s+<', '><', svg).strip()
    svg = re.sub(r'\s*\n\s*', ' ', svg)
    hit = 0
    for f in files:
        s = open(f).read()
        pat = re.compile(r'(<!--fig:%s-->\s*<figure[^>]*>).*?(</figure>)' % n, re.S)
        if not pat.search(s): continue
        s = pat.sub(lambda m: m.group(1) + svg + m.group(2), s, count=1)
        open(f, 'w').write(s); hit += 1
    print(f'fig {n}: replaced in {hit} files')
