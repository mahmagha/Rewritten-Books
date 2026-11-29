#!/usr/bin/env python3
"""The Picture of Dorian Gray (Gutenberg #174) -> books/the-picture-of-dorian-gray/src/. usage: prepare.py 174.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
b = load(sys.argv[1]).split('\n')
end = max(i for i, l in enumerate(b) if l.strip() == 'THE END')
pre = next(i for i, l in enumerate(b) if l.strip() == 'THE PREFACE' and i > 30)
ch = by_heads(b, r'^CHAPTER ([IVXL]+)\.$', lambda m: 'Chapter ' + m.group(1), stop=end)
secs = [('The Preface', b[pre + 1:b.index('CHAPTER I.', pre)], True)] + [(t, x, False) for t, x in ch]
front = """# Note on the Text {.unnumbered}

*The Picture of Dorian Gray* by Oscar Wilde.

This edition is set from Project Gutenberg eBook #174, which gives the book version in twenty chapters, preceded by Wilde's preface. The title page, contents list and the words "The End" in the source are not part of the text and are not included. French and Latin verse in the source is set as verse. The work is in the public domain.
"""
write_book('the-picture-of-dorian-gray', secs, front, b, indent='auto')
