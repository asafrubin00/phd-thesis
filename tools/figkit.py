"""Small SVG kit for the thesis figures, in the house style of Figures 1 and 12.

House style (read off Figures 1 and 12, 28 Dec 2026):
- No panel or background inside the SVG: the page's figure card is the frame.
- Inter (class fg-t), node labels 15 units, weight 500; key nodes weight 600 with a teal outline (class main).
- Boxes: fill --fb, 1.3 stroke --fs, corner radius 8. Key boxes: teal stroke 2, fill --fm.
- Lines: 1.5 wide, colour --fl (fg-ln); teal (fg-ln gold) only for the one idea a figure is about.
- Small arrowheads (markers 7), chips (rx 11, 22 tall, 12.5 text) for labels on lines.
- Section labels: 13 units, weight 600, teal (gold-t) or muted, never large.
- Generous, even spacing on a grid; everything aligned; no glows, gradients, icons or decoration.
"""
from PIL import ImageFont

_FONTS = {}
def _font(size, weight):
    name = {400: 'Regular', 500: 'Medium', 600: 'SemiBold', 700: 'Bold'}[weight]
    k = (round(size * 4), weight)
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{name}.otf', k[0])
    return _FONTS[k]

def tw(s, size=15, weight=500):
    """Width of a line of Inter text, in SVG units."""
    return _font(size, weight).getlength(s) / 4

def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def wrap(s, width, size=15, weight=500):
    """Split text into lines no wider than width."""
    out, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if cur and tw(t, size, weight) > width:
            out.append(cur); cur = w
        else:
            cur = t
    if cur: out.append(cur)
    return out


class Fig:
    def __init__(self, n, w, h, label, extra_class=''):
        self.n, self.w, self.h, self.label = n, w, h, label
        self.cls = ('fg ' + extra_class).strip()
        self.parts = []
        m = lambda i, c, d: (f'<marker id="f{n}-{i}" class="fg-mk {c}" viewBox="0 0 10 10" refX="{9 if d else 1}" refY="5" '
                             f'markerWidth="7" markerHeight="7" orient="auto"><path d="{"M0 0L10 5L0 10z" if d else "M10 0L0 5L10 10z"}"/></marker>')
        self.defs = m('n', 'n', 1) + m('ns', 'n', 0) + m('g', 'g', 1) + m('gs', 'g', 0)

    def add(self, s): self.parts.append(s); return self

    # ---- text ----
    def text(self, x, y, lines, size=15, weight=500, anchor='middle', cls='', lh=None, cite=None, cite_text=None):
        """lines: a string or list of strings; y is the centre of the block. cite adds a muted citation line (a link)."""
        if isinstance(lines, str): lines = [lines]
        lh = lh or size * 1.3
        rows = [(l, size, weight, '') for l in lines]
        if cite: rows.append((cite_text, size * 0.84, 400, cite))
        total = sum((r[1] * 1.3) for r in rows) - (rows[-1][1] * 1.3 - rows[-1][1])
        yy = y - total / 2 + rows[0][1] / 2
        spans = []
        for (l, s, wgt, c) in rows:
            if c:
                spans.append(f'<tspan class="fg-cite muted" data-cite="{esc(c)}" x="{x:.1f}" y="{yy:.1f}" font-size="{s:.1f}" font-weight="{wgt}">{esc(l)}</tspan>')
            else:
                spans.append(f'<tspan x="{x:.1f}" y="{yy:.1f}" font-size="{s:.1f}" font-weight="{wgt}">{esc(l)}</tspan>')
            yy += s * 1.3
        return self.add(f'<text class="fg-t {cls}" text-anchor="{anchor}" dominant-baseline="central">{"".join(spans)}</text>')

    def label(self, x, y, s, anchor='middle', teal=True, size=13, weight=600, cls=''):
        return self.text(x, y, s, size=size, weight=weight, anchor=anchor, cls=('gold-t ' if teal else 'muted ') + cls)

    # ---- boxes ----
    def box(self, x, y, w, h, lines, tip=None, kind='', size=15, weight=500, rx=8, cite=None, cite_text=None, anchor='middle', pad=14, title=None):
        """x, y: top-left. kind: '', 'main', 'gfill', 'dotb', 'frame', 'soft'."""
        tx = x + w / 2 if anchor == 'middle' else x + pad
        g = f'<g class="fg-node {kind}"' + (f' data-tip="{esc(tip)}" tabindex="0"' if tip else '') + (f' data-title="{esc(title)}"' if title else '') + '>'
        self.add(g + f'<rect class="fg-box" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}"/>')
        if kind == 'main': weight = 600
        self.text(tx, y + h / 2, lines, size=size, weight=weight, anchor=anchor, cite=cite, cite_text=cite_text)
        return self.add('</g>')

    def fitbox(self, cx, cy, lines, tip=None, kind='', size=15, weight=500, padx=18, pady=11, minw=0, cite=None, cite_text=None, w=None):
        if isinstance(lines, str): lines = [lines]
        wgt = 600 if kind == 'main' else weight
        ww = w or max([tw(l, size, wgt) for l in lines] + ([tw(cite_text, size * .84, 400)] if cite else []) + [minw - 2 * padx]) + 2 * padx
        n = len(lines) + (0.84 if cite else 0)
        hh = size * 1.3 * n - size * 0.3 + 2 * pady
        self.box(cx - ww / 2, cy - hh / 2, ww, hh, lines, tip=tip, kind=kind, size=size, weight=weight, cite=cite, cite_text=cite_text)
        return (cx - ww / 2, cy - hh / 2, ww, hh)

    def bullets(self, x, y, items, size=13.5, gap=None, tip=None, cls=''):
        """A bullet list; y is the first line's centre. Bullets are small muted dots."""
        gap = gap or size * 1.55
        out = [f'<g class="fg-list {cls}"' + (f' data-tip="{esc(tip)}" tabindex="0"' if tip else '') + '>']
        for i, it in enumerate(items):
            yy = y + i * gap
            out.append(f'<circle class="fg-ell bullet" cx="{x+3:.1f}" cy="{yy:.1f}" r="2.2"/>'
                       f'<text class="fg-t muted" dominant-baseline="central" font-size="{size}"><tspan x="{x+13:.1f}" y="{yy:.1f}">{esc(it)}</tspan></text>')
        out.append('</g>')
        return self.add(''.join(out))

    # ---- lines ----
    def line(self, pts, end='n', start=None, cls='', d=None):
        """pts: list of (x, y) for a polyline, or d for a path. end/start: 'n' grey, 'g' teal, None."""
        if d is None:
            d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
        me = f' marker-end="url(#f{self.n}-{end})"' if end else ''
        ms = f' marker-start="url(#f{self.n}-{start}s)"' if start else ''
        return self.add(f'<path class="fg-ln {cls}" d="{d}"{me}{ms}/>')

    def chip(self, x, y, s, teal=False):
        w = tw(s, 12.5, 600) + 16
        self.add(f'<rect class="fg-chip{" g" if teal else ""}" x="{x-w/2:.1f}" y="{y-11:.1f}" width="{w:.1f}" height="22" rx="11"/>')
        return self.text(x, y, s, size=12.5, weight=600, cls='gold-t' if teal else '')

    def rule(self, x1, y1, x2, y2, cls='fg-grid'):
        return self.add(f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')

    def svg(self):
        return (f'<svg viewBox="0 0 {self.w} {self.h}" class="{self.cls}" role="img" aria-label="{esc(self.label)}">'
                f'<defs>{self.defs}</defs>' + ''.join(self.parts) + '</svg>')
