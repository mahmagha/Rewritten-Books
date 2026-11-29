#!/usr/bin/env python3
"""The Great Gatsby (Gutenberg #64317) -> books/the-great-gatsby/src/. usage: prepare.py 64317.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
b = load(sys.argv[1]).split('\n')
ded = next(i for i, l in enumerate(b) if l.strip() == 'Once again')
epi = next(i for i, l in enumerate(b) if l.startswith('  Then wear the gold hat'))
c1 = next(i for i, l in enumerate(b) if re.match(r'^ {20,}I$', l))
ch = by_heads(b, r'^ {20,}([IVX]+)$', lambda m: 'Chapter ' + m.group(1))
secs = [('Dedication', b[ded:epi], True), ('Epigraph', b[epi:c1], True)] + [(t, x, False) for t, x in ch]
front = """# Note on the Text {.unnumbered}

*The Great Gatsby* by F. Scott Fitzgerald.

This edition is set from Project Gutenberg eBook #64317, the 1925 novel, which entered the US public domain in 2021. The text has the dedication to Zelda, the epigraph from Thomas Parke d'Invilliers, and nine chapters numbered in Roman numerals; the source gives the chapters no titles, and they are headed Chapter I to Chapter IX here. The source's rows of hyphens inside chapters mark breaks in the story; they are set as scene breaks. The title page and contents list are not part of the text and are not included. This ebook is public domain in the United States; readers elsewhere should check their local copyright term.
"""
INDENT_OVERRIDE.update({'Epigraph': 'verse', 'Dedication': 'verse'})
write_book('the-great-gatsby', secs, front, b, indent='auto')
