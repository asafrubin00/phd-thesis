"""Find which boxes are joined by lines in a scanned diagram.
For every pair of boxes, test straight segments between points on their borders
and score how much of the segment is ink. Solid and dotted lines both score high;
empty space scores ~0. Prints candidate edges with their style (solid/dotted)."""
import cv2, sys, json, numpy as np, itertools
im = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
boxes = json.load(open(sys.argv[2]))
ink = (im < 150).astype(np.uint8)
# blank the boxes themselves (borders and text) so lines are what's left
mask = ink.copy()
for b in boxes:
    if b.get('ellipse'): continue
    x, y, w, h = b['x'], b['y'], b['w'], b['h']
    mask[max(0, y - 3):y + h + 4, max(0, x - 3):x + w + 4] = 0
dil = cv2.dilate(mask, np.ones((3, 3), np.uint8))   # tolerate 1px misalignment

def border_pts(b, n=10):
    x, y, w, h = b['x'], b['y'], b['w'], b['h']
    pts = []
    for i in range(n + 1):
        t = i / n
        pts += [(x + w * t, y - 6), (x + w * t, y + h + 6), (x - 6, y + h * t), (x + w + 6, y + h * t)]
    return pts

def score(p, q):
    L = int(np.hypot(q[0] - p[0], q[1] - p[1]))
    if L < 15: return 0, 0
    xs = np.linspace(p[0], q[0], L).astype(int); ys = np.linspace(p[1], q[1], L).astype(int)
    ok = (xs >= 0) & (ys >= 0) & (xs < im.shape[1]) & (ys < im.shape[0])
    xs, ys = xs[ok], ys[ok]
    # ignore stretches that cross other boxes (blanked)
    v = dil[ys, xs]
    raw = mask[ys, xs]
    return v.mean(), raw.mean()

res = []
for (i, a), (j, b) in itertools.combinations(enumerate(boxes), 2):
    best = (0, 0, None)
    for p in border_pts(a):
        for q in border_pts(b):
            s, r = score(p, q)
            if s > best[0]: best = (s, r, (p, q))
    if best[0] > 0.80:
        res.append((best[0], best[1], a['t'], b['t'], best[2]))
for s, r, a, b, pq in sorted(res, key=lambda z: -z[0]):
    style = 'solid' if r > 0.85 else 'dotted'
    print(f'{s:.2f} {r:.2f} {style:6s} {a} <-> {b}')
