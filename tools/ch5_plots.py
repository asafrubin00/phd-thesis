"""Rebuild the Chapter 5 moderation plots (Figures 20-33) as compact, premium charts that sit beside the text.
Reads the values from each current figure (the <title> of every point), so the numbers never change.
Writes source/book/figs/web/figN.svg; then run tools/inject_figs.py 20 ... 33."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import subprocess
# read the values from the original plots (as committed in 2026-12, before this rebuild)
src = subprocess.run(['git', 'show', '27074fe:source/book/05-quantitative-analysis.qmd'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
W, H = 620, 500
T, B = 104, 404                          # plot box, top and bottom

def num(s): return float(s.replace(',', ''))
def fmt(v, big): return f'{v:,.0f}' if big else f'{v:.2f}'
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')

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
    L, R = (112 if big else 84), 590           # plot box, left and right (room for the change labels)
    XL, XH = L + 80, R - 140                  # low / high positions
    y = lambda v: B - (v - lo) / (hi - lo) * (B - T)
    o = [f'<svg viewBox="0 0 {W} {H}" class="fg fg-ill fg-mod" role="img" aria-label="Moderation plot: productivity at low and high {esc(var)}, by {esc(series[0]["name"])} and {esc(series[1]["name"])}">',
         f'<defs><linearGradient id="f{n}-gap" x1="0" x2="1"><stop class="m-gap0"/><stop offset="1" class="m-gap1"/></linearGradient>'
         f'<filter id="f{n}-glow" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="5"/></filter></defs>',
         f'<rect class="m-panel" x="14" y="14" width="{W-28}" height="{H-28}" rx="22"/>']
    # legend chips, top
    x = 40
    for i, s in enumerate(series):
        w = 86 + 9.4 * len(s['name'])
        mark = f'<circle class="fg-pt s{i}" cx="{x+40}" cy="52" r="5"/>' if i == 0 else f'<rect class="fg-pt s{i}" x="{x+35}" y="47" width="10" height="10"/>'
        o.append(f'<g class="fg-leg m-leg" data-s="{i}" tabindex="0" role="button" aria-label="Show or hide {esc(s["name"])}">'
                 f'<rect class="fg-legbox" x="{x}" y="34" width="{w:.0f}" height="36" rx="18"/><line class="fg-sl s{i}" x1="{x+18}" x2="{x+62}" y1="52" y2="52"/>{mark}'
                 f'<text class="m-legt" x="{x+72}" y="57">{esc(s["name"])}</text></g>')
        x += w + 14
    # grid and ticks
    for t, v in zip(ticks, tv):
        yy = y(v)
        o.append(f'<line class="m-grid{" zero" if v == 0 and lo < 0 else ""}" x1="{L}" x2="{R}" y1="{yy:.1f}" y2="{yy:.1f}"/>'
                 f'<text class="m-tick" x="{L-12}" y="{yy+5:.1f}" text-anchor="end">{t}</text>')
    o.append(f'<line class="m-axis" x1="{XL}" x2="{XL}" y1="{T}" y2="{B}"/><line class="m-axis" x1="{XH}" x2="{XH}" y1="{T}" y2="{B}"/>')
    o.append(f'<text class="m-x" x="{XL}" y="{B+30}" text-anchor="middle">{esc(xlo)}</text><text class="m-x" x="{XH}" y="{B+30}" text-anchor="middle">{esc(xhi)}</text>')
    o.append(f'<text class="m-y" transform="rotate(-90 34 {(T+B)/2})" x="34" y="{(T+B)/2+5}" text-anchor="middle">Productivity</text>')
    # the gap between the two lines
    a, b = series
    o.append(f'<path class="m-gapfill" fill="url(#f{n}-gap)" d="M{XL} {y(a["v"]["low"]):.1f}L{XH} {y(a["v"]["high"]):.1f}L{XH} {y(b["v"]["high"]):.1f}L{XL} {y(b["v"]["low"]):.1f}Z"/>')
    for i, s in enumerate(series):
        y1, y2 = y(s['v']['low']), y(s['v']['high'])
        d = s['v']['high'] - s['v']['low']
        o.append(f'<g class="ser s{i}" data-s="{i}"><line class="m-glow" x1="{XL}" y1="{y1:.1f}" x2="{XH}" y2="{y2:.1f}" filter="url(#f{n}-glow)"/>'
                 f'<line class="fg-sl" x1="{XL}" y1="{y1:.1f}" x2="{XH}" y2="{y2:.1f}"/>')
        for lvl, xx, yy in (('low', XL, y1), ('high', XH, y2)):
            v = s['v'][lvl]
            other = series[1 - i]['v'][lvl]
            dy = -14 if v >= other else 26
            mark = f'<circle class="fg-pt" cx="{xx}" cy="{yy:.1f}" r="7"/>' if i == 0 else f'<rect class="fg-pt" x="{xx-6.5}" y="{yy-6.5:.1f}" width="13" height="13" rx="2"/>'
            anc, dx = ('end', -14) if lvl == 'low' else ('start', 14)
            o.append(f'<g class="pt">{mark}<title>{esc(s["name"])}, {lvl} {esc(var)}: {fmt(v, big)}</title>'
                     f'<text class="m-val" x="{xx+dx}" y="{yy+dy*0.55+5:.1f}" text-anchor="{anc}">{fmt(v, big)}'
                     + (f'<tspan class="m-delta" dx="8">{"+" if d >= 0 else "−"}{fmt(abs(d), big)}</tspan>' if lvl == 'high' else '') + '</text></g>')
        o.append('</g>')
    o.append(f'<text class="m-note" x="{W-34}" y="{H-28}" text-anchor="end">Coloured figures: change from low to high · values read from the original 2018 plot</text></svg>')
    os.makedirs(os.path.join(ROOT, 'source/book/figs/web'), exist_ok=True)
    open(os.path.join(ROOT, f'source/book/figs/web/fig{n}.svg'), 'w').write(''.join(o))
    print(n, [ (s['name'], s['v']) for s in series ])
