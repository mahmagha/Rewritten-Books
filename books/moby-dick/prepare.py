#!/usr/bin/env python3
"""Moby-Dick (Gutenberg #2701) -> books/moby-dick/src/. usage: prepare.py 2701.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
b = load(sys.argv[1]).split('\n')
et = next(i for i, l in enumerate(b) if l == '  ETYMOLOGY.')
ex = next(i for i, l in enumerate(b) if l == '  EXTRACTS. (Supplied by a Sub-Sub-Librarian).')
c1 = next(i for i, l in enumerate(b) if i > ex and l == 'CHAPTER 1. Loomings.')
epi = max(i for i, l in enumerate(b) if l == 'Epilogue')
secs = [('Etymology', b[et + 1:ex], True), ('Extracts', b[ex + 1:c1], True)]
heads = [i for i in range(c1, epi) if re.match(r'^CHAPTER \d+\. ', b[i])]
for n, i in enumerate(heads):
    j = heads[n + 1] if n + 1 < len(heads) else epi
    t = b[i]; k = i + 1
    while b[k].strip() != '':           # wrapped title line(s)
        t += ' ' + b[k].strip(); k += 1
    t = 'Chapter' + t[len('CHAPTER'):]
    secs.append((t, b[k:j], False))
secs.append(('Epilogue', b[epi + 1:], False))
front = """# Note on the Text {.unnumbered}

*Moby-Dick; or, The Whale* by Herman Melville.

This edition is set from Project Gutenberg eBook #2701, which carries the text of the 1851 edition: Etymology, Extracts, 135 chapters and the Epilogue. The Gutenberg transcribers' notes, the title page and the contents list are not included. Chapter headings are set as the source gives them, with the capitals of "CHAPTER" lowered to match the other books in this series. The Hebrew and Greek words in the Etymology are set in Hebrew and Greek type, exactly as the source has them. The Hebrew word's invisible left-to-right and right-to-left marks are kept in the text file and handled by the typesetting. The Etymology and Extracts are set as indented quotations or verse where the source indents them. The work is in the public domain.
"""
write_book('moby-dick', secs, front, b, indent='auto')
