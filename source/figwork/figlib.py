"""Tiny SVG diagram kit for the thesis figures.
Everything is drawn with CSS classes so the web page can theme it (dark/light);
a light stylesheet is embedded for the PDF/standalone version."""
import html, math

class Fig:
    def __init__(self, n, w, h, interactive=False, wide=False):
        self.n, self.w, self.h, self.parts, self.interactive, self.wide = n, w, h, [], interactive, wide
        self.mk = f'f{n}'

    # ---------- primitives ----------
    def add(self, s): self.parts.append(s)

    def text(self, x, y, s, cls='', anchor='middle', size=None, lh=1.25, weight=None, italic=False, rot=None):
        lines = s.split('\n') if isinstance(s, str) else s
        fs = size or 15
        attrs = f' font-size="{fs}"' + (f' font-weight="{weight}"' if weight else '') + (' font-style="italic"' if italic else '')
        tr = f' transform="rotate({rot} {x} {y})"' if rot else ''
        y0 = y - (len(lines) - 1) * fs * lh / 2
        sp = ''.join(f'<tspan x="{x}" y="{y0 + i * fs * lh:.1f}">{self._rich(l)}</tspan>' for i, l in enumerate(lines))
        self.add(f'<text class="fg-t {cls}" text-anchor="{anchor}" dominant-baseline="central"{attrs}{tr}>{sp}</text>')

    @staticmethod
    def _rich(l):
        # ^sup^ and _sub_ markup
        l = html.escape(l)
        import re
        l = re.sub(r'\^(.+?)\^', r'<tspan baseline-shift="super" font-size="70%">\1</tspan>', l)
        l = re.sub(r'_\{(.+?)\}', r'<tspan baseline-shift="sub" font-size="70%">\1</tspan>', l)
        return l

    def box(self, x, y, w, h, label='', cls='', size=None, node=None, rx=6, weight=None, anchor='middle', pad=12, italic=False):
        dn = f' data-n="{html.escape(node)}"' if node else ''
        tab = ' tabindex="0"' if node and self.interactive else ''
        self.add(f'<g class="fg-node {cls}"{dn}{tab}><rect class="fg-box" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>')
        if label:
            tx = x + w / 2 if anchor == 'middle' else x + pad
            self.text(tx, y + h / 2, label, size=size, weight=weight, anchor=anchor, italic=italic)
        self.add('</g>')
        return (x, y, w, h)

    def line(self, pts, cls='', end=True, start=False, a=None, b=None, curve=False):
        d = 'M' + ' L'.join(f'{p[0]:.1f} {p[1]:.1f}' for p in pts)
        if curve and len(pts) == 3:
            d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f} Q{pts[1][0]:.1f} {pts[1][1]:.1f} {pts[2][0]:.1f} {pts[2][1]:.1f}'
        gold = 'gold' in cls
        m = f'{self.mk}-{"g" if gold else "n"}'
        me = f' marker-end="url(#{m})"' if end else ''
        ms = f' marker-start="url(#{m}s)"' if start else ''
        da = f' data-a="{html.escape(a)}" data-b="{html.escape(b)}"' if a else ''
        self.add(f'<path class="fg-ln {cls}" d="{d}"{me}{ms}{da}/>')

    def ellipse(self, cx, cy, rx, ry, cls=''):
        self.add(f'<ellipse class="fg-ell {cls}" cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/>')

    def circle(self, cx, cy, r, cls=''):
        self.add(f'<circle class="fg-ell {cls}" cx="{cx}" cy="{cy}" r="{r}"/>')

    def raw(self, s): self.add(s)

    def brace(self, x1, y, x2, depth=18, up=True, cls=''):
        """horizontal curly brace from x1 to x2; tip points up (or down)"""
        s = -1 if up else 1; m = (x1 + x2) / 2; d = depth * s
        p = (f'M{x1} {y} C{x1} {y + d * .6} {x1 + 10} {y + d * .6} {m - 14} {y + d * .6} C{m - 4} {y + d * .6} {m} {y + d * .8} {m} {y + d} '
             f'C{m} {y + d * .8} {m + 4} {y + d * .6} {m + 14} {y + d * .6} C{x2 - 10} {y + d * .6} {x2} {y + d * .6} {x2} {y}')
        self.add(f'<path class="fg-ln nomk {cls}" d="{p}"/>')

    def vbrace(self, x, y1, y2, depth=18, left=True, cls=''):
        s = -1 if left else 1; m = (y1 + y2) / 2; d = depth * s
        p = (f'M{x} {y1} C{x + d * .6} {y1} {x + d * .6} {y1 + 10} {x + d * .6} {m - 14} C{x + d * .6} {m - 4} {x + d * .8} {m} {x + d} {m} '
             f'C{x + d * .8} {m} {x + d * .6} {m + 4} {x + d * .6} {m + 14} C{x + d * .6} {y2 - 10} {x + d * .6} {y2} {x} {y2}')
        self.add(f'<path class="fg-ln nomk {cls}" d="{p}"/>')

    # ---------- output ----------
    def defs(self):
        out = []
        for k in ('n', 'g'):
            out.append(f'<marker id="{self.mk}-{k}" class="fg-mk {k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z"/></marker>')
            out.append(f'<marker id="{self.mk}-{k}s" class="fg-mk {k}" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M10 0L0 5L10 10z"/></marker>')
        return '<defs>' + ''.join(out) + '</defs>'

    def svg(self, standalone=False):
        body = ''.join(self.parts)
        cls = 'fg' + (' fg-int' if self.interactive else '') + (' fg-wide' if self.wide else '')
        if standalone:
            return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" class="{cls}">'
                    f'<style>{PRINT_CSS}</style>{self.defs()}{body}</svg>')
        return f'<svg viewBox="0 0 {self.w} {self.h}" class="{cls}" role="img">{self.defs()}{body}</svg>'


PRINT_CSS = """
.fg-t{font-family:Inter,Helvetica,Arial,sans-serif;fill:#0d151e}
.fg-box{fill:#fff;stroke:#7b8796;stroke-width:1.3}
.main .fg-box{stroke:#8a6d2f;stroke-width:2;fill:#fbf6ea}
.main .fg-t{font-weight:700}
.solid .fg-box{fill:#0d151e;stroke:#0d151e} .solid .fg-t{fill:#fff}
.gfill .fg-box{fill:#f3ead3;stroke:#8a6d2f}
.dotb .fg-box{stroke-dasharray:3 3;fill:#fff}
.ghost .fg-box{stroke:none;fill:none}
.fg-ln{fill:none;stroke:#5b6878;stroke-width:1.3}
.fg-ln.dot{stroke-dasharray:2 4}.fg-ln.dash{stroke-dasharray:9 6}
.fg-ln.gold{stroke:#8a6d2f}.fg-ln.thick{stroke-width:2}
.fg-ln.accent{stroke:#8a6d2f;stroke-width:2.4}
.fg-mk.n path{fill:#5b6878}.fg-mk.g path{fill:#8a6d2f}
.fg-ell{fill:none;stroke:#5b6878;stroke-width:1.5}
.fg-ell.soft{fill:#f2f3f5}
.fg-ell.gold{stroke:#8a6d2f;fill:#fbf6ea}
.muted{fill:#5b6878}
.gold-t{fill:#8a6d2f}
.fg-keybox{fill:#fff;stroke:#c5ccd5}
.fg-lbl{fill:#f2f3f5}
.fg-ell.dot{fill:#9aa6b4;stroke:#7b8796}
.fg-ell.bubble{fill:#f3ead3;stroke:#8a6d2f}
.fg-ell.bullet{fill:#5b6878;stroke:none}
.frame .fg-box{fill:none;stroke:#9aa6b4}
.fg-ell.conv{fill:#eceff3;stroke:#7b8796}
.u{text-decoration:underline}
.accent-box .fg-box{fill:#8a6d2f;stroke:#8a6d2f}
.fg-grid{stroke:#e3e6ea;stroke-width:1}.fg-grid.zero{stroke:#7b8796;stroke-width:1.4}
.fg-axis{stroke:#5b6878;stroke-width:1.4}
.fg-sl{stroke:#0d151e;stroke-width:2.6;fill:none}.s1 .fg-sl,.fg-sl.s1{stroke:#8a6d2f;stroke-dasharray:8 6}
.fg-pt{fill:#0d151e}.s1 .fg-pt,.fg-pt.s1{fill:#8a6d2f}
.fg-legbox{fill:#fff;stroke:#c5ccd5}.fg-val{fill:#0d151e;font-weight:600}
.fg-chip{fill:#fff;stroke:#c5ccd5}.fg-chip.g{stroke:#8a6d2f;fill:#fbf6ea}
.fg-arc{fill:none;stroke:#8a6d2f;stroke-width:4;stroke-linecap:round}.fg-arc.ext{stroke:#7b8796;stroke-dasharray:2 6}
.fg-dot{fill:#fff;stroke:#0d151e;stroke-width:2}.conv .fg-dot{fill:#8a6d2f;stroke:#8a6d2f}.conv-k{fill:#8a6d2f;stroke:#8a6d2f}
.fg-ln.link{stroke:#9aa6b4;stroke-width:1.1;opacity:.75}.halo{paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-linejoin:round}.fg-ln.member{display:none}
"""
