"""Rebuild the Chapter 5 moderation plots (Figures 20-33) as compact, premium charts that sit beside the text.
Reads the values from each current figure (the <title> of every point), so the numbers never change.
Writes source/book/figs/web/figN.svg; then run tools/inject_figs.py 20 ... 33."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figkit import tw as textw
# read the values from the original plots (as committed in 2026-12, before this rebuild)
src = subprocess.run(['git', 'show', '27074fe:source/book/05-quantitative-analysis.qmd'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
W, H = 600, 430
T, B = 78, 350                           # plot area, top and bottom

def num(s): return float(s.replace(',', ''))
def fmt(v, big): return f'{v:,.0f}' if big else f'{v:.2f}'
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')

def mark(i, x, y, r=4.6):
    return (f'<circle class="fg-pt" cx="{x}" cy="{y:.1f}" r="{r}"/>' if i == 0 else
            f'<rect class="fg-pt" x="{x-r+0.4:.1f}" y="{y-r+0.4:.1f}" width="{2*r-0.8:.1f}" height="{2*r-0.8:.1f}" rx="1.5"/>')

for n in range(20, 34):
    f = re.search(r'<!--fig:%d-->(.*?)</figure>' % n, src, re.S).group(1)
    ticks = re.findall(r'<tspan x="80" y="[\d.]+">([^<]+)</tspan>', f)
    xlo, xhi = re.findall(r'font-size="14"[^>]*><tspan[^>]*>([^<]+)</tspan>', f)[:2]
    pts = re.findall(r'<title>(.*?), (low|high) (.*?): ([-\d.,]+)</title>', f)
    series = []
    for name, lvl, var, v in pts:
        if not series or series[-1]['name'] != name: series.append({'name': name, 'v': {}})
        series[-1]['v'][lvl] = num(v)
    var = pts[0][2]
    big = any(',' in t for t in ticks) or max(abs(num(t)) for t in ticks) > 100
    tv = [num(t) for t in ticks]; lo, hi = tv[0], tv[-1]
    L, R = (98 if big else 70), 580
    XL, XH = L + 74, R - 118                  # low / high positions
    y = lambda v: B - (v - lo) / (hi - lo) * (B - T)
    o = [f'<svg viewBox="0 0 {W} {H}" class="fg fg-ill fg-mod" role="img" aria-label="Moderation plot: productivity at low and high {esc(var)}, by {esc(series[0]["name"])} and {esc(series[1]["name"])}">']
    # legend, top left: plain line samples, no boxes
    x = L
    for i, s in enumerate(series):
        tw = textw(s['name'], 14, 500)
        o.append(f'<g class="fg-leg m-leg" data-s="{i}" tabindex="0" role="button" aria-label="Show or hide {esc(s["name"])}">'
                 f'<rect class="fg-legbox" x="{x-6}" y="20" width="{tw+52:.0f}" height="26" rx="4"/>'
                 f'<line class="fg-sl s{i}" x1="{x}" x2="{x+28}" y1="33" y2="33"/><g class="fg-pt s{i}">{mark(i, x+14, 33, 4)}</g>'
                 f'<text class="m-legt" x="{x+38}" y="33" dominant-baseline="central">{esc(s["name"])}</text></g>')
        x += tw + 64
    for t, v in zip(ticks, tv):
        yy = y(v)
        o.append(f'<line class="m-grid{" zero" if v == 0 and lo < 0 else ""}" x1="{L}" x2="{R}" y1="{yy:.1f}" y2="{yy:.1f}"/>'
                 f'<text class="m-tick" x="{L-10}" y="{yy:.1f}" text-anchor="end" dominant-baseline="central">{t}</text>')
    o.append(f'<text class="m-x" x="{XL}" y="{B+28}" text-anchor="middle">{esc(xlo)}</text><text class="m-x" x="{XH}" y="{B+28}" text-anchor="middle">{esc(xhi)}</text>')
    o.append(f'<text class="m-y" transform="rotate(-90 22 {(T+B)/2})" x="22" y="{(T+B)/2}" text-anchor="middle" dominant-baseline="central">Productivity</text>')
    for i, s in enumerate(series):
        y1, y2 = y(s['v']['low']), y(s['v']['high'])
        d = s['v']['high'] - s['v']['low']
        o.append(f'<g class="ser s{i}" data-s="{i}"><line class="fg-sl" x1="{XL}" y1="{y1:.1f}" x2="{XH}" y2="{y2:.1f}"/>')
        for lvl, xx, yy in (('low', XL, y1), ('high', XH, y2)):
            v = s['v'][lvl]; other = series[1 - i]['v'][lvl]
            oy = y(other)
            dy = 0 if abs(yy - oy) > 22 else (-9 if v >= other else 9)
            anc, dx = ('end', -12) if lvl == 'low' else ('start', 12)
            o.append(f'<g class="pt">{mark(i, xx, yy)}<title>{esc(s["name"])}, {lvl} {esc(var)}: {fmt(v, big)}</title>'
                     f'<text class="m-val" x="{xx+dx}" y="{yy+dy:.1f}" text-anchor="{anc}" dominant-baseline="central">{fmt(v, big)}'
                     + (f'<tspan class="m-delta" dx="7">{"+" if d >= 0 else "−"}{fmt(abs(d), big)}</tspan>' if lvl == 'high' else '') + '</text></g>')
        o.append('</g>')
    o.append(f'<text class="m-note" x="{R}" y="{H-14}" text-anchor="end">Values from the 2018 plot. Coloured: change from low to high.</text></svg>')
    os.makedirs(os.path.join(ROOT, 'source/book/figs/web'), exist_ok=True)
    open(os.path.join(ROOT, f'source/book/figs/web/fig{n}.svg'), 'w').write(''.join(o))
    print(n, [ (s['name'], s['v']) for s in series ])
