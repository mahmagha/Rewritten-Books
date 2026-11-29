#!/usr/bin/env python3
"""Dracula (Gutenberg #345) -> books/dracula/src/. usage: prepare.py 345.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
b = load(sys.argv[1]).split('\n')
find = lambda s, start=0: next(i for i in range(start, len(b)) if b[i].strip() == s)
the_end = find('THE END')
pre0 = next(i for i, l in enumerate(b) if l.startswith('How these papers have been placed'))
dr = find('DRACULA', 80)
secs = [('Prefatory Note', b[pre0:dr], True)]
ch = by_heads(b, r'^CHAPTER ([IVXL]+)$', lambda m: 'Chapter ' + m.group(1), stop=the_end)
secs += [(t, x, False) for t, x in ch]
# split the closing Note off the last chapter
t, x, _ = secs[-1]
k = next(i for i, l in enumerate(x) if l.strip() == 'NOTE')
secs[-1] = (t, x[:k], False); secs.append(('Note', x[k + 1:], True))
front = """# Note on the Text {.unnumbered}

*Dracula* by Bram Stoker.

This edition is set from Project Gutenberg eBook #1:345, the 1897 text in 27 chapters, preceded by the short prefatory note that opens the book and followed by Jonathan Harker's closing note of seven years later. The source has no title for the opening note; "Prefatory Note" is supplied here. Each chapter's own subtitle (the name of the journal or letter it opens with) is kept as the first line of the chapter. The source's rows of asterisks are set as scene breaks. Letters, telegrams and newspaper cuttings that the source sets in from the margin are set as indented quotations or verse. The title page, publisher's matter, contents list and the advertisement after "The End" are not part of the text and are not included. The work is in the public domain.
""".replace('#1:345', '#345')
write_book('dracula', secs, front, b, indent='auto')
