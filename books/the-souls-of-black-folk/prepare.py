#!/usr/bin/env python3
"""The Souls of Black Folk (Gutenberg #408) -> books/the-souls-of-black-folk/src/. usage: prepare.py 408.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
b = [l for l in load(sys.argv[1]).split('\n') if l.strip() != '[Illustration]']
to = next(i for i, l in enumerate(b) if l == 'To')
fore = next(i for i, l in enumerate(b) if l == 'The Forethought' and i > to)
after = max(i for i, l in enumerate(b) if l == 'The Afterthought')
ch = peel(by_heads(b[fore:after], r'^([IVX]+)\.$', lambda m: m.group(1) + '.'), sep=' ')
first = next(i for i, l in enumerate(b) if l == 'I.' and i > fore)
secs = [('Dedication', b[to:fore], True), ('The Forethought', b[fore + 1:first], True)] + [(t, x, False) for t, x in ch] + [('The Afterthought', b[after + 1:], True)]
front = """# Note on the Text {.unnumbered}

*The Souls of Black Folk* by W. E. B. Du Bois.

This edition is set from Project Gutenberg eBook #408: the dedication, "The Forethought", fourteen chapters, and "The Afterthought". Each chapter opens, as in the book, with a verse epigraph; those are set as verse. In the printed book each chapter's epigraph also has a bar of music from a Sorrow Song. The Gutenberg text file carries these only as picture placeholders, which are not part of the text and are not included, so the musical notation is missing from this edition. Lyrics quoted inside the running text are set as the source sets them, run on within the paragraph. The title page and contents list in the source are not included. The work is in the public domain.
"""
INDENT_OVERRIDE.update({'Dedication': 'verse'})
write_book('the-souls-of-black-folk', secs, front, b, indent='auto')
