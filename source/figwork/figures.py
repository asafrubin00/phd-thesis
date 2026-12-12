"""All redrawn thesis figures (diagrams). Each function returns a Fig.
Coordinates follow the original figures' layout so the redraws stay faithful."""
import json, os
from figlib import Fig

HERE = os.path.dirname(__file__)

def key_legend(f, x, y, items, title='Key', size=14):
    """items: list of (kind, label); kinds: main, sub, solid, dot, ell, ext, assoc, med, mod, var"""
    h = 30 + 38 * len(items)
    f.raw(f'<g class="fg-key"><rect class="fg-keybox" x="{x}" y="{y}" width="250" height="{h}" rx="8"/>')
    f.text(x + 16, y + 20, title, anchor='start', size=size, weight=700)
    for i, (k, lab) in enumerate(items):
        yy = y + 46 + i * 38
        if k in ('main', 'sub', 'var', 'ext'):
            f.box(x + 16, yy - 13, 92, 26, 'Theme' if k == 'main' else 'Sub-theme' if k == 'sub' else 'Variable' if k == 'var' else '', cls={'main': 'main', 'sub': '', 'var': '', 'ext': 'dotb'}[k], size=11.5)
        elif k == 'ell':
            f.ellipse(x + 62, yy, 46, 13, 'soft')
        else:
            cls = {'solid': '', 'dot': 'dot', 'assoc': '', 'med': 'dash thick gold', 'mod': 'dash'}[k]
            f.line([(x + 18, yy), (x + 106, yy)], cls=cls, start=k in ('assoc', 'med', 'mod', 'dot'))
        f.text(x + 120, yy, lab, anchor='start', size=12.5, cls='muted')
    f.raw('</g>')


# ---------------------------------------------------------------- Figure 1
def fig1():
    f = Fig(1, 1400, 700)
    B = lambda *a, **k: f.box(*a, size=15, **k)
    B(487, 40, 126, 75, 'Motivational\nValues', node='mv')
    B(668, 40, 90, 42, 'Gender', node='ge')
    B(846, 40, 94, 54, 'Field of\nStudy', node='fs')
    B(43, 107, 152, 78, 'Human Capital\nInvestments (HCI)', node='hci')
    B(45, 297, 145, 79, 'Technological\nPropensity', node='tp', cls='main')
    B(782, 290, 152, 75, 'Productivity', node='pr', cls='main')
    B(265, 612, 155, 60, 'Personality', node='pe')
    B(670, 563, 135, 63, 'Work Climate\nPerceptions', node='wc')
    L = f.line
    # associations (thin, solid)
    L([(113, 296), (113, 188)]); L([(190, 300), (488, 117)]); L([(190, 312), (779, 300)]); L([(196, 182), (779, 293)])
    L([(66, 377), (262, 606)]); L([(190, 330), (667, 593)]); L([(264, 636), (30, 388), (42, 188)])
    # mediation (thick dashed)
    for pts in [[(196, 107), (484, 44)], [(152, 297), (486, 66)], [(613, 62), (798, 286)], [(196, 184), (700, 560)], [(190, 320), (660, 556)],
                [(190, 368), (322, 608)], [(420, 612), (798, 369)], [(420, 668), (818, 369)], [(735, 563), (864, 369)], [(790, 563), (924, 369)],
                [(43, 108), (2, 400), (262, 668)]]:
        L(pts, cls='dash thick gold')
    # moderation (thin dashed)
    L([(700, 82), (478, 228)], cls='dash'); L([(712, 82), (470, 305)], cls='dash'); L([(860, 94), (615, 257)], cls='dash'); L([(880, 94), (632, 305)], cls='dash')
    for lab, x, y in [('B3', 322, 52), ('A7', 465, 100), ('A3', 495, 138), ('A5', 96, 212), ('C3', 462, 212), ('C4', 608, 238), ('B1', 722, 262), ('C1', 450, 290),
                      ('C2', 606, 300), ('A1', 758, 330), ('A6', 756, 369), ('B2', 812, 398), ('B4', 888, 378), ('A8', 952, 380), ('A2', 272, 585), ('A4', 630, 598)]:
        f.text(x, y, f'H_{{{lab}}}', size=16, weight=700, cls='gold-t')
    key_legend(f, 1060, 20, [('var', ''), ('assoc', 'Association'), ('med', 'Mediation'), ('mod', 'Moderation')], title='Key')
    return f


# ---------------------------------------------------------------- Figure 2
def fig2():
    f = Fig(2, 1360, 760)
    f.brace(30, 165, 935, depth=70, up=True)
    f.text(483, 52, 'Disruptive Innovation\n(Christensen, 1997; 2015)', size=17)
    cols = [(108, 'Innovation\n(Rothwell, 1994)', 165, 107, ['1G', '2G', '3G', '4G', '5G'], 229, 63, 63),
            (358, 'Industrial\nRevolutions\n(Schwab, 2016)', 160, 347, ['1IR', '2IR', '3IR', '4IR'], 227, 63, 305),
            (675, 'Scientific Progression\n(Gray, 2009)', 165, 662, ['1^st^ Gen', '2^nd^ Gen', '3^rd^ Gen', '4^th^ Gen'], 212, 63, 623)]
    for lx, lab, ly, bx, items, y0, step, sx in cols:
        f.text(lx, ly, lab, anchor='start', size=16)
        for i, it in enumerate(items):
            y = y0 + i * step
            f.box(bx, y, 106, 47, it, cls='solid', size=16)
            f.line([(sx, y - 22 if i else y - 22), (sx, y + 23), (bx - 4, y + 23)])
    f.text(115, 590, '6G & 7G (Callaghan,\n2017)', anchor='start', size=16)
    f.line([(63, 540), (63, 708), (103, 708)])
    f.box(107, 640, 210, 93, '6G (Probabilistic\nInnovation)', cls='solid', size=16)
    f.box(1082, 608, 211, 95, '7G', cls='solid accent-box', size=18)
    f.line([(232, 520), (343, 476)]); f.line([(476, 458), (655, 445)]); f.line([(476, 480), (1050, 622)]); f.line([(780, 450), (1060, 592)]); f.line([(338, 648), (1075, 656)])
    return f


# ---------------------------------------------------------------- Figure 3
def fig3():
    f = Fig(3, 1190, 800)
    f.line([(138, 695), (138, 60)], end=False); f.line([(138, 692), (1030, 692)], end=False)
    f.text(70, 316, 'Performance', rot=-90, size=17); f.text(936, 750, 'Time', size=17)
    pts = [(170, 523), (320, 447), (368, 311), (443, 371), (580, 341), (597, 219), (656, 295), (748, 234), (765, 128), (855, 248), (976, 158)]
    f.raw('<polyline class="fg-ln accent" fill="none" points="' + ' '.join(f'{x},{y}' for x, y in pts) + '"/>')
    f.box(230, 20, 198, 107, 'Punctuated\nequilibrium, or, the\noccurrence of a\nradical innovation', size=15, anchor='start')
    f.box(917, 418, 182, 152, 'Stages of\nequilibrium,\nwhere\nincremental\ninnovation occurs', size=15, anchor='start')
    for q in [(368, 280), (548, 232), (730, 128)]:
        f.line([(368 if q[0] == 368 else 410, 127 if q[0] != 730 else 110), q], cls='gold')
    for q in [(292, 492), (552, 372), (720, 296)]:
        f.line([(915, 440 if q[0] != 292 else 465), q], cls='gold')
    return f


# ---------------------------------------------------------------- Figure 4
def fig4():
    f = Fig(4, 700, 600)
    f.line([(68, 48), (68, 522), (640, 522)], end=False)
    f.raw('<path class="fg-ln accent" d="M133 83 C160 330, 230 430, 360 455 S540 470, 585 383"/>')
    f.text(24, 300, 'Development cost', rot=-90, size=17); f.text(355, 567, 'Development time', size=17)
    return f


# ---------------------------------------------------------------- Figure 5
def fig5():
    f = Fig(5, 540, 400)
    f.line([(42, 18), (42, 345), (485, 345)], end=False)
    for (x0, y0, x1, y1, lab, lx, ly) in [(175, 30, 275, 172, '3G process', 330, 163), (120, 115, 242, 258, '4G process', 316, 234),
                                         (77, 150, 200, 296, '5G process', 266, 288), (55, 233, 158, 330, '6G Real Time', 230, 323)]:
        f.raw(f'<path class="fg-ln accent" d="M{x0} {y0} Q{x0 + 8} {y1} {x1} {y1}"/>')
        f.text(lx, ly, lab, size=15)
    f.text(22, 180, 'Development Costs', rot=-90, size=15); f.text(222, 380, 'Development Time', size=15)
    return f


# ---------------------------------------------------------------- Figure 6
def fig6():
    f = Fig(6, 900, 1080)
    def panel(oy, title, dots, arrows, funnel_y, vx, vy):
        f.box(15, oy, 860, 515, '', cls='frame')
        f.text(32, oy + 26, title, anchor='start', size=19, weight=700)
        (rx, ry), (dx, dy) = funnel_y[0], funnel_y[1]
        f.text(rx, ry, 'Research', size=13); f.line([(rx + 48, ry), (rx + 230, ry)])
        f.text(dx, dy, 'Development', size=13); f.line([(dx + 55, dy), (dx + 240, dy)])
        up, lo = funnel_y[2], funnel_y[3]
        f.raw('<polyline class="fg-ln" fill="none" points="' + ' '.join(f'{x},{y}' for x, y in up) + '"/>')
        f.raw('<polyline class="fg-ln" fill="none" points="' + ' '.join(f'{x},{y}' for x, y in lo) + '"/>')
        f.line([(vx, vy[0]), (vx, vy[1])], end=False, cls='thick')
        for a, b in arrows: f.line([a, b], cls='gold')
        for x, y in dots: f.circle(x, y, 10, 'dot')
    # closed
    panel(20, 'CLOSED MODEL', [(225, 207), (314, 217), (461, 254), (215, 341), (323, 341), (432, 312), (264, 369), (578, 293), (717, 302)],
          [((335, 220), (440, 250)), ((238, 341), (300, 341)), ((345, 338), (410, 320)), ((455, 308), (540, 294)), ((600, 295), (695, 300)), ((742, 300), (795, 300)),
           ((120, 323), (195, 348)), ((115, 332), (225, 378))],
          [(247, 95), (625, 95), [(205, 112), (558, 262), (775, 293)], [(205, 445), (558, 322), (775, 322)]], 560, (92, 520))
    f.text(618, 180, 'Firm\nBoundaries', size=12); f.line([(595, 170), (495, 225)]); f.line([(580, 195), (598, 254)])
    f.text(838, 296, 'Markets', size=13); f.text(90, 321, 'Research\nProjects', size=12)
    # open
    o = 535
    panel(555, 'OPEN MODEL', [(214, 740), (300, 749), (434, 712), (444, 786), (503, 675), (578, 675), (655, 675), (204, 870), (310, 870), (416, 842), (253, 897),
                             (473, 898), (560, 824), (693, 832), (655, 878), (310, 935), (397, 925), (417, 935), (369, 962), (463, 943)],
          [((320, 730), (415, 714)), ((455, 700), (483, 683)), ((522, 675), (558, 675)), ((598, 675), (635, 675)), ((320, 752), (425, 784)), ((227, 870), (290, 870)),
           ((333, 866), (397, 850)), ((436, 838), (520, 825)), ((580, 825), (675, 832)), ((713, 832), (770, 832)), ((462, 885), (428, 854)), ((667, 870), (685, 850)),
           ((110, 855), (185, 880)), ((108, 862), (213, 905))],
          [(238, 630), (605, 630), [(196, 648), (540, 795), (752, 822)], [(196, 970), (540, 852), (752, 852)]], 540, (628, 1045))
    f.text(598, 712, 'Firm\nBoundaries', size=12); f.line([(572, 705), (476, 757)]); f.line([(560, 728), (578, 784)])
    f.text(810, 826, 'Markets', size=13); f.text(85, 851, 'Research\nProjects', size=12)
    return f


# ---------------------------------------------------------------- Figure 7 (data: Massolution, 2015)
def fig7():
    f = Fig(7, 1200, 560)
    vals = [(2012, 2.7), (2013, 6.1), (2014, 16.2), (2015, 34.4)]
    k = 36; cy = 290; x = 40; prev = None
    for yr, v in vals:
        r = k * v ** 0.5; cx = x + r
        if prev: f.line([(prev, cy), (cx - r, cy)], end=False)
        f.raw(f'<circle class="fg-ell bubble" cx="{cx:.0f}" cy="{cy}" r="{r:.1f}"><title>{yr}: ${v}bn</title></circle>')
        f.text(cx, cy - r - 24, str(yr), size=17)
        f.text(cx, cy + r + 28, f'${v}bn', size=18, weight=700, cls='gold-t')
        prev = cx + r; x = cx + r + 34
    f.text(1180, 540, 'Circle area is proportional to value', anchor='end', size=12, cls='muted')
    return f


# ---------------------------------------------------------------- Figure 8
def fig8():
    f = Fig(8, 1380, 690)
    cx, cy, rx, ry = 690, 341, 316, 284
    f.ellipse(cx, cy, rx, ry, 'soft')
    f.line([(330, cy), (1075, cy)], end=False); f.line([(cx, 15), (cx, 668)], end=False)
    for x, y in [(512, 118), (405, 227), (400, 431), (490, 555), (912, 541), (912, 143)]:
        f.line([(cx, cy), (x, y)], end=False)
    f.line([(918, 343), (830, 463)], end=False)
    for t, x, y in [('Self-Direction', 607, 128), ('Universalism', 765, 153), ('Stimulation', 518, 224), ('Benevolence', 878, 283), ('Hedonism', 508, 340),
                    ('Conformity', 798, 372), ('Achievement', 500, 455), ('Tradition', 912, 455), ('Security', 780, 510), ('Power', 607, 534)]:
        f.raw(f'<rect class="fg-lbl" x="{x - len(t) * 5.2:.0f}" y="{y - 13}" width="{len(t) * 10.4:.0f}" height="26" rx="4"/>') if t == 'Hedonism' else None
        f.text(x, y, t, size=17)
    for t, x, y in [('Openness to Change', 185, 117), ('Self-Transcendence', 1145, 117), ('Self-Enhancement', 225, 578), ('Conservation', 1143, 578)]:
        f.text(x, y, t, size=27, cls='gold-t')
    return f


# ---------------------------------------------------------------- Figure 9
def fig9():
    f = Fig(9, 825, 590)
    f.line([(172, 492), (172, 38)]); f.line([(170, 490), (768, 490)])
    for (x, y, w, h, t) in [(226, 78, 195, 179, 'The Rational Goal\nModel'), (496, 78, 252, 179, 'The Open Systems\nModel'),
                            (226, 275, 195, 180, 'The Internal Process\nModel'), (496, 275, 252, 180, 'The Human Relations\nModel')]:
        f.box(x, y, w, h, t, cls='gfill', size=18)
    f.text(80, 58, 'External\nFocus', size=18); f.text(80, 452, 'Internal\nFocus', size=18)
    f.text(240, 545, 'Control\nOrientation', size=18); f.text(712, 545, 'Flexible\nOrientation', size=18)
    return f


# ---------------------------------------------------------------- Figure 10
def fig10():
    f = Fig(10, 1400, 830)
    B = lambda x, y, w, h, t, **k: f.box(x, y, w, h, t, size=17, anchor='start', **k)
    B(16, 23, 289, 51, 'Antecedent theory (Figure 2)')
    B(350, 55, 203, 47, 'Commercial R&D'); B(349, 124, 205, 46, 'Academic Research')
    B(12, 170, 291, 103, 'Sixth Generation Innovation\n(6G) (Callaghan, 2014, 2015,\n2016, 2017)', cls='main')
    f.vbrace(190, 300, 607, depth=26, left=True)
    B(217, 331, 290, 72, 'Open Innovation (Chesbrough,\n2003a)'); B(217, 423, 292, 72, 'Crowdsourcing (Howe, 2006)'); B(217, 514, 292, 73, 'Crowdfunding (Brabham,\n2008, 2013)')
    f.vbrace(550, 325, 628, depth=28, left=False)
    f.box(624, 244, 611, 104, '', cls='frame')
    B(649, 271, 242, 48, 'Technological propensity', cls='main'); B(1058, 271, 132, 47, 'Productivity', cls='main')
    B(639, 573, 201, 70, 'Personality (Costa\n& McCrae, 1992)'); B(864, 572, 208, 73, 'Motivational Values\n(Schwartz, 1992)')
    B(1093, 575, 233, 66, 'Work Climate\n(Patterson, et al., 2005)'); B(1181, 448, 205, 91, 'Human Capital\nInvestments (HCI)\n(Becker, 1962)')
    B(822, 684, 96, 38, 'Gender'); B(980, 684, 145, 38, 'Field of Study')
    f.brace(632, 717, 1335, depth=46, up=False)
    f.text(977, 805, 'Knowledge, Skills, Abilities and Other Factors (KSOA’s) (King & Anderson, 2002)', size=16)
    L = f.line
    L([(143, 75), (143, 166)]); L([(238, 168), (345, 82)]); L([(303, 176), (345, 146)]); L([(68, 278), (160, 454)])
    L([(555, 171), (620, 240)]); L([(555, 356), (620, 298)]); L([(906, 295), (1046, 294)], start=True, cls='gold')
    L([(690, 571), (748, 352)]); L([(911, 570), (906, 352)]); L([(1140, 573), (1072, 354)]); L([(1233, 447), (1200, 354)])
    return f


# ---------------------------------------------------------------- Figure 11
def fig11():
    f = Fig(11, 474, 457)
    f.circle(240, 170, 158, 'soft'); f.circle(128, 342, 107, 'soft'); f.circle(345, 342, 107, 'soft')
    f.raw('<style>.fg .fg-ell.soft{fill-opacity:.55}</style>')
    f.text(240, 152, 'Study 2 (Academic\nresearcher analysis)', size=17)
    f.text(118, 350, 'Study 1\n(Qualitative\nanalysis)', size=17)
    f.text(352, 352, 'Study 3\n(Crowd-\nworker\nanalysis)', size=17)
    return f


# ---------------------------------------------------------------- Figure 12
def fig12():
    f = Fig(12, 1380, 300)
    f.text(162, 48, 'Speed and efficiency', size=19, cls='gold-t')
    f.line([(1325, 97), (12, 97)], cls='gold')
    for t, x in [('Crowd-work Productivity', 140), ('Research Productivity', 633), ('Breakthrough Productivity', 1130)]:
        f.box(x - 135, 130, 270, 46, t, size=17)
    f.line([(33, 215), (1350, 215)], cls='gold')
    f.text(1120, 260, 'Innovativeness and breakthrough potential', size=19, cls='gold-t')
    return f


# ---------------------------------------------------------------- Figure 13
def fig13():
    f = Fig(13, 670, 400)
    f.box(232, 17, 153, 91, 'Mediator\nVariable (MV)', size=17); f.box(13, 198, 172, 74, 'Independent\nVariable (IV)', size=17)
    f.box(470, 198, 171, 74, 'Dependent\nVariable (DV)', size=17, cls='main')
    f.line([(110, 197), (230, 58)]); f.line([(540, 197), (388, 58)]); f.line([(186, 237), (467, 237)])
    f.text(150, 113, 'a', size=18, italic=True); f.text(497, 112, 'b', size=18, italic=True); f.text(330, 257, 'c', size=18, italic=True)
    for i, t in enumerate(['1.   Total effect: c = ab + c^2^', '2.   Direct effect: c^2^ = c – ab', '3.   Indirect effect: c – c^2^ = ab']):
        f.text(200, 320 + i * 25, t, anchor='start', size=16)
    return f


# ---------------------------------------------------------------- Figure 14
def fig14():
    f = Fig(14, 670, 300)
    f.box(224, 17, 181, 88, 'Mediator\nVariable (MV)', size=17); f.box(8, 197, 168, 71, 'Independent\nVariable (IV)', size=17)
    f.box(465, 197, 179, 71, 'Dependent\nVariable (DV)', size=17, cls='main')
    f.line([(177, 233), (462, 233)]); f.line([(310, 106), (310, 229)])
    return f


# ---------------------------------------------------------------- Figures 15–17: networks from the transcribed edge lists
def network(n, img, crop_x=0, key_at=None, extra=None):
    boxes = json.load(open(f'{HERE}/boxes{img}.json'))
    edges = json.load(open(f'{HERE}/e{img}.snapped.json'))
    mains = {e['a'] for e in edges if e['k'] == 'solid'}
    W = max(b['x'] + b['w'] for b in boxes) + 30; H = max(b['y'] + b['h'] for b in boxes) + 30
    off = 0
    if key_at == 'left': off = 280
    f = Fig(n, W + off, max(H, 330), interactive=True, wide=True)
    if extra: extra(f, off)
    for e in edges:
        (px, py), (qx, qy) = e['p'], e['q']
        pts = [(px + off, py), (qx + off, qy)]
        if e.get('via'): pts = [pts[0]] + [(x + off, y) for x, y in e['via']] + [pts[1]]
        dbl = e['k'] == 'dotted' and img != 22
        f.line(pts, cls='dot' if e['k'] == 'dotted' else 'theme', start=dbl, a=e['a'], b=e['b'])
    for b in boxes:
        t = b['t'].replace(' (', '\n(') if b.get('dotted') else b['t']
        if len(t) > 22 and '\n' not in t:
            words = t.split(' '); h = len(words) // 2 + (1 if len(words) % 2 else 0); t = ' '.join(words[:h]) + '\n' + ' '.join(words[h:])
        cls = 'main' if b['t'] in mains else ('dotb' if b.get('dotted') else '')
        f.box(b['x'] + off, b['y'], b['w'], b['h'], t, cls=cls, size=15 if b['t'] in mains else 13, node=b['t'], rx=5)
    items = [('main', 'Main theme'), ('sub', 'Sub-theme'), ('solid', 'Inter-theme'), ('dot', 'Sub-theme link')]
    if img == 22: items += [('ell', 'Convergent'), ('ext', 'External driver')]
    if key_at == 'left': key_legend(f, 10, 10, items)
    elif key_at: key_legend(f, key_at[0], key_at[1], items)
    return f

def fig15(): return network(15, 18, key_at='left')
def fig16(): return network(16, 19, key_at=(1150, 470))
def fig17():
    def ell(f, off): f.ellipse(826 + off, 550, 176, 262, 'soft conv')
    e = json.load(open(f'{HERE}/e22.snapped.json'))
    for x in e:
        if x['a'] == 'Extrinsic motivation' and x['b'].startswith('Incentive'):
            x['p'] = [105, 822]; x['via'] = [[132, 935]]; x['q'] = [766, 864]
    json.dump(e, open(f'{HERE}/e22.snapped.json', 'w'))
    return network(17, 22, key_at='left', extra=ell)


# ---------------------------------------------------------------- Figure 18
def fig18():
    f = Fig(18, 1400, 870)
    f.raw('<path class="fg-ln nomk" d="M18 130 C 10 700, 300 800, 606 800"/>'); f.raw('<path class="fg-ln nomk" d="M1350 118 C 1360 720, 1000 802, 678 802"/>')
    f.line([(600, 800), (612, 800)]); f.line([(684, 802), (672, 802)])
    f.line([(630, 208), (630, 843)], end=False)
    f.text(504, 836, 'External Drivers', size=20, cls='gold-t'); f.text(746, 845, 'Internal Drivers', size=20, cls='gold-t')
    f.box(566, 103, 156, 92, 'Breakthrough\nResearch\nProductivity\n(BRP)', cls='main', size=15, weight=700)
    groups = [(62, 38, 143, 87, 'Human Capital\nInvestments', ['Education &', '  Experience', 'Support', 'Cross Pollination'], 62, 157, (205, 42), (562, 110)),
              (1081, 23, 144, 87, 'Personality', ['Humility', 'Enthusiasm', 'Openness', 'Conscientiousness', 'Extraversion'], 1102, 142, (1080, 70), (726, 112)),
              (85, 348, 157, 89, 'Work Climate', ['Freedom', 'Incentive', 'Collaboration', 'Managerial Support'], 72, 463, (225, 343), (562, 140)),
              (1090, 285, 156, 86, 'Technological\nPropensity', ['Open Orientation', 'Crowdsourcing', 'Crowdfunding', 'Journal Publication Perception', 'Technological Use'], 1105, 404, (1090, 288), (726, 168)),
              (307, 507, 158, 89, 'Resource\nAvailability', ['Financial freedom', 'Reduce bureaucracy', 'Diverse source of', '  funds'], 278, 623, (398, 503), (594, 198)),
              (672, 533, 157, 86, 'Innate Abilities', ['Intelligence', 'Perceptiveness', 'Track Record'], 698, 650, (758, 530), (665, 198)),
              (937, 521, 158, 89, 'Motivation', ['Intrinsic', 'Satisfaction', 'Resilience', 'Worldview', 'Extrinsic'], 958, 636, (992, 518), (722, 186))]
    for x, y, w, h, t, items, lx, ly, a, b in groups:
        f.box(x, y, w, h, t, size=15, weight=700)
        for i, it in enumerate(items):
            if not it.startswith('  '): f.circle(lx + 4, ly + i * 19.5, 2.6, 'bullet')
            f.text(lx + 30, ly + i * 19.5, it.strip(), anchor='start', size=14)
        f.line([a, b])
    return f


# ---------------------------------------------------------------- Figure 19
def fig19():
    f = Fig(19, 1400, 730)
    f.box(565, 17, 161, 91, 'Breakthrough\nResearch\nProductivity', cls='main', size=17, weight=700)
    f.text(392, 67, 'Proposition B', size=16); f.box(320, 82, 226, 34, 'External Drivers', size=15, cls='gfill')
    f.text(893, 68, 'Proposition A', size=16); f.box(746, 82, 225, 40, 'Internal Drivers', size=15, cls='gfill')
    f.line([(638, 130), (638, 640)], end=False)
    def lst(x, y, w, h, items):
        f.box(x, y, w, h, '')
        for i, it in enumerate(items):
            f.circle(x + 30, y + 17 + i * 18.5, 2.4, 'bullet'); f.text(x + 46, y + 17 + i * 18.5, it, anchor='start', size=12.5)
    # left side
    for (by, t, lab, items, ly, lh) in [(162, 'Human Capital\nInvestments (HCI)', 'Proposition B1', ['Education and Experience', 'Support', 'Cross-pollination', 'HCI diversity'], 128, 97),
                                       (290, 'Work Climate', 'Proposition B2', ['Freedom', 'Incentive', 'Collaboration', 'Managerial Support'], 290, 96),
                                       (451, 'Financial Resources', 'Proposition B3', ['Financial Freedom', 'Reduce Bureaucracy', 'Diverse Source of Funds'], 449, 81)]:
        f.box(395, by, 170, 64, t, size=15); f.text(468, by + 80, lab, size=14)
        lst(62, ly, 256, lh, items); f.line([(394, by + 32), (321, by + 32)])
        if by != 162: f.line([(638, by + 32), (568, by + 32)])
    f.line([(569, 194), (721, 194)], start=True)
    for (by, bh, t, lab, items, ly, lh) in [(162, 64, 'Personality', 'Proposition A1', ['Humility', 'Enthusiasm', 'Openness', 'Conscientiousness', 'Extraversion'], 162, 111),
                                           (305, 82, 'Motivational\nValues', 'Proposition A2', ['Intrinsic Motivation', 'Satisfaction', 'Resilience', 'Worldview', 'Extrinsic Motivation'], 307, 127),
                                           (485, 63, 'Innate Ability', 'Proposition A3', ['Intelligence', 'Track Record', 'Perceptiveness'], 467, 79),
                                           (605, 70, 'Technological\nPropensity', 'Proposition A4', ['Open Orientation', 'Crowdsourcing', 'Crowdfunding', 'Technological Use', 'Management/acceleration', 'Journal Publication Perception'], 577, 144)]:
        f.box(725, by, 170, bh, t, size=15); f.text(800, by + bh + 16, lab, size=14)
        lst(982, ly, 300 if by != 605 else 405, lh, items); f.line([(896, by + bh / 2), (979, by + bh / 2)])
        if by != 162: f.line([(638, by + bh / 2), (722, by + bh / 2)])
    return f


# ---------------------------------------------------------------- Figure 34
def fig34():
    f = Fig(34, 1142, 400)
    f.box(10, 95, 150, 63, 'Knowledge\ninputs', size=16); f.box(212, 95, 118, 63, 'Financial\ninputs', size=16)
    f.box(96, 238, 140, 80, 'Research\nInputs', size=16); f.box(512, 30, 150, 48, 'Management', size=16)
    f.box(502, 223, 181, 79, 'THE RESEARCH\nPROCESS', size=16, cls='main', weight=700)
    f.box(876, 223, 159, 64, 'Research\nOutcomes', size=16); f.box(874, 303, 159, 63, 'Journal\nPublications', size=16)
    f.line([(75, 158), (135, 234)]); f.line([(213, 158), (205, 234)]); f.line([(237, 254), (498, 254)]); f.line([(588, 79), (588, 219)]); f.line([(684, 254), (872, 254)])
    return f


# ---------------------------------------------------------------- Figure 35
def fig35():
    f = Fig(35, 1400, 925)
    panels = [(27, 19, 'Literature', [('u', 'Typology of Innovative Performance Facilitators (King &\nAnderson, 2002)'), ('', ''), ('n', '1.  Personality'), ('n', '2.  Motivation'), ('n', '3.  Job characteristics'), ('n', '4.  Cognitive ability')]),
              (731, 17, 'Qualitative Analysis', [('u', 'Drivers of BRP'), ('', ''), ('n', '1.  Internal Drivers'), ('m', 'a.  Personality'), ('m', 'b.  Motivation'), ('m', 'c.  Innate Ability'), ('m', 'd.  Technological propensity'), ('', ''),
                                                 ('n', '2.  External Drivers'), ('m', 'a.  Work climate'), ('m', 'b.  Human Capital Investments (HCI)'), ('m', 'c.  Resource Availability')]),
              (25, 479, 'Quantitative Analysis 1 (AR Sample)', [('u', 'Determinants of academic productivity (Productivity)'), ('', ''), ('n', '1.  Technological propensity'), ('n', '2.  Human Capital Investments'), ('', ''),
                                                                ('u', 'Individual differentiators'), ('', ''), ('n', '1.  Personality'), ('n', '2.  Motivational values'), ('n', '3.  Work climate perceptions'), ('n', '4.  Human Capital Investments')]),
              (729, 481, 'Quantitative Analysis 2 (CW Sample)', [('u', 'Determinants of crowd-worker productivity (CWP)'), ('', ''), ('n', '1.  Technological propensity'), ('n', '2.  Human Capital Investments'), ('', ''),
                                                                 ('u', 'Individual differentiators'), ('', ''), ('n', '1.  Personality'), ('n', '2.  Motivational values'), ('n', '3.  Work climate perceptions'), ('n', '4.  Human Capital Investments')])]
    for x, y, title, rows in panels:
        f.box(x, y, 645, 420, '')
        f.text(x + 16, y + 22, title, anchor='start', size=21, weight=700, cls='gold-t')
        yy = y + 64
        for k, t in rows:
            if not t: yy += 14; continue
            lines = t.split('\n')
            ind = {'u': 16, 'n': 50, 'm': 130}[k]
            f.text(x + ind, yy + (len(lines) - 1) * 13, t, anchor='start', size=19 if k != 'u' else 19, cls='u' if k == 'u' else '')
            yy += 28 * len(lines)
    return f


ALL = {1: fig1, 2: fig2, 3: fig3, 4: fig4, 5: fig5, 6: fig6, 7: fig7, 8: fig8, 9: fig9, 10: fig10, 11: fig11, 12: fig12, 13: fig13, 14: fig14,
       15: fig15, 16: fig16, 17: fig17, 18: fig18, 19: fig19, 34: fig34, 35: fig35}


# ---------------------------------------------------------------- Figures 20–33: moderation plots
MOD = {20: ('TP', 'Women', 'Men', (0, 6, 1)), 21: ('TP', 'Not CLM', 'CLM', (-1, 5, 1)), 22: ('TP', 'Not Sciences', 'Sciences', (-1, 5, 1)),
       23: ('TP', 'Not Humanities', 'Humanities', (-1, 5, 1)), 24: ('TP', 'Health', 'Not Health', (-1, 5, 1)), 25: ('HCI', 'Women', 'Men', (0, 6, 1)),
       26: ('HCI', 'Not CLM', 'CLM', (0, 2.5, .5)), 27: ('HCI', 'Not Sciences', 'Sciences', (0, 2.5, .5)), 28: ('HCI', 'Not Humanities', 'Humanities', (0, 2.5, .5)),
       29: ('HCI', 'Health', 'Not Health', (0, 3, .5)), 30: ('TP', 'Women', 'Men', (0, 18000, 2000)), 31: ('TP', 'Non-STEM', 'STEM', (0, 16000, 2000)),
       32: ('HCI', 'Women', 'Men', (0, 16000, 2000)), 33: ('HCI', 'Non-STEM', 'STEM', (0, 14000, 2000))}

def modplot(n):
    vals = json.load(open(f'{HERE}/modvals.json'))[str(n)]
    xv, s1, s2, (lo, hi, step) = MOD[n]
    xlab = 'Technological Propensity' if xv == 'TP' else 'HCI'
    f = Fig(n, 760, 420)
    L, R, T, B = 92, 560, 24, 352
    Y = lambda v: B - (v - lo) / (hi - lo) * (B - T)
    X = [L + (R - L) * .25, L + (R - L) * .75]
    big = hi >= 1000
    fmt = (lambda v: f'{v:,.0f}') if big else (lambda v: f'{v:.1f}' if step < 1 else f'{v:.0f}')
    fmtp = (lambda v: f'{round(v, -1):,.0f}') if big else (lambda v: f'{v:.2f}')
    v = lo
    while v <= hi + 1e-9:
        y = Y(v)
        f.raw(f'<line class="fg-grid{" zero" if abs(v) < 1e-9 and lo < 0 else ""}" x1="{L}" x2="{R}" y1="{y:.1f}" y2="{y:.1f}"/>')
        f.text(L - 12, y, fmt(v), anchor='end', size=13, cls='muted')
        v = round(v + step, 6)
    f.raw(f'<line class="fg-axis" x1="{L}" x2="{L}" y1="{T}" y2="{B}"/><line class="fg-axis" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    for i, t in enumerate([f'Low {xlab}', f'High {xlab}']):
        f.text(X[i], B + 26, t, size=14)
    f.text(24, (T + B) / 2, 'Productivity', rot=-90, size=14, weight=600)
    for k, (key, name) in enumerate([('solid', s1), ('dashed', s2)]):
        a, b = vals[key]
        cls = 'ser s' + str(k)
        f.raw(f'<g class="{cls}" data-s="{k}">')
        f.raw(f'<line class="fg-sl" x1="{X[0]}" y1="{Y(a):.1f}" x2="{X[1]}" y2="{Y(b):.1f}"/>')
        for x, val in ((X[0], a), (X[1], b)):
            shape = (f'<circle class="fg-pt" cx="{x}" cy="{Y(val):.1f}" r="6"/>' if k == 0 else
                     f'<rect class="fg-pt" x="{x - 5.5}" y="{Y(val) - 5.5:.1f}" width="11" height="11"/>')
            f.raw(f'<g class="pt">{shape}<title>{name}, {"low" if x == X[0] else "high"} {xlab}: {fmtp(val)}</title>'
                  f'<text class="fg-t fg-val" x="{x + 12}" y="{Y(val) + (18 if k else -10):.1f}" font-size="12.5">{fmtp(val)}</text></g>')
        f.raw('</g>')
        # legend
        ly = 150 + k * 46
        f.raw(f'<g class="fg-leg" data-s="{k}" tabindex="0" role="button" aria-label="Show or hide {name}">'
              f'<rect class="fg-legbox" x="590" y="{ly - 18}" width="160" height="36" rx="7"/>'
              f'<line class="fg-sl s{k}" x1="604" x2="640" y1="{ly}" y2="{ly}"/>')
        f.raw(f'<circle class="fg-pt s{k}" cx="622" cy="{ly}" r="5"/>' if k == 0 else f'<rect class="fg-pt s{k}" x="617" y="{ly - 5}" width="10" height="10"/>')
        f.text(650, ly, name, anchor='start', size=13.5)
        f.raw('</g>')
    f.text(750, 410, 'Values read from the original 2018 plot', anchor='end', size=11, cls='muted')
    f.interactive_chart = True
    return f

for _n in MOD: ALL[_n] = (lambda n: (lambda: modplot(n)))(_n)


# ================================================================ cleaned-up versions (v2)
import math

def fig1v2():
    """Same hypotheses as the original Figure 1, laid out so lines don't tangle:
    technological propensity left, the three mediators in a middle column, productivity right,
    the two main relationships (A1, B1) arc around the middle column."""
    f = Fig(1, 1200, 700)
    nodes = {'tp': (150, 300, 'Technological\nPropensity', 'main'), 'hci': (150, 520, 'Human Capital\nInvestments (HCI)', ''),
             'mv': (590, 230, 'Motivational\nValues', ''), 'pe': (590, 360, 'Personality', ''), 'wc': (590, 490, 'Work Climate\nPerceptions', ''),
             'pr': (1010, 360, 'Productivity', 'main'), 'ge': (1010, 120, 'Gender', 'mod'), 'fs': (1010, 610, 'Field of Study', 'mod')}
    W, H = 190, 62
    edge = lambda a, tx, ty: _anchor(nodes[a][:2], tx, ty, W, H)
    def path(a, b, via=None, cls='', label=None, lpos=.5, start=False, end=True):
        (ax, ay), (bx, by) = nodes[a][:2], nodes[b][:2]
        p = edge(a, *(via or (bx, by))); q = edge(b, *(via or (ax, ay)))
        if via:
            f.line([p, via, q], cls=cls, curve=True, start=start, end=end)
            t = lpos; mx = (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * via[0] + t * t * q[0]; my = (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * via[1] + t * t * q[1]
        else:
            f.line([p, q], cls=cls, start=start, end=end); mx, my = p[0] + (q[0] - p[0]) * lpos, p[1] + (q[1] - p[1]) * lpos
        if label: _chip(f, mx, my, label, gold='gold' in cls)
        return mx, my
    a1 = path('tp', 'pr', via=(590, 70), label='H_{A1}', start=True)
    b1 = path('hci', 'pr', via=(590, 680), label='H_{B1}', start=True)
    path('tp', 'hci', label='H_{A5}', start=True)
    for m, la in (('mv', 'H_{A3}'), ('pe', 'H_{A2}'), ('wc', 'H_{A4}')):
        path('tp', m, label=la, lpos=.55, start=True)
    for m, la in (('mv', 'H_{A7} · H_{B3}'), ('pe', 'H_{A6} · H_{B2}'), ('wc', 'H_{A8} · H_{B4}')):
        path(m, 'pr', cls='dash gold', label=la, lpos=.45, start=True)
        path('hci', m, cls='dash gold', end=False)
    # moderation onto the two main relationships
    for mod, tgt, la in (('ge', a1, 'H_{C1}'), ('fs', a1, 'H_{C2}'), ('ge', b1, 'H_{C3}'), ('fs', b1, 'H_{C4}')):
        (mx, my) = nodes[mod][:2]; p = _anchor((mx, my), tgt[0], tgt[1], 160, 44)
        f.line([p, (tgt[0] + (p[0] - tgt[0]) * .06, tgt[1] + (p[1] - tgt[1]) * .06)], cls='dot')
        _chip(f, p[0] + (tgt[0] - p[0]) * .16, p[1] + (tgt[1] - p[1]) * .16, la)
    for k, (x, y, t, c) in nodes.items():
        w, h = (160, 44) if c == 'mod' else (W, H)
        f.box(x - w / 2, y - h / 2, w, h, t, cls=c if c != 'mod' else 'dotb', size=15, rx=10, weight=600 if c == 'main' else None)
    # key
    ky = 670
    for i, (cls, lab) in enumerate((('', 'Association'), ('dash gold', 'Mediation'), ('dot', 'Moderation'))):
        x = 40 + i * 200
        f.line([(x, ky), (x + 60, ky)], cls=cls, start=cls != 'dot', end=True); f.text(x + 72, ky, lab, anchor='start', size=13, cls='muted')
    return f

def _anchor(c, tx, ty, w, h):
    x, y = c; dx, dy = tx - x, ty - y
    s = min((w / 2 + 5) / abs(dx or 1e-6), (h / 2 + 5) / abs(dy or 1e-6))
    return (x + dx * s, y + dy * s)

def _chip(f, x, y, label, gold=False):
    plain = label.replace('_{', '').replace('}', '')
    w = len(plain) * 7.6 + 14
    f.raw(f'<rect class="fg-chip{" g" if gold else ""}" x="{x - w / 2:.1f}" y="{y - 11:.1f}" width="{w:.1f}" height="22" rx="11"/>')
    f.text(x, y, label, size=12.5, weight=600, cls='gold-t' if gold else '')


def circle_network(n, img, ext_group=None, convergent=None, directed=False):
    """Sub-themes arranged on a ring, grouped by main theme; the cross-links run as curves through the middle.
    Same nodes and links as the original figure, without the tangle."""
    edges = json.load(open(f'{HERE}/e{img}.json'))
    groups = {}
    for e in edges:
        if e['k'] == 'solid': groups.setdefault(e['a'], []).append(e['b'])
    if ext_group:
        ext = sorted({e['b'] for e in edges if e['k'] == 'dotted' and e['b'] not in sum(groups.values(), [])}, key=lambda t: t)
        groups[ext_group] = ext
    order = [s for g in groups.values() for s in g]
    N = len(order) + len(groups)          # a gap slot between groups
    cx, cy, R = 650, 560, 290
    f = Fig(n, 1300, 1120, interactive=True)
    pos, ang = {}, {}
    i = 0
    arcs = []
    for g, subs in groups.items():
        a0 = i
        for s in subs:
            a = -math.pi / 2 + 2 * math.pi * (i + .5) / N
            pos[s] = (cx + R * math.cos(a), cy + R * math.sin(a)); ang[s] = a; i += 1
        arcs.append((g, a0, i)); i += 1
    # theme arcs + labels
    for g, a0, a1 in arcs:
        t0 = -math.pi / 2 + 2 * math.pi * (a0 + .1) / N; t1 = -math.pi / 2 + 2 * math.pi * (a1 - .1) / N
        r = R - 26
        large = 1 if (t1 - t0) > math.pi else 0
        f.raw(f'<path class="fg-arc{" ext" if g == ext_group else ""}" data-g="{g}" d="M{cx + r * math.cos(t0):.1f} {cy + r * math.sin(t0):.1f} A{r} {r} 0 {large} 1 {cx + r * math.cos(t1):.1f} {cy + r * math.sin(t1):.1f}"/>')
        tm = (t0 + t1) / 2; lr = R - 64
        lab = g.replace(' ', '\n', 1) if len(g) > 14 else g
        f.add(f'<g class="fg-node main" data-n="{g}" tabindex="0">')
        f.text(cx + lr * math.cos(tm), cy + lr * math.sin(tm), lab, size=15, weight=700, cls=('gold-t' if g != ext_group else '') + ' halo')
        f.add('</g>')
    # links (curved through the middle)
    for e in edges:
        if e['k'] != 'dotted': continue
        (x1, y1), (x2, y2) = pos[e['a']], pos[e['b']]
        k = .1
        c1 = (cx + (x1 - cx) * k, cy + (y1 - cy) * k); c2 = (cx + (x2 - cx) * k, cy + (y2 - cy) * k)
        d = f'M{x1:.1f} {y1:.1f} C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {x2:.1f} {y2:.1f}'
        mk = f' marker-end="url(#f{n}-n)"' if directed else ''
        f.add(f'<path class="fg-ln link" d="{d}" data-a="{e["a"]}" data-b="{e["b"]}"{mk}/>')
    # group membership as invisible links so hovering a theme lights its sub-themes
    for g, subs in groups.items():
        for s in subs: f.add(f'<path class="fg-ln member" d="M0 0" data-a="{g}" data-b="{s}"/>')
    # nodes + labels outside the ring
    SHORT = {'Resource Availability': 'resources', 'HCI': 'HCI', 'Work Climate': 'work climate'}
    for s, (x, y) in pos.items():
        a = ang[s]; right = math.cos(a) >= 0
        lx, ly = cx + (R + 16) * math.cos(a), cy + (R + 16) * math.sin(a)
        conv = convergent and s in convergent
        f.add(f'<g class="fg-node{" conv" if conv else ""}" data-n="{s}" tabindex="0">')
        f.raw(f'<circle class="fg-dot" cx="{x:.1f}" cy="{y:.1f}" r="{7 if not conv else 8}"/>')
        name = s
        for full, short in SHORT.items():
            name = name.replace(f' ({full})', f' · {short}')
        deg = math.degrees(a) + (0 if right else 180)
        f.text(lx, ly, name, anchor='start' if right else 'end', size=14, rot=round(deg, 1))
        f.add('</g>')
    return f

def fig15v2(): return circle_network(15, 18)
def fig16v2(): return circle_network(16, 19)
def fig17v2():
    conv = {'Open Orientation', 'Education and Experience (HCI)', 'Collaboration (Work Climate)', 'Cross Pollination (HCI)', 'Incentive (Work Climate)'}
    f = circle_network(17, 22, ext_group='External drivers', convergent=conv, directed=True)
    f.raw('<g class="fg-legend"><circle class="fg-dot conv-k" cx="40" cy="1095" r="8"/>')
    f.text(56, 1095, 'Inside the convergent area of the original figure', anchor='start', size=13, cls='muted')
    f.raw('</g>')
    return f

ALL.update({1: fig1v2, 15: fig15v2, 16: fig16v2, 17: fig17v2})
