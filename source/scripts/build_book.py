"""Build the Quarto book sources (book/) from the converted chapter files (chapters/).
Body wording is never changed: only images, headings and page furniture are reformatted."""
import re, os, glob, shutil, sys

ROOT = sys.argv[1]
SRC, OUT = f'{ROOT}/chapters', f'{ROOT}/book'
os.makedirs(OUT, exist_ok=True)
shutil.copytree(f'{ROOT}/images', f'{OUT}/images', dirs_exist_ok=True)
TEXT_WIDTH_IN = 6.3

IMG = re.compile(r'<img src="\.\./images/(image\d+\.png)"[^>]*?width:([\d.]+)in[^>]*?/?>')

def convert_images(text):
    out = []
    for line in text.split('\n'):
        imgs = IMG.findall(line)
        if not imgs:
            out.append(line); continue
        rest = IMG.sub('', line).strip()
        widths = [min(100, round(float(w) / TEXT_WIDTH_IN * 100)) for _, w in imgs]
        if len(imgs) > 1 and sum(widths) <= 100:          # diagram + key side by side
            out.append(' '.join(f'![](images/{f}){{width={w}%}}' for (f, _), w in zip(imgs, widths)))
        else:
            for (f, _), w in zip(imgs, widths):
                out.append(f'![](images/{f}){{width={w}%}}\n')
        if rest.startswith('#'):                            # image sat inside a heading line
            rest = rest.lstrip('#').strip()
        if rest:
            out.append('\n' + rest)
    return '\n'.join(out)

NUM = re.compile(r'^(\d+(?:\.\d+)+)\.?\s')

def bold_headings(text, top):
    """For the appendix: bold numbered paragraphs -> headings, relative to section number `top`."""
    out = []
    for line in text.split('\n'):
        s = line.strip(); plain = s.replace('**', '').strip()
        m = NUM.match(plain)
        if m and s.startswith('**') and s.endswith('**') and len(plain) < 200:
            depth = m.group(1).count('.') + 1
            out.append('#' * min(depth, 5) + ' ' + re.sub(r'\s+', ' ', plain) + ' {.unnumbered}')
        else:
            out.append(line)
    return '\n'.join(out)

def pdf_link(stem):
    return f'\n::: {{.pdf-link}}\n[Download this chapter as a PDF](pdf/{stem}.pdf){{.btn .btn-outline-secondary .btn-sm}}\n:::\n'

def write(name, text):
    text = re.sub(r'(?m)^\d+\)\s*\n', '', text)   # empty numbered list items left over from Word
    open(f'{OUT}/{name}', 'w', encoding='utf8').write(text.rstrip() + '\n')

# ---- chapters 1-7 (headings already converted)
for path in sorted(glob.glob(f'{SRC}/0[1-7]-*.md')):
    stem = os.path.basename(path)[:-3]
    lines = open(path, encoding='utf8').read().split('\n')
    write(stem + '.qmd', lines[0] + '\n' + pdf_link(stem) + convert_images('\n'.join(lines[1:])))

# ---- references
refs = open(f'{SRC}/08-references.md', encoding='utf8').read().split('\n')
assert refs[0].strip() == '**8. REFERENCES**'
write('08-references.qmd', '# References {.unnumbered}\n' + pdf_link('08-references') +
      '\n::: {.reference-list}\n' + '\n'.join(refs[1:]) + '\n:::\n')

# ---- appendix
app = open(f'{SRC}/09-appendix.md', encoding='utf8').read().split('\n')
assert app[0].strip() == '**9. APPENDIX**'
write('09-appendix.qmd', '# Appendix {.unnumbered}\n' + pdf_link('09-appendix') +
      convert_images(bold_headings('\n'.join(app[1:]), 9)))

# ---- front matter, split into home page, preface and glossary
fm = open(f'{SRC}/00-front-matter.md', encoding='utf8').read().split('\n')
def block(a, b):  # 1-based inclusive line range
    return '\n'.join(fm[a - 1:b]).strip()

abstract = block(21, 21)
declaration = block(41, 41)
ack = block(55, 61)
acronyms = block(1017, 1037)
alpha = block(1041, 1100)

body_words = sum(len(open(p, encoding='utf8').read().split()) for p in glob.glob(f'{SRC}/0[1-7]-*.md'))
write('index.qmd', f'''---
title: "Knowledge Management Determinants of Breakthrough Research Productivity"
pagetitle: "Knowledge Management Determinants of Breakthrough Research Productivity · Asaf Rubin"
---

::: {{#thesis-map .tmap}}
:::

::: {{.home-abstract}}
## Abstract {{.unnumbered #abstract}}

{block(11, 11)}

{abstract}
:::
''')

write('preface.qmd', f'''# Declaration and Acknowledgements {{.unnumbered}}

## Declaration {{.unnumbered}}

{declaration}

**ASAF RUBIN**

## Acknowledgements {{.unnumbered}}

{ack}
''')

write('glossary.qmd', f'''# Acronyms and Definitions {{.unnumbered}}

## List of Acronyms {{.unnumbered}}

{acronyms}

## Alpha Index Table {{.unnumbered}}

{alpha}
''')
print('built', sorted(os.listdir(OUT)))
