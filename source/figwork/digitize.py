"""Read the four plotted values off each moderation plot (Figs 20-33).
y scale: OCR of the axis tick labels, fitted linearly. Points: the filled markers (lines removed by morphological opening).
Series: the pair joined by a solid line vs the pair joined by a dashed line."""
import cv2, json, subprocess, numpy as np, re, sys
fm = json.load(open('/tmp/figmap.json'))
out = {}
for n in range(20, 34):
    path = f'images/{fm[str(n)]["imgs"][0]}.png'
    im = cv2.imread(path); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    b = (g < 140).astype(np.uint8)
    # plot frame = largest rectangle-ish contour
    cs, _ = cv2.findContours(b, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    rects = sorted([cv2.boundingRect(c) for c in cs], key=lambda r: -r[2] * r[3])
    tx, oy, ow, oh = rects[0]
    fx = rects[1][0] if abs(rects[1][0] - tx) < 14 else tx
    fy, fh, fw = oy, oh, ow - (fx - tx)   # whole plot height (a zero line can split the inner box in two)
    # y tick labels: find the label rows in the strip left of the frame, pair them with the known axis values
    KNOWN = {20: (0, 6, 1), 21: (-1, 5, 1), 22: (-1, 5, 1), 23: (-1, 5, 1), 24: (-1, 5, 1), 25: (0, 6, 1), 26: (0, 2.5, .5), 27: (0, 2.5, .5), 28: (0, 2.5, .5),
             29: (0, 3, .5), 30: (0, 18000, 2000), 31: (0, 16000, 2000), 32: (0, 16000, 2000), 33: (0, 14000, 2000)}
    lo, hi, step = KNOWN[n]; vals = list(np.arange(hi, lo - step / 2, -step))
    y0 = max(0, fy - 15); strip = (g[y0:fy + fh + 15, tx + 1:fx - 1] < 140).astype(np.uint8)
    rows = strip.sum(axis=1) > 0
    runs = []; i = 0
    while i < len(rows):
        if rows[i]:
            j = i
            while j < len(rows) and rows[j]: j += 1
            if j - i >= 1: runs.append((i + j) / 2 + y0)
            i = j
        else: i += 1
    if len(runs) not in (len(vals), len(vals) - 1): print(n, 'tick rows', len(runs), 'expected', len(vals)); continue
    ticks = list(zip(runs, vals))   # top-down; if the bottom tick hides in the frame edge it is the one missing
    A = np.polyfit([t[0] for t in ticks], [t[1] for t in ticks], 1)
    resid = max(abs(np.polyval(A, y) - v) for y, v in ticks) / step
    # markers inside the frame
    roi = b[fy + 3:fy + fh - 3, fx + 3:fx + fw - 3]
    op = cv2.morphologyEx(roi, cv2.MORPH_OPEN, np.ones((4, 4) if n in (21, 22, 23, 24) else (5, 5), np.uint8))
    k, lab, st, cen = cv2.connectedComponentsWithStats(op)
    pts = [(cen[i][0] + fx + 3, cen[i][1] + fy + 3) for i in range(1, k) if st[i, cv2.CC_STAT_AREA] >= 12]
    pts.sort()
    if len(pts) > 4:   # line crossings on the zero line also survive; markers sit in the two outer columns
        mn, mx = pts[0][0], pts[-1][0]; pts = [p for p in pts if abs(p[0] - mn) < 10 or abs(p[0] - mx) < 10]
    if len(pts) == 3:
        # one marker sits on the zero line: scan the column of the lone marker's side for a second blob
        xs = sorted(p[0] for p in pts); side = xs[0] if abs(xs[1] - xs[0]) > 50 else xs[2]
        col = b[fy + 3:fy + fh - 3, int(side) - 5:int(side) + 6]
        cnt = col.sum(axis=1); rows = np.where(cnt >= 5)[0]
        groups = np.split(rows, np.where(np.diff(rows) > 1)[0] + 1)
        cands = [g_.mean() + fy + 3 for g_ in groups if len(g_) >= 4]
        have = [p[1] for p in pts if abs(p[0] - side) < 10]
        new = [c for c in cands if all(abs(c - h) > 6 for h in have)]
        if new: pts.append((side, new[0])); pts.sort()
    if len(pts) != 4:
        print(n, 'markers found:', len(pts), pts); continue
    left, right = sorted(pts[:2], key=lambda p: p[1]), sorted(pts[2:], key=lambda p: p[1])
    def ink(p, q):
        L = int(np.hypot(q[0] - p[0], q[1] - p[1])); xs = np.linspace(p[0], q[0], L).astype(int); ys = np.linspace(p[1], q[1], L).astype(int)
        seg = (g < 170)[ys, xs][8:-8]; return seg.mean()
    # two possible pairings: (top-top, bottom-bottom) or crossing
    pairs = [((left[0], right[0]), (left[1], right[1])), ((left[0], right[1]), (left[1], right[0]))]
    best = max(pairs, key=lambda pr: ink(*pr[0]) + ink(*pr[1]))
    (a, bb) = best
    sa, sb = ink(*a), ink(*bb)
    solid, dashed = (a, bb) if sa > sb else (bb, a)
    val = lambda p: float(np.polyval(A, p[1]))
    out[n] = {'solid': [round(val(solid[0]), 3), round(val(solid[1]), 3)], 'dashed': [round(val(dashed[0]), 3), round(val(dashed[1]), 3)],
              'fit_err_steps': round(float(resid), 4), 'ink': [round(float(max(sa, sb)), 2), round(float(min(sa, sb)), 2)]}
    print(n, out[n])
json.dump(out, open('figwork/modvals.json', 'w'), indent=1)
