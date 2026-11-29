#!/usr/bin/env python3
"""A Room with a View (Gutenberg #2641) -> books/a-room-with-a-view/src/. usage: prepare.py 2641.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
b = [l for l in load(sys.argv[1]).split('\n')]
p1 = next(i for i, l in enumerate(b) if l == 'PART ONE')
b = b[p1:]
raw = by_heads(b, r'^(Chapter [IVXL]+|PART (?:ONE|TWO))$', lambda m: m.group(1).title() if m.group(1).startswith('PART') else m.group(1))
secs = []
for t, x in peel([s for s in raw]):
    secs.append((t, x, t.startswith('Part ')))
front = """# Note on the Text {.unnumbered}

*A Room with a View* by E. M. Forster.

This edition is set from Project Gutenberg eBook #2641: Part One (Chapters I to VII, set in Florence) and Part Two (Chapters VIII to XX, set in Surrey and Italy). Each chapter keeps the title the source gives it, shown after the chapter number. The source's cover illustration marker, title page and contents list are not part of the text and are not included. Verse quoted in the text is set as verse. The work is in the public domain.
"""
write_book('a-room-with-a-view', secs, front, load(sys.argv[1]).split('\n'), indent='auto')
