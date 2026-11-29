#!/usr/bin/env python3
"""Great Expectations (Gutenberg #1400) -> books/great-expectations/src/. usage: prepare.py 1400.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
body = [l for l in load(sys.argv[1]).split('\n') if l.strip() != '[Illustration]']
secs = [(t, b, False) for t, b in by_heads(body, r'^Chapter ([IVXL]+)\.$', lambda m: 'Chapter ' + m.group(1))]
front = """# Note on the Text {.unnumbered}

*Great Expectations* by Charles Dickens.

This edition is set from Project Gutenberg eBook #1400, which gives the 1867 edition in 59 chapters. The three stages of Pip's expectations are not marked by headings in the source; the closing lines "This is the end of the first stage of Pip's expectations" and "second stage" are kept in the text where the source has them. The ten illustration markers, the title page and the contents list in the source are not part of the text and are not included. The song in Chapter XV and similar passages are set as verse. The work is in the public domain.
"""
write_book('great-expectations', secs, front, body, indent='verse')
