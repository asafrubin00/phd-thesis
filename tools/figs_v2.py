"""Draw the thesis figures in the house style of Figures 1 and 12 (see figkit.py).
Usage: python3 tools/figs_v2.py 2 3 ...   (no numbers = all). Writes source/book/figs/web/figN.svg.
Then: python3 tools/inject_figs.py N ..."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from figkit import Fig, tw, wrap

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'source/book/figs/web')
FIGS = {}
def fig(n):
    def d(f): FIGS[n] = f; return f
    return d

def heading(F, x, y, title, cite=None, cite_text=None, anchor='start', size=14, teal=False):
    """A section title with its citation on the same line (citation muted, a link)."""
    F.add(f'<text class="fg-t{" gold-t" if teal else ""}" text-anchor="{anchor}" dominant-baseline="central"><tspan x="{x}" y="{y}" font-size="{size}" font-weight="600">{title}</tspan>'
          + (f'<tspan class="fg-cite muted" data-cite="{cite}" dx="8" font-size="{size-1.5}" font-weight="400">{cite_text}</tspan>' if cite else '') + '</text>')

def item(F, x, y, label, tip, size=14.5, dot='g'):
    """A bulleted item: small ring on a rail, label to its right."""
    F.add(f'<g class="fg-node fg-item" data-tip="{tip}" tabindex="0"><circle class="fg-dot {dot}" cx="{x}" cy="{y}" r="4.5"/>'
          f'<text class="fg-t" dominant-baseline="central"><tspan x="{x+16}" y="{y}" font-size="{size}" font-weight="500">{label}</tspan></text></g>')


@fig(2)
def f2():
    F = Fig(2, 1200, 530, 'The evolution of knowledge and innovation: three parallel streams converging on a seventh generation')
    # header: one line
    heading(F, 40, 30, 'Disruptive Innovation', 'Christensen 1997 2015', 'Christensen (1997; 2015)', size=16)
    F.rule(40, 54, 1160, 54)
    cols = [
        (40, 'Innovation generations', 'Rothwell 1994', 'Rothwell (1994)', 'innovation',
         [('First Generation Innovation (1G)', '1g'), ('Second Generation Innovation (2G)', '2g'), ('Third Generation Innovation (3G)', '3g'),
          ('Fourth Generation Innovation (4G)', '4g'), ('Fifth Generation Innovation (5G)', '5g')]),
        (430, 'Industrial revolutions', 'Schwab 2016', 'Schwab (2016)', 'industrial-revolutions',
         [('First Industrial Revolution (1IR)', '1ir'), ('Second Industrial Revolution (2IR)', '2ir'),
          ('Third Industrial Revolution (3IR)', '3ir'), ('Fourth Industrial Revolution (4IR)', '4ir')]),
        (820, 'Scientific progression', 'Gray 2009', 'Gray (2009)', 'scientific-progression',
         [('First Paradigm: Empirical (1st Gen)', 'empirical'), ('Second Paradigm: Theoretical (2nd Gen)', 'theoretical'),
          ('Third Paradigm: Computational (3rd Gen)', 'computational'), ('Fourth Paradigm: Data Exploration (4th Gen)', 'data-exploration')]),
    ]
    top, bot = 132, 330
    # the three latest stages are interrelated: one frame around that row
    F.add(f'<rect class="fg-band" x="24" y="{bot-22}" width="1152" height="44" rx="10"/>')
    for x, title, c, ct, tip, items in cols:
        F.add(f'<g class="fg-node fg-head" data-tip="{tip}" tabindex="0">'); heading(F, x, 92, title, c, ct); F.add('</g>')
        rx = x + 6
        F.rule(rx, top, rx, bot, 'fg-rail')
        step = (bot - top) / (len(items) - 1)
        for i, (lab, k) in enumerate(items):
            item(F, rx, top + i * step, lab, k)
    # 6G and 7G (Callaghan, 2017)
    heading(F, 62, 400, 'Sixth and Seventh Generations', 'Callaghan 2017', 'Callaghan (2017)')
    F.line([(46, bot + 22), (46, 436)], end='n')
    F.box(40, 438 + 0, 330, 66, ['Sixth Generation Innovation (6G)', 'Probabilistic Innovation'], tip='6g', size=14.5)
    F.box(470, 438, 300, 66, ['Seventh Generation (7G)'], tip='7g', kind='main', size=15)
    F.line([(370, 471), (468, 471)], end='g', cls='gold')
    F.line([(620, bot + 22), (620, 436)], end='g', cls='gold')
    return F


@fig(3)
def f3():
    F = Fig(3, 1200, 560, 'Punctuated equilibrium: performance over time, with long stages of incremental innovation broken by radical innovations')
    P = [(170,523),(320,447),(368,311),(443,371),(580,341),(597,219),(656,295),(748,234),(765,128),(855,248),(976,158)]
    m = lambda p: (110 + (p[0]-170) * 820/806, 80 + (p[1]-128) * 330/395)
    Q = [m(p) for p in P]
    X0, Y0, X1, Y1 = 80, 460, 960, 50
    F.line([(X0, Y0), (X0, Y1)], end='n'); F.line([(X0, Y0), (X1 + 20, Y0)], end='n')
    F.text(X0 - 22, (Y0 + Y1) / 2, 'Performance', size=13, weight=500, cls='muted')
    F.parts[-1] = F.parts[-1].replace('<text ', f'<text transform="rotate(-90 {X0-22} {(Y0+Y1)/2})" ')
    F.text(X1, Y0 + 26, 'Time', size=13, weight=500, cls='muted', anchor='end')
    # equilibrium stretches (grey) and the jumps (teal)
    eq = [(0, 1), (2, 3, 4), (5, 6, 7), (8, 9, 10)]
    for seg in eq:
        F.line([Q[i] for i in seg], end=None, cls='f3-curve eq')
    for a, b in [(1, 2), (4, 5), (7, 8)]:
        F.line([Q[a], Q[b]], end=None, cls='f3-curve accent')
    for i in (2, 5, 8):
        F.add(f'<circle class="fg-dot" cx="{Q[i][0]:.1f}" cy="{Q[i][1]:.1f}" r="5"/>')
    # key, right
    kx = 960
    F.add(f'<g class="fg-node fg-item" data-tip="radical-innovation" tabindex="0"><path class="fg-ln accent" d="M{kx} 190 L{kx+28} 190" stroke-width="2.4"/>')
    F.text(kx + 40, 210, ['Punctuated equilibrium,', 'or, the occurrence of a', 'radical innovation'], size=14, weight=400, anchor='start'); F.add('</g>')
    F.add(f'<g class="fg-node fg-item" data-tip="incremental-innovation" tabindex="0"><path class="fg-ln f3-curve eq" d="M{kx} 290 L{kx+28} 290"/>')
    F.text(kx + 40, 310, ['Stages of equilibrium,', 'where incremental', 'innovation occurs'], size=14, weight=400, anchor='start'); F.add('</g>')
    # example view: Apple, 1998 to 2015 (illustrative, not from the thesis)
    F.add('<g class="fg-view-ex">')
    lab = lambda i, s, dy=-18, anchor='middle': F.text(Q[i][0], Q[i][1] + dy, s, size=13, weight=600, anchor=anchor, cls='gold-t')
    lab(2, 'iPod (2001)'); lab(5, 'iPhone (2007)'); lab(8, 'iPad (2010)')
    sub = lambda x, y, s: F.text(x, y, s, size=12, weight=400, cls='muted')
    sub(190, 418, ['iMac (1998),', 'iBook (1999)'])
    sub(458, 312, ['iPod mini (2004),', 'iPod nano (2005)'])
    sub(664, 252, ['iPhone 3G (2008),', 'iPhone 3GS (2009)'])
    sub(872, 262, ['iPad 2 (2011),', 'iPad Air (2013),', 'iPad Pro (2015)'])
    F.text(X0, 520, 'Illustrative example, not from the thesis: the same curve, read as Apple’s products. Heights are not to scale.', size=12, weight=400, anchor='start', cls='muted')
    F.add('</g>')
    return F


def axes(F, x0, y0, x1, y1, xl, yl, size=14):
    F.line([(x0, y1), (x0, y0), (x1, y0)], end=None)
    F.text((x0 + x1) / 2, y0 + 24, xl, size=size, weight=500, cls='muted')
    F.text(x0 - 18, (y0 + y1) / 2, yl, size=size, weight=500, cls='muted')
    F.parts[-1] = F.parts[-1].replace('<text ', f'<text transform="rotate(-90 {x0-18} {(y0+y1)/2})" ')


@fig(4)
def f4():
    F = Fig(4, 600, 440, "Rothwell's U-curve: development cost against development time")
    axes(F, 52, 392, 560, 24, 'Development time', 'Development cost')
    F.add('<path class="fg-ln accent" d="M96 52 C120 262, 178 346, 290 364 S452 376, 494 302"/>')
    return F


@fig(5)
def f5():
    F = Fig(5, 600, 440, 'Development cost and time for each generation of innovation, from 3G to real-time 6G')
    axes(F, 52, 392, 560, 24, 'Development time', 'Development cost')
    C = [('M232 40 Q240 184 336 184', (348, 184), 'Third Generation (3G) process', '3g'),
         ('M170 120 Q178 264 296 264', (308, 264), 'Fourth Generation (4G) process', '4g'),
         ('M122 160 Q130 312 252 312', (264, 312), 'Fifth Generation (5G) process', '5g'),
         ('M84 250 Q92 356 196 356', (208, 356), 'Sixth Generation (6G): real time', '6g')]
    for d, (x, y), lab, k in C:
        F.add(f'<path class="fg-ln accent" d="{d}"/>')
        F.add(f'<g class="fg-node fg-item" data-tip="{k}" tabindex="0">'); F.text(x, y, lab, size=15.5, weight=500, anchor='start'); F.add('</g>')
    return F


@fig(7)
def f7():
    import math
    F = Fig(7, 600, 270, 'Crowdfunding volume by year, 2012 to 2015: circle area is proportional to value')
    V = [(2012, 2.7, '$2.7bn'), (2013, 6.1, '$6.1bn'), (2014, 16.2, '$16.2bn'), (2015, 34.4, '$34.4bn')]
    R = [math.sqrt(v) * 15.4 for _, v, _ in V]
    gap, base = 22, 196
    x = 30
    for (yr, v, lab), r in zip(V, R):
        cx, cy = x + r, base - r
        F.add(f'<g class="fg-node fg-item" data-tip="volume-{yr}" tabindex="0"><circle class="fg-ell bubble" cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}"/>')
        F.text(cx, base + 24, lab, size=15, weight=600, cls='gold-t')
        F.text(cx, base + 44, str(yr), size=13, weight=400, cls='muted')
        F.add('</g>')
        x = cx + r + gap
    F.text(570, 262, 'Circle area is proportional to value', size=11.5, weight=400, anchor='end', cls='muted')
    return F


@fig(8)
def f8():
    import math
    F = Fig(8, 820, 560, "Schwartz's circle of motivational values, grouped into four higher-order values")
    cx, cy, R = 410, 280, 200
    pt = lambda a, r: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    # right half: four wedges of 45 degrees; left half: five of 36 (Hedonism sits on the horizontal axis)
    W = [('universalism', -90, -45, ['Universalism']), ('benevolence', -45, 0, ['Benevolence']), (None, 0, 45, None), ('security', 45, 90, ['Security']),
         ('power', 90, 126, ['Power']), ('achievement', 126, 162, ['Achievement']), ('hedonism', 162, 198, ['Hedonism']),
         ('stimulation', 198, 234, ['Stimulation']), ('self-direction', 234, 270, ['Self-Direction'])]
    F.add(f'<circle class="fg-box" cx="{cx}" cy="{cy}" r="{R}"/>')
    for k, a0, a1, lab in W:
        x, y = pt(a0, R); F.rule(cx, cy, x, y, 'fg-rail')
        if not k: continue
        lx, ly = pt((a0 + a1) / 2, R * 0.66); anchor = 'middle'
        if k == 'universalism': lx, ly, anchor = cx + 12, cy - R * 0.62, 'start'
        if k == 'self-direction': lx, ly, anchor = cx - 12, cy - R * 0.62, 'end'
        F.add(f'<g class="fg-node fg-item" data-tip="{k}" tabindex="0">'); F.text(lx, ly, lab, size=13.5, weight=500, anchor=anchor); F.add('</g>')
    # Conformity (inner) and Tradition (outer) share one wedge
    rr = R * 0.6; (x0, y0), (x1, y1) = pt(0, rr), pt(45, rr)
    F.add(f'<path class="fg-rail" fill="none" d="M{x0:.1f} {y0:.1f} A{rr:.0f} {rr:.0f} 0 0 1 {x1:.1f} {y1:.1f}"/>')
    for k, r, lab in (('conformity', R * 0.38, 'Conformity'), ('tradition', R * 0.8, 'Tradition')):
        lx, ly = pt(22.5, r)
        F.add(f'<g class="fg-node fg-item" data-tip="{k}" tabindex="0">'); F.text(lx, ly, lab, size=13 if k == 'conformity' else 13.5, weight=500); F.add('</g>')
    F.add(f'<circle class="fg-dot n" cx="{cx}" cy="{cy}" r="3"/>')
    groups = [('Self-Transcendence', 'self-transcendence', -90, 0), ('Conservation', 'conservation', 0, 90),
              ('Self-Enhancement', 'self-enhancement', 90, 180), ('Openness to Change', 'openness-to-change', 180, 270)]
    for lab, k, a0, a1 in groups:
        r2 = R + 14
        (x0, y0), (x1, y1) = pt(a0 + 1.5, r2), pt(a1 - 1.5, r2)
        F.add(f'<path class="fg-ln gold" d="M{x0:.1f} {y0:.1f} A{r2} {r2} 0 0 1 {x1:.1f} {y1:.1f}"/>')
        am = (a0 + a1) / 2
        lx, ly = pt(am, R + 44)
        anchor = 'start' if math.cos(math.radians(am)) > 0.2 else ('end' if math.cos(math.radians(am)) < -0.2 else 'middle')
        F.add(f'<g class="fg-node fg-head" data-tip="{k}" tabindex="0">'); F.text(lx, ly, lab, size=14, weight=600, anchor=anchor, cls='gold-t'); F.add('</g>')
    return F


@fig(9)
def f9():
    F = Fig(9, 760, 440, 'The Organisational Climate Model: four models on two axes, internal or external focus and control or flexible orientation')
    X0, X1, Y0, Y1 = 150, 730, 30, 370          # plot area
    F.line([(X0, Y1), (X0, Y0 - 6)], end='n'); F.line([(X0, Y1), (X1 + 6, Y1)], end='n')
    bw, bh, g = 270, 150, 20
    Q = [('The Rational Goal Model', 'rational-goal', 0, 0), ('The Open Systems Model', 'open-systems', 1, 0),
         ('The Internal Process Model', 'internal-process', 0, 1), ('The Human Relations Model', 'human-relations', 1, 1)]
    for lab, k, i, j in Q:
        F.box(X0 + 20 + i * (bw + g), Y0 + j * (bh + g), bw, bh, [lab], tip=k, size=15)
    for lab, k, y in (('External focus', 'external-focus', Y0 + bh / 2), ('Internal focus', 'internal-focus', Y0 + bh + g + bh / 2)):
        F.add(f'<g class="fg-node fg-head" data-tip="{k}" tabindex="0">'); F.text(X0 - 16, y, lab, size=13.5, weight=500, anchor='end', cls='muted'); F.add('</g>')
    for lab, k, x in (('Control orientation', 'control-orientation', X0 + 20 + bw / 2), ('Flexible orientation', 'flexible-orientation', X0 + 20 + bw + g + bw / 2)):
        F.add(f'<g class="fg-node fg-head" data-tip="{k}" tabindex="0">'); F.text(x, Y1 + 26, lab, size=13.5, weight=500, cls='muted'); F.add('</g>')
    return F


@fig(10)
def f10():
    F = Fig(10, 1200, 590, 'Diagram of the literature review: from antecedent theory and 6G innovation to technological propensity, productivity and the individual factors around them')
    # left column
    F.box(40, 30, 300, 44, ['Antecedent theory (Figure 2)'], tip='antecedent', size=14.5)
    F.box(40, 110, 300, 70, ['Sixth Generation Innovation (6G)'], tip='sixth-generation', kind='main', size=15,
          cite='Callaghan 2014 2015 2016 2017', cite_text='Callaghan (2014, 2015, 2016, 2017)')
    F.line([(190, 74), (190, 108)])
    F.add('<g class="fg-node frame dotb"><rect class="fg-box" x="40" y="222" width="300" height="234" rx="10"/></g>')
    for i, (lab, k, c, ct) in enumerate([('Open Innovation', 'open-innovation', 'Chesbrough 2003a', 'Chesbrough (2003a)'),
                                         ('Crowdsourcing', 'crowdsourcing', 'Howe 2006', 'Howe (2006)'),
                                         ('Crowdfunding', 'crowdfunding', 'Brabham 2008 2013', 'Brabham (2008, 2013)')]):
        F.box(60, 240 + i * 70, 260, 58, [lab], tip=k, size=14.5, cite=c, cite_text=ct)
    F.line([(190, 180), (190, 220)])
    # middle: where 6G applies
    F.box(420, 30, 340, 44, ['Commercial Research and Development (R&D)'], tip='commercial', size=14)
    F.box(420, 110, 340, 44, ['Academic Research'], tip='academic', size=14.5)
    F.line([(340, 132), (418, 132)]); F.line([(378, 132), (378, 52), (418, 52)])
    # the core relationship
    F.add('<g class="fg-node frame"><rect class="fg-box" x="420" y="230" width="740" height="92" rx="10"/></g>')
    F.box(450, 251, 300, 50, ['Technological propensity'], tip='technological-propensity', kind='main', size=15)
    F.box(830, 251, 300, 50, ['Productivity'], tip='productivity', kind='main', size=15)
    F.line([(752, 276), (828, 276)], end='g', start='g', cls='gold')
    F.line([(590, 154), (590, 228)])
    F.line([(340, 276), (418, 276)])
    # individual factors (KSAOs)
    F.add('<g class="fg-node frame dotb"><rect class="fg-box" x="420" y="378" width="740" height="198" rx="10"/></g>')
    B = [('Personality', 'personality', 'Costa McCrae 1992', 'Costa & McCrae (1992)', 166),
         ('Motivational Values', 'motivational-values', 'Schwartz 1992', 'Schwartz (1992)', 166),
         ('Work Climate', 'work-climate', 'Patterson 2005', 'Patterson et al. (2005)', 166),
         ('Human Capital Investments (HCI)', 'human-capital', 'Becker 1962', 'Becker (1962)', 166)]
    x = 438
    for lab, k, c, ct, w in B:
        lines = ['Human Capital', 'Investments (HCI)'] if k == 'human-capital' else [lab]
        F.box(x, 396, w, 76, lines, tip=k, size=14, cite=c, cite_text=ct)
        F.line([(x + w / 2, 394), (x + w / 2, 324)])
        x += w + 40 / 3
    F.box(640, 486, 120, 34, ['Gender'], tip='gender', size=14)
    F.box(780, 486, 160, 34, ['Field of Study'], tip='field-of-study', size=14)
    F.add('<g class="fg-node fg-head" data-tip="ksoas" tabindex="0">')
    heading(F, 790, 549, "Knowledge, Skills, Abilities and Other Factors (KSOA’s)", 'King Anderson 2002', 'King & Anderson (2002)', anchor='middle', size=13.5)
    F.add('</g>')
    return F


@fig(11)
def f11():
    F = Fig(11, 600, 500, 'The three studies: Study 2 overlaps with Study 1 and with Study 3')
    C = [(300, 172, 150, 'Study 2', ['Academic researcher', 'analysis'], 'study-2', (300, 120)),
         (186, 340, 112, 'Study 1', ['Qualitative', 'analysis'], 'study-1', (176, 366)),
         (414, 340, 112, 'Study 3', ['Crowd-worker', 'analysis'], 'study-3', (424, 366))]
    for cx, cy, r, *_ in C:
        F.add(f'<circle class="fg-ell" cx="{cx}" cy="{cy}" r="{r}"/>')
    for cx, cy, r, t, sub, k, (lx, ly) in C:
        F.add(f'<g class="fg-node fg-item" data-tip="{k}" tabindex="0">')
        F.text(lx, ly - 22, t, size=17, weight=600); F.text(lx, ly + 10, sub, size=14, weight=400, cls='muted'); F.add('</g>')
    return F


@fig(13)
def f13():
    F = Fig(13, 600, 400, 'Mediation model: paths a, b and c, with the total, direct and indirect effects')
    F.box(215, 24, 170, 60, ['Mediator', 'Variable (MV)'], tip='mediator-variable', size=16)
    F.box(30, 170, 170, 60, ['Independent', 'Variable (IV)'], tip='independent-variable', size=16)
    F.box(400, 170, 170, 60, ['Dependent', 'Variable (DV)'], tip='dependent-variable', kind='main', size=16)
    F.line([(115, 168), (115, 54), (212, 54)]); F.line([(385, 54), (485, 54), (485, 168)])
    F.line([(200, 200), (398, 200)])
    F.text(100, 110, 'a', size=16, weight=500, cls='muted', anchor='end'); F.text(500, 110, 'b', size=16, weight=500, cls='muted', anchor='start')
    F.text(300, 186, 'c', size=16, weight=500, cls='muted')
    F.rule(30, 262, 570, 262)
    for i, (a, b) in enumerate([('1. Total effect', 'c = ab + c′'), ('2. Direct effect', 'c′ = c − ab'), ('3. Indirect effect', 'c − c′ = ab')]):
        F.text(120, 292 + i * 30, a, size=15.5, weight=500, anchor='start'); F.text(330, 292 + i * 30, b, size=15.5, weight=500, anchor='start', cls='gold-t')
    return F


@fig(14)
def f14():
    F = Fig(14, 600, 260, 'Mediation model: the mediator acts on the path from the independent to the dependent variable')
    F.box(215, 24, 170, 60, ['Mediator', 'Variable (MV)'], tip='mediator-variable', size=16)
    F.box(30, 160, 170, 60, ['Independent', 'Variable (IV)'], tip='independent-variable', size=16)
    F.box(400, 160, 170, 60, ['Dependent', 'Variable (DV)'], tip='dependent-variable', kind='main', size=16)
    F.line([(200, 190), (398, 190)]); F.line([(300, 84), (300, 188)])
    return F


def bitem(F, x, y, label, tip, size=13.5):
    F.add(f'<g class="fg-node fg-item" data-tip="{tip}" tabindex="0"><circle class="fg-ell bullet" cx="{x}" cy="{y}" r="2.2"/>'
          f'<text class="fg-t muted" dominant-baseline="central"><tspan x="{x+11}" y="{y}" font-size="{size}" font-weight="400">{label}</tspan></text></g>')

def listbox(F, x, y, w, title, tip, items, kind=''):
    """A titled box with a bullet list; returns its height."""
    h = 44 + len(items) * 21
    F.add(f'<g class="fg-node {kind}" data-tip="{tip}" tabindex="0" data-title="{title}"><rect class="fg-box" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')
    F.text(x + 16, y + 22, title, size=15, weight=600, anchor='start'); F.add('</g>')
    for i, (lab, k) in enumerate(items):
        bitem(F, x + 20, y + 46 + i * 21, lab, k)
    return h

D18 = {
 'ext': [('Human Capital Investments', 'human-capital', [('Education & Experience', 'education'), ('Support', 'support'), ('Cross Pollination', 'cross-pollination')]),
         ('Work Climate', 'work-climate', [('Freedom', 'freedom'), ('Incentive', 'incentive'), ('Collaboration', 'collaboration'), ('Managerial Support', 'managerial-support')]),
         ('Resource Availability', 'resources', [('Financial freedom', 'financial-freedom'), ('Reduce bureaucracy', 'bureaucracy'), ('Diverse source of funds', 'funds')])],
 'int': [('Personality', 'personality', [('Humility', 'humility'), ('Enthusiasm', 'enthusiasm'), ('Openness', 'openness'), ('Conscientiousness', 'conscientiousness'), ('Extraversion', 'extraversion')]),
         ('Technological Propensity', 'technology', [('Open Orientation', 'open-orientation'), ('Crowdsourcing', 'crowdsourcing'), ('Crowdfunding', 'crowdfunding'), ('Journal Publication Perception', 'publication'), ('Technological Use', 'technology-use')]),
         ('Innate Abilities', 'innate-ability', [('Intelligence', 'intelligence'), ('Perceptiveness', 'perceptiveness'), ('Track Record', 'track-record')]),
         ('Motivation', 'motivation', [('Intrinsic', 'intrinsic'), ('Satisfaction', 'satisfaction'), ('Resilience', 'resilience'), ('Worldview', 'worldview'), ('Extrinsic', 'extrinsic')])],
}

@fig(18)
def f18():
    gap = 14
    hs = {k: [44 + len(i) * 21 for _, _, i in v] for k, v in D18.items()}
    tot = {k: sum(v) + gap * (len(v) - 1) for k, v in hs.items()}
    H = max(tot.values()) + 70 + 30
    F = Fig(18, 1200, H, 'Model of the qualitative findings: external and internal drivers of breakthrough research productivity')
    top = 62
    cy = top + max(tot.values()) / 2
    F.box(480, cy - 42, 240, 84, ['Breakthrough Research', 'Productivity (BRP)'], tip='brp', kind='main', size=16)
    for side, x, w, bus, head, hk in (('ext', 40, 330, 425, 'External drivers', 'external-drivers'), ('int', 830, 330, 775, 'Internal drivers', 'internal-drivers')):
        F.add(f'<g class="fg-node fg-head" data-tip="{hk}" tabindex="0">'); F.text(x + w / 2, 32, head, size=14, weight=600, cls='gold-t'); F.add('</g>')
        y = top + (max(tot.values()) - tot[side]) / 2
        mids = []
        for (title, k, items), h in zip(D18[side], hs[side]):
            listbox(F, x, y, w, title, k, items)
            mids.append(y + 22)
            y += h + gap
        edge = x + w if side == 'ext' else x
        for m in mids:
            F.line([(edge, m), (bus, m)], end=None)
        F.line([(bus, min(mids)), (bus, max(mids))], end=None)
        F.line([(bus, cy), (478 if side == 'ext' else 722, cy)], end='g', cls='gold')
    return F


@fig(19)
def f19():
    L = [('Human Capital Investments (HCI)', 'human-capital', 'B1', [('Education and Experience', 'education'), ('Support', 'support'), ('Cross-pollination', 'cross-pollination'), ('HCI diversity', 'diversity')]),
         ('Work Climate', 'work-climate', 'B2', [('Freedom', 'freedom'), ('Incentive', 'incentive'), ('Collaboration', 'collaboration'), ('Managerial Support', 'managerial-support')]),
         ('Financial Resources', 'resources', 'B3', [('Financial Freedom', 'financial-freedom'), ('Reduce Bureaucracy', 'bureaucracy'), ('Diverse Source of Funds', 'funds')])]
    R = [('Personality', 'personality', 'A1', [('Humility', 'humility'), ('Enthusiasm', 'enthusiasm'), ('Openness', 'openness'), ('Conscientiousness', 'conscientiousness'), ('Extraversion', 'extraversion')]),
         ('Motivational Values', 'motivation', 'A2', [('Intrinsic Motivation', 'intrinsic'), ('Satisfaction', 'satisfaction'), ('Resilience', 'resilience'), ('Worldview', 'worldview'), ('Extrinsic Motivation', 'extrinsic')]),
         ('Innate Ability', 'innate-ability', 'A3', [('Intelligence', 'intelligence'), ('Track Record', 'track-record'), ('Perceptiveness', 'perceptiveness')]),
         ('Technological Propensity', 'technology', 'A4', [('Open Orientation', 'open-orientation'), ('Crowdsourcing', 'crowdsourcing'), ('Crowdfunding', 'crowdfunding'), ('Technological Use', 'technology-use'), ('Management/acceleration', 'acceleration'), ('Journal Publication Perception', 'publication')])]
    rows = []
    for i in range(4):
        n = max(len(L[i][3]) if i < len(L) else 0, len(R[i][3]))
        rows.append(max(n * 21 + 20, 76))
    top = 150
    H = top + sum(rows) + 16 * 3 + 20
    F = Fig(19, 1200, H, 'Derivation of propositions: from breakthrough research productivity to internal and external drivers and their facets')
    F.box(480, 20, 240, 56, ['Breakthrough Research', 'Productivity'], tip='brp', kind='main', size=15)
    for x, t, k in ((345, 'Proposition B: External Drivers', 'external-drivers'), (855, 'Proposition A: Internal Drivers', 'internal-drivers')):
        F.add(f'<g class="fg-node fg-head" data-tip="{k}" tabindex="0">'); F.text(x, 112, t, size=14, weight=600, cls='gold-t'); F.add('</g>')
    y = top; centres = []
    for i, h in enumerate(rows):
        cy = y + h / 2; centres.append(cy)
        for side, data in (('L', L), ('R', R)):
            if i >= len(data): continue
            title, k, prop, items = data[i]
            nx = 280 if side == 'L' else 700
            F.add(f'<g class="fg-node" data-tip="{k}" tabindex="0" data-title="{title}"><rect class="fg-box" x="{nx}" y="{cy-30}" width="220" height="60" rx="8"/>')
            t = title.replace(' (HCI)', '') if side == 'L' and i == 0 else title
            F.text(nx + 110, cy - 9, t, size=14.5 if tw(t, 14.5) <= 196 else 13.5, weight=500)
            F.text(nx + 110, cy + 15, f'Proposition {prop}', size=12, weight=600, cls='gold-t'); F.add('</g>')
            F.line([(600, cy), (nx + 222, cy)] if side == 'L' else [(600, cy), (nx - 2, cy)], end='n')
            lx = 48 if side == 'L' else 952
            n = len(items); y0 = cy - (n - 1) * 21 / 2
            F.rule(lx + 214 if side == 'L' else lx - 18, cy, nx if side == 'L' else nx + 220, cy, cls='fg-rail') if False else None
            F.add(f'<line class="fg-rail" x1="{nx if side == "L" else nx + 220}" y1="{cy}" x2="{nx - 14 if side == "L" else nx + 234}" y2="{cy}"/>')
            F.add(f'<line class="fg-rail" x1="{nx - 14 if side == "L" else nx + 234}" y1="{y0 - 6}" x2="{nx - 14 if side == "L" else nx + 234}" y2="{y0 + (n - 1) * 21 + 6}"/>')
            for j, (lab, kk) in enumerate(items):
                bitem(F, lx + 4, y0 + j * 21, lab, kk)
        y += h + 16
    F.line([(600, 76), (600, centres[-1])], end=None)
    return F


@fig(34)
def f34():
    F = Fig(34, 1200, 350, 'The research process: knowledge and financial inputs, guided by management, lead to research outcomes such as journal publications')
    F.box(40, 40, 170, 56, ['Knowledge inputs'], size=15)
    F.box(250, 40, 170, 56, ['Financial inputs'], size=15)
    F.box(40, 170, 380, 60, ['Research inputs'], size=15)
    F.line([(125, 96), (125, 168)]); F.line([(335, 96), (335, 168)])
    F.box(520, 40, 200, 56, ['Management'], size=15)
    F.box(520, 170, 200, 60, ['The research process'], kind='main', size=15)
    F.line([(620, 96), (620, 168)])
    F.line([(420, 200), (518, 200)])
    F.box(820, 170, 200, 60, ['Research outcomes'], size=15)
    F.line([(720, 200), (818, 200)])
    F.box(820, 270, 200, 56, ['Journal publications'], size=15)
    F.add('<line class="fg-rail" x1="920" y1="230" x2="920" y2="270"/>')
    return F


@fig(35)
def f35():
    P = [('Literature', 'literature', [('Typology of Innovative Performance Facilitators', ['Personality', 'Motivation', 'Job characteristics', 'Cognitive ability'], 'King & Anderson, 2002')]),
         ('Qualitative Analysis', 'qualitative', [('Drivers of BRP: internal', ['Personality', 'Motivation', 'Innate Ability', 'Technological propensity'], None),
                                                   ('Drivers of BRP: external', ['Work climate', 'Human Capital Investments (HCI)', 'Resource Availability'], None)]),
         ('Quantitative Analysis 1 (AR Sample)', 'academic-researchers', [('Determinants of academic productivity (Productivity)', ['Technological propensity', 'Human Capital Investments'], None),
                                                   ('Individual differentiators', ['Personality', 'Motivational values', 'Work climate perceptions', 'Human Capital Investments'], None)]),
         ('Quantitative Analysis 2 (CW Sample)', 'crowd-workers', [('Determinants of crowd-worker productivity (CWP)', ['Technological propensity', 'Human Capital Investments'], None),
                                                   ('Individual differentiators', ['Personality', 'Motivational values', 'Work climate perceptions', 'Human Capital Investments'], None)])]
    def hgt(groups):
        return 52 + sum(30 + len(it) * 21 + 10 for _, it, _ in groups) + 6
    hs = [hgt(g) for _, _, g in P]
    r1, r2 = max(hs[0], hs[1]), max(hs[2], hs[3])
    W = 555; xs = (30, 615); y1 = 20; y2 = y1 + r1 + 30
    F = Fig(35, 1200, y2 + r2 + 20, 'Synthesis of the findings: literature, qualitative analysis and the two quantitative analyses')
    for i, (title, k, groups) in enumerate(P):
        x = xs[i % 2]; y = y1 if i < 2 else y2; h = r1 if i < 2 else r2
        F.add(f'<g class="fg-node" data-tip="{k}" tabindex="0" data-title="{title}"><rect class="fg-box" x="{x}" y="{y}" width="{W}" height="{h}" rx="8"/>')
        F.text(x + 22, y + 30, title, size=15, weight=600, anchor='start', cls='gold-t'); F.add('</g>')
        yy = y + 64
        for sub, items, cite in groups:
            if cite:
                heading(F, x + 22, yy, sub, cite='King Anderson 2002', cite_text='King & Anderson (2002)', size=14)
            else:
                F.text(x + 22, yy, sub, size=14, weight=500, anchor='start')
            yy += 26
            for j, it in enumerate(items):
                F.text(x + 40, yy, f'{j + 1}.  {it}', size=13.5, weight=400, anchor='start', cls='muted'); yy += 21
            yy += 14
    return F


def main(nums):
    os.makedirs(OUT, exist_ok=True)
    for n in nums or sorted(FIGS):
        F = FIGS[int(n)]()
        open(os.path.join(OUT, f'fig{n}.svg'), 'w').write(F.svg())
        print('fig', n)

if __name__ == '__main__':
    main(sys.argv[1:])
