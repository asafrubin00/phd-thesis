"""Check a transcribed edge list against the scanned diagram.
- For each listed edge, snap to the drawn line (best-scoring border points) and report how much ink lies on it.
- Paint every listed edge; whatever line ink is left over (red) is a line I haven't transcribed."""
import cv2, sys, json, numpy as np
img_path, box_path, edge_path, out = sys.argv[1:5]
im = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
boxes = {b['t']: b for b in json.load(open(box_path))}
edges = json.load(open(edge_path))
ink = (im < 170).astype(np.uint8)
mask = ink.copy()
for b in boxes.values():
    if b.get('dotted'): continue
    x, y, w, h = b['x'], b['y'], b['w'], b['h']
    mask[max(0, y - 3):y + h + 4, max(0, x - 3):x + w + 4] = 0
dil = cv2.dilate(mask, np.ones((3, 3), np.uint8))

def border_pts(b, n=14):
    x, y, w, h = b['x'], b['y'], b['w'], b['h']
    pts = []
    for i in range(n + 1):
        t = i / n
        pts += [(x + w * t, y - 6), (x + w * t, y + h + 6), (x - 6, y + h * t), (x + w + 6, y + h * t)]
    return pts
def line(p, q):
    L = max(2, int(np.hypot(q[0] - p[0], q[1] - p[1])))
    xs = np.clip(np.linspace(p[0], q[0], L).astype(int), 0, im.shape[1] - 1); ys = np.clip(np.linspace(p[1], q[1], L).astype(int), 0, im.shape[0] - 1)
    return xs, ys
cover = np.zeros_like(mask)
result = []
for e in edges:
    a, b = boxes[e['a']], boxes[e['b']]
    best = (-1, None)
    for p in border_pts(a):
        for q in border_pts(b):
            xs, ys = line(p, q)
            s = dil[ys, xs].mean()
            if s > best[0]: best = (s, (p, q))
    s, (p, q) = best
    cv2.line(cover, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), 1, 9)
    e['p'] = [round(p[0]), round(p[1])]; e['q'] = [round(q[0]), round(q[1])]; e['score'] = round(float(s), 2)
    result.append(e)
    flag = '' if s > 0.85 else '   <-- CHECK'
    print(f"{s:.2f} {e['a']} -> {e['b']} ({e.get('k', '')}){flag}")
resid = mask & (1 - cover)
# remove specks (text remnants, arrowheads) – keep long-ish runs
n, lab, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(resid, np.ones((5, 5), np.uint8)))
big = np.zeros_like(resid)
for i in range(1, n):
    if stats[i, cv2.CC_STAT_WIDTH] + stats[i, cv2.CC_STAT_HEIGHT] > 40: big[lab == i] = 1
vis = cv2.cvtColor((255 - (255 - im) * 0.35).astype(np.uint8), cv2.COLOR_GRAY2BGR)
vis[(cover > 0) & (mask > 0)] = (60, 170, 60)
vis[(big > 0) & (resid > 0)] = (0, 0, 255)
cv2.imwrite(out, vis)
json.dump(result, open(edge_path.replace('.json', '.snapped.json'), 'w'))
print('uncovered line pixels:', int(((big > 0) & (resid > 0)).sum()))
