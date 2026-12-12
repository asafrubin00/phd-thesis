"""Post-process book/*.qmd: stable ids on headings, anchors on table/figure captions,
display-case for ALL-CAPS headings, and nav.js (the contents panel's data).
No body wording changes: ALL-CAPS headings are re-cased for display only."""
import re, os, glob, json, sys

BOOK = sys.argv[1] + '/book'
PAGES = [('index', 'Home'), ('preface', 'Declaration and Acknowledgements'), ('glossary', 'Acronyms and Definitions')]
CH = sorted(os.path.basename(p)[:-4] for p in glob.glob(f'{BOOK}/0[1-9]-*.qmd'))

# words that stay upper case when an ALL-CAPS heading is re-cased: acronyms used in the body text
body = ' '.join(open(f'{BOOK}/{c}.qmd', encoding='utf8').read() for c in CH)
body_nohead = re.sub(r'(?m)^#.*$', '', body)
ACR = {w for w in re.findall(r'\b[A-Z][A-Z0-9&]{1,}\b', body_nohead) if len(re.findall(r'\b%s\b' % re.escape(w), body_nohead)) >= 3}
ACR |= {'R&D', 'HCI', 'BRP', 'PVQ', 'TIPI', 'OCM', 'EFA', 'EFAS', 'PLS', 'SEM', 'ICT', 'IT', 'KM', 'II', 'A', 'B'}
SMALL = {'a', 'an', 'and', 'as', 'at', 'by', 'for', 'in', 'of', 'on', 'or', 'the', 'to', 'vs', 'with', 'from', 'into'}

def display_case(t):
    letters = re.sub(r'[^A-Za-z]', '', t)
    if not letters or sum(c.isupper() for c in letters) / len(letters) < 0.8:
        return t
    out = []
    for i, w in enumerate(t.split(' ')):
        core = re.sub(r'[^A-Za-z0-9&]', '', w)
        if core.upper() in ACR or re.fullmatch(r'[\d.]+', core or '0'):
            out.append(w)
        elif i > 1 and core.lower() in SMALL:
            out.append(w.lower())
        else:
            out.append(re.sub(r'[A-Za-z][A-Za-z\']*', lambda m: m.group(0).capitalize(), w.lower(), count=1))
    s = ' '.join(out)
    return s[0].upper() + s[1:]

CAP = re.compile(r'^[*_ ]*(Table|Figure)[*_ ]*(\d+)(?:\*\*[*_ ]*[:.]?|[*_ ]*[:.])[*_ ]*(.*)$')
HEAD = re.compile(r'^(#{2,5}) (.*?) \{\.unnumbered\}$')

nav = {'pages': [], 'tables': [], 'figures': []}
for p, t in PAGES:
    nav['pages'].append({'file': p, 'title': t, 'kind': 'front', 'heads': []})

for c in CH:
    path = f'{BOOK}/{c}.qmd'
    L = open(path, encoding='utf8').read().split('\n')
    title = re.match(r'# (.*?)( \{.*\})?$', L[0]).group(1)
    page = {'file': c, 'title': title, 'kind': 'chapter' if c[1] in '1234567' and c < '08' else 'back', 'heads': []}
    used = set(); stack = [page]
    for i, line in enumerate(L):
        m = HEAD.match(line)
        if m:
            level, text = len(m.group(1)), m.group(2)
            shown = display_case(text)
            num = re.match(r'^(\d+(?:\.\d+)*)', text)
            base = 's-' + (num.group(1).rstrip('.').replace('.', '-') if num else re.sub(r'\W+', '-', text.lower())[:30])
            hid = base; k = 2
            while hid in used: hid = f'{base}-{k}'; k += 1
            used.add(hid)
            L[i] = f'{m.group(1)} {shown} {{.unnumbered #{hid}}}'
            node = {'id': hid, 't': shown, 'l': level, 'c': []}
            while len(stack) > 1 and stack[-1]['l'] >= level: stack.pop()
            (stack[-1]['c'] if len(stack) > 1 else page['heads']).append(node); stack.append(node)
            continue
        cm = CAP.match(line) or (c == '02-literature-review' and re.match(r'^()(5): (Examples of Adjectives.*)$', line))
        if cm and cm.group(1) == '': cm = re.match(r'^(Table)?(5): (.*)$', line); kind_override = 'table'
        else: kind_override = None
        if cm and not line.startswith('|') and c < '09':
            kind, n, rest = (kind_override or cm.group(1).lower()), cm.group(2), cm.group(3)
            aid = f'{kind}-{n}'; k = 2
            while aid in used: aid = f'{kind}-{n}-{k}'; k += 1
            used.add(aid)
            L[i] = f'[]{{#{aid} .cap-anchor}}' + line
            cap = re.sub(r'[*_]', '', rest).strip()
            nav[kind + 's'].append({'n': n, 't': cap, 'file': c, 'id': aid, 'ch': title.split(':')[0]})
    open(path, 'w', encoding='utf8').write('\n'.join(L))
    nav['pages'].append(page)

for k in ('heads',):
    pass
open(f'{BOOK}/assets/nav.js', 'w', encoding='utf8').write('window.NAV=' + json.dumps(nav, ensure_ascii=False, separators=(',', ':')) + ';')
print('tables', len(nav['tables']), 'figures', len(nav['figures']),
      'headings', sum(len(re.findall(r'"id":"s-', json.dumps(p))) for p in nav['pages']))
