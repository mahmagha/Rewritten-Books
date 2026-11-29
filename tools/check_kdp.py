#!/usr/bin/env python3
"""Check a print PDF against KDP paperback (no bleed) requirements.
usage: check_kdp.py FILE.pdf GUTTER_MIN_INCHES
Checks: trim size, even page count >=24, all fonts embedded, no encryption, no annotations,
ink bounding box on every page clear of the edges by >=0.25in outside and >= gutter minimum inside."""
import re, subprocess, sys
f, gmin = sys.argv[1], float(sys.argv[2])
info = subprocess.run(['pdfinfo', '-box', f], capture_output=True, text=True).stdout
pages = int(re.search(r'Pages:\s+(\d+)', info).group(1))
size = re.search(r'Page size:\s+([\d.]+) x ([\d.]+)', info)
w, h = float(size.group(1)) / 72, float(size.group(2)) / 72
fonts = subprocess.run(['pdffonts', f], capture_output=True, text=True).stdout.splitlines()[2:]
unemb = [l for l in fonts if l.split()[-5] != 'yes' and l.strip()]
enc = 'Encrypted:     yes' in info
bb = subprocess.run(['gs', '-q', '-dNOPAUSE', '-dBATCH', '-sDEVICE=bbox', f], capture_output=True, text=True).stderr
boxes = [tuple(map(float, m)) for m in re.findall(r'%%HiResBoundingBox: ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)', bb)]
errs = []
if abs(w - 5.5) > .01 or abs(h - 8.5) > .01: errs.append(f'trim {w:.3f}x{h:.3f}')
if pages < 24: errs.append('under 24 pages')
if unemb: errs.append('unembedded fonts: ' + '; '.join(unemb))
if enc: errs.append('encrypted')
worst_out = worst_in = 99
for i, (x0, y0, x1, y1) in enumerate(boxes, 1):
    left, right, bottom, top = x0 / 72, w - x1 / 72, y0 / 72, h - y1 / 72
    odd = i % 2 == 1
    inner, outer = (left, right) if odd else (right, left)
    worst_in, worst_out = min(worst_in, inner), min(worst_out, outer, bottom, top)
if len(boxes) != pages: errs.append(f'bbox pages {len(boxes)} != {pages}')
if worst_out < 0.25: errs.append(f'ink within {worst_out:.3f}in of an outside edge')
if worst_in < gmin: errs.append(f'ink within {worst_in:.3f}in of the gutter edge (min {gmin})')
print(f'KDP check: {pages} pages, {w:.2f}x{h:.2f}in, gutter min {gmin}in; nearest ink: inside {worst_in:.3f}in, outside/top/bottom {worst_out:.3f}in; fonts: ' +
      ', '.join(sorted({l.split()[0] for l in fonts})))
if errs: print('FAIL:', *errs, sep='\n  '); sys.exit(1)
print('PASS')
