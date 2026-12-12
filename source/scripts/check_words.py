"""Check every word of the source chapters appears on the rendered site and in the PDFs."""
import re,glob,collections,html,sys
import pypdfium2 as P
def toks(t): return re.findall(r"[a-z0-9]+", t.lower())
def strip_md(t):
    t=re.sub(r'!\[\]\([^)]*\)\{[^}]*\}','',t); t=re.sub(r'\{\.unnumbered\}','',t)
    t=re.sub(r'<(https?://[^>]+)>',r' \1 ',t)
    return html.unescape(re.sub(r'</?[a-zA-Z][a-zA-Z0-9]*(\s[^<>]*)?/?>',' ',t))
def html_text(f):
    s=open(f).read(); s=re.search(r'(?s)<main[^>]*>(.*)</main>',s).group(1)
    s=re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>','',s); return html.unescape(re.sub(r'<[^>]+>',' ',s))
def pdf_text(f):
    t=' \n'.join(pg.get_textpage().get_text_range() for pg in P.PdfDocument(f))
    t=t.replace('\xad','').replace('￾',''); return re.sub(r'(\w)[-‐‑]\s*\r?\n\s*(\w)',r'\1\2',t)
for src in sorted(glob.glob('chapters/0[1-9]*.md')):
    stem=src.split('/')[-1][:-3]
    a=collections.Counter(toks(strip_md(open(src).read())))
    b=collections.Counter(toks(html_text(f'book/_site/{stem}.html')))
    c=collections.Counter(toks(pdf_text(f'book/pdf/{stem}.pdf')))
    mh,mp=a-b,a-c
    print(f'{stem:26s} words {sum(a.values()):6d} | missing on site {sum(mh.values()):4d} {mh.most_common(5)} | missing in PDF {sum(mp.values()):4d} {mp.most_common(5)}')
