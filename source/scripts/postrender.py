"""Move the site header + contents panel (injected by Quarto inside #quarto-content) to the top of <body>."""
import glob, re, sys
for f in glob.glob(sys.argv[1] + '/*.html'):
    s = open(f, encoding='utf8').read()
    a = s.find('<header class="site-head"'); end = '<div class="scrim" id="scrim"></div>'; b = s.find(end)
    if a < 0 or b < 0: continue
    block = s[a:b + len(end)]; s = s[:a] + s[b + len(end):]
    m = re.search(r'<body[^>]*>', s); s = s[:m.end()] + '\n' + block + s[m.end():]
    open(f, 'w', encoding='utf8').write(s)
print('ok')
idx = sys.argv[1] + '/index.html'
s = open(idx, encoding='utf8').read()
if 'claude:search' not in s:
    s = s.replace('</title>', '</title>\n<meta name="claude:search" content="A web edition of a 2018 PhD thesis on knowledge management and breakthrough research productivity. Readers browse chapters, tables and figures from a contents panel, search the full text and switch between dark and light mode. Compact, dark navy and gold reading site, like an online monograph.">', 1)
    open(idx, 'w', encoding='utf8').write(s)

