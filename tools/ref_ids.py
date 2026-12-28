"""Give every entry in the references chapter a stable id (ref-surname-year) and write
docs/assets/refs.json, so figure citations can link to and preview their reference."""
import re, json, html, unicodedata
R = __file__.rsplit('/tools/', 1)[0] + '/'

def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def key_for(text, seen):
    t = html.unescape(re.sub(r'<[^>]+>', '', text)).strip()
    # surname: the words before the first comma, or before the first initial ("Callaghan C.")
    m = re.match(r"\s*(.+?)(?:,|\s+[A-Z]\.|\s*\()", t)
    y = re.search(r'\((\d{4}[a-z]?|n\.d\.)', t)
    if not m or not y: return None, t
    k = 'ref-' + slug(m.group(1)) + '-' + slug(y.group(1))
    base, i = k, 2
    while k in seen: k = f'{base}-{i}'; i += 1
    seen.add(k); return k, t

# docs
f = R + 'docs/08-references.html'; h = open(f).read()
a = h.index('reference-list'); b = h.index('</div>', a)
seen, data = set(), {}
def rep(m):
    if 'id="ref-' in m.group(1): k = re.search(r'id="(ref-[^"]+)"', m.group(1)).group(1); data[k] = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip(); seen.add(k); return m.group(0)
    k, t = key_for(m.group(2), seen)
    if not k: return m.group(0)
    data[k] = re.sub(r'\s+', ' ', t)
    return f'<p id="{k}"{m.group(1)}>{m.group(2)}</p>'
h = h[:a] + re.sub(r'<p([^>]*)>(.*?)</p>', rep, h[a:b], flags=re.S) + h[b:]
open(f, 'w').write(h)
json.dump(data, open(R + 'docs/assets/refs.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# qmd: same keys, in the same order
q = R + 'source/book/08-references.qmd'; s = open(q).read()
a = s.index('::: {.reference-list}'); b = s.index(':::', a + 5)
paras = s[a:b].split('\n\n'); seen2 = set(); out = []
for p in paras:
    if p.startswith(':::') or not p.strip() or p.lstrip().startswith('[]{#ref-'): out.append(p); continue
    k, _ = key_for(p, seen2)
    out.append(f'[]{{#{k}}}{p}' if k else p)
s = s[:a] + '\n\n'.join(out) + s[b:]
open(q, 'w').write(s)
print(len(data), 'refs;', sum(1 for p in out if p.startswith('[]{#ref-')), 'in qmd')
