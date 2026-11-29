#!/usr/bin/env python3
"""Typesetting measurements for a built PDF: characters per line, hyphen runs, bad boxes.
usage: check_typo.py FILE.pdf FILE.log"""
import re, subprocess, sys, statistics as st
pdf, log = sys.argv[1:3]
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout
pages = txt.split('\f')
lens, worst_run, run, run_at = [], 0, 0, ''
for pi, pg in enumerate(pages, 1):
    lines = [l.strip() for l in pg.split('\n') if l.strip()]
    body = lines[1:-1] if len(lines) > 3 else []            # drop running head and folio
    prev = ''
    for l in body:
        if prev and len(prev) > 40:
            lens.append(len(prev))                            # full (non-final) lines only
        if l.endswith('-') and not l.endswith('--') and len(l) > 30:
            run += 1
            if run > worst_run: worst_run, run_at = run, f'page {pi}'
        else: run = 0
        prev = l
L = open(log, errors='ignore').read()
over = len(re.findall(r'Overfull \\hbox', L)); under = len(re.findall(r'Underfull \\hbox \(badness (\d+)', L))
worst_bad = max([int(x) for x in re.findall(r'Underfull \\hbox \(badness (\d+)', L)] or [0])
pts = [float(x) for x in re.findall(r'Overfull \\hbox \(([\d.]+)pt too wide', L)]
lens.sort()
print(f'Typography: chars/line (full lines) median {st.median(lens):.0f}, mean {st.mean(lens):.1f}, 10th-90th pct {lens[len(lens)//10]}-{lens[len(lens)*9//10]}; '
      f'longest run of hyphenated line ends: {worst_run} ({run_at or "-"}); overfull boxes {over} (worst {max(pts or [0]):.1f}pt); underfull boxes (badness>1500) {under} (worst {worst_bad})')
