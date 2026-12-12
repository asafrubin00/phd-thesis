"""Split full.md into chapter files, convert images to PNG, and write an inventory."""
import re, os, sys, json
from PIL import Image

root = sys.argv[1]
L = open(os.path.join(root, 'full.md'), encoding='utf8').read().split('\n')

# start lines (1-based) found by inspecting the converted text
cuts = [(1, '00-front-matter'), (1101, '01-introduction'), (1329, '02-literature-review'),
        (2104, '03-methodology'), (2732, '04-qualitative-analysis'), (4337, '05-quantitative-analysis'),
        (5729, '06-results-discussion'), (6623, '07-conclusion'), (6753, '08-references'),
        (8364, '09-appendix')]

out = os.path.join(root, 'chapters'); os.makedirs(out, exist_ok=True)
img_out = os.path.join(root, 'images'); os.makedirs(img_out, exist_ok=True)

# images -> PNG (browsers can't show TIFF)
for f in os.listdir(os.path.join(root, 'media/media')):
    stem = os.path.splitext(f)[0]
    Image.open(os.path.join(root, 'media/media', f)).convert('RGBA').save(os.path.join(img_out, stem + '.png'))

def fix_imgs(s):
    return re.sub(r'media/media/(image\d+)\.\w+', r'../images/\1.png', s)

cite = re.compile(r'\(([^()]*?\b(?:19|20)\d{2}[a-z]?)\)')
inv = []
for k, (start, name) in enumerate(cuts):
    end = cuts[k + 1][0] - 1 if k + 1 < len(cuts) else len(L)
    text = fix_imgs('\n'.join(L[start - 1:end]))
    open(os.path.join(out, name + '.md'), 'w', encoding='utf8').write(text + '\n')
    inv.append({
        'file': name, 'lines': end - start + 1, 'words': len(text.split()),
        'tables': len(re.findall(r'(?m)^\|[-:| ]+\|\s*$', text)) + text.count('<table'),
        'images': len(re.findall(r'images/image\d+\.png', text)),
        'table_captions': len(set(re.findall(r'(?m)^\**Table (\d+(?:\.\d+)*)', text))),
        'figure_captions': len(set(re.findall(r'(?m)^\**Figure (\d+)', text))),
        'citation_brackets': len(cite.findall(text)),
    })

total_words = sum(i['words'] for i in inv)
src_words = len('\n'.join(L).split())
json.dump(inv, open(os.path.join(root, 'inventory.json'), 'w'), indent=1)
for i in inv: print(i)
print('words in chapters', total_words, 'vs full.md', src_words)
