"""Find the labelled boxes in a scanned diagram: rectangle contours + OCR of their text."""
import cv2, sys, json, subprocess, numpy as np
from PIL import Image
path = sys.argv[1]
im = cv2.imread(path); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
_, b = cv2.threshold(g, 180, 255, cv2.THRESH_BINARY_INV)
cs, hier = cv2.findContours(b, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
out = []
for c in cs:
    x, y, w, h = cv2.boundingRect(c)
    if w < 40 or h < 18 or w > im.shape[1] * 0.9: continue
    approx = cv2.approxPolyDP(c, 0.02 * cv2.arcLength(c, True), True)
    if len(approx) != 4: continue
    area = cv2.contourArea(c)
    if area < 0.8 * w * h: continue
    crop = Image.fromarray(cv2.cvtColor(im[y+3:y+h-3, x+3:x+w-3], cv2.COLOR_BGR2RGB)).resize(((w-6)*3, (h-6)*3))
    crop.save('/tmp/ocr.png')
    t = subprocess.run(['tesseract', '/tmp/ocr.png', '-', '--psm', '6'], capture_output=True, text=True).stdout.strip().replace('\n', ' ')
    out.append({'x': x, 'y': y, 'w': w, 'h': h, 't': t})
# drop boxes nested in other boxes (keep outermost) and duplicates
out.sort(key=lambda r: (r['y'], r['x']))
keep = []
for r in out:
    if any(abs(r['x']-k['x']) < 6 and abs(r['y']-k['y']) < 6 for k in keep): continue
    keep.append(r)
json.dump(keep, open(sys.argv[2], 'w'), indent=0)
for r in keep: print(r['x'], r['y'], r['w'], r['h'], '|', r['t'])
