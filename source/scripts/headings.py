"""Turn the thesis's bold-paragraph headings into real Markdown headings.
Wording is kept exactly; only the bold markers and heading level change.
A body paragraph that was wrongly styled as a Word heading is turned back into a paragraph."""
import re, sys, glob

num = re.compile(r'^(\d+(?:\.\d+)+)\.?\s')
for path in sorted(glob.glob(sys.argv[1] + '/0[1-7]-*.md')):
    L = open(path, encoding='utf8').read().split('\n')
    out, changes = [], 0
    # chapter title: "**CHAPTER n**", blank, "**TITLE**"
    m = re.match(r'^\*\*CHAPTER (\d+)\*\*$', L[0]); t = L[2].strip('* ')
    out.append(f'# Chapter {m.group(1)}: {t.title() if t.isupper() else t}' + ' {.unnumbered}')
    for line in L[3:]:
        s = line.strip()
        if s.startswith('#'):
            body = s.lstrip('#').strip()
            if not body: continue                      # empty Word heading
            if not num.match(body):                     # a sentence styled as a heading
                out.append(body); changes += 1; continue
            s = body
        plain = re.sub(r'\*\*', '', s).strip()
        whole_bold = s.startswith('**') and s.endswith('**') and len(plain) < 200
        mm = num.match(plain)
        if mm and (whole_bold or line.strip().startswith('#')):
            depth = mm.group(1).count('.') + 1          # 1.1 -> 2, 1.1.1 -> 3
            out.append('#' * min(depth, 5) + ' ' + re.sub(r'\s+', ' ', plain) + ' {.unnumbered}')
            changes += 1
        else:
            out.append(line)
    open(path, 'w', encoding='utf8').write('\n'.join(out))
    print(path, changes)
