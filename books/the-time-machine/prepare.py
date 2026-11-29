#!/usr/bin/env python3
"""The Time Machine (Gutenberg #35) -> books/the-time-machine/src/. usage: prepare.py 35.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
full = load(sys.argv[1]).split('\n')
b = [l[1:] if l.startswith(' ') else l for l in full]      # headings are set one space in; text is flush left
i0 = next(i for i, l in enumerate(b) if l == 'I.')
b = b[i0:]
raw = by_heads(b, r'^(?:([IVX]+)\.|(Epilogue))$', lambda m: (m.group(1) + '.') if m.group(1) else 'Epilogue')
secs = []
for t, x in raw:
    k = next(i for i, l in enumerate(x) if l.strip())
    title = x[k].strip() if t != 'Epilogue' else None
    if title: secs.append((t + ' ' + title, x[k + 1:], False))
    else: secs.append((t, x, True))
front = """# Note on the Text {.unnumbered}

*The Time Machine: An Invention* by H. G. Wells.

This edition is set from Project Gutenberg eBook #35: sixteen numbered sections, each with its title, and the Epilogue. The source numbers the sections with Roman numerals and no word "Chapter", and they are headed that way here. The title page and contents list are not part of the text and are not included. The work is in the public domain.
"""
write_book('the-time-machine', secs, front, full, indent='auto')
