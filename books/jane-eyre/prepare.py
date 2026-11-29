#!/usr/bin/env python3
"""Jane Eyre (Gutenberg #1260) -> books/jane-eyre/src/. usage: prepare.py 1260.txt (from repo root)"""
import sys; sys.path.insert(0, 'tools')
from gutlib import *
body = load(sys.argv[1]).split('\n')
find = lambda s: next(i for i, l in enumerate(body) if l.strip() == s)
ded, pre, note, ch1 = find('TO'), find('PREFACE'), find('NOTE TO THE THIRD EDITION'), find('CHAPTER I')
dedic = ['  ' + l if l.strip() else l for l in body[ded:pre]]   # set as a centred-style block (verse environment)
secs = [('Dedication', dedic, True), ('Preface', body[pre + 1:note], True), ('Note to the Third Edition', body[note + 1:ch1], True)]
import re
secs += [(t, b, False) for t, b in by_heads(body, r'^CHAPTER [IVXL]+(—CONCLUSION)?$',
         lambda m: titlecase_roman(m.group(0).replace('—CONCLUSION', '')) + (': Conclusion' if m.group(1) else ''), None)
         if True]
# by_heads covers the whole body from the first match; drop anything before chapter I
secs = secs[:3] + [(t, b, u) for (t, b, u) in secs[3:]]
front = """# Note on the Text {.unnumbered}

*Jane Eyre: An Autobiography* by Charlotte Brontë (Currer Bell).

This edition is set from Project Gutenberg eBook #1260, the 1897 Service & Paton illustrated edition, which carries the text of the 1847 novel with its dedication to W. M. Thackeray, the preface to the second edition and the note to the third edition (1848). The 38 chapters are given in one sequence; the original three-volume divisions are not marked in the source. The title page and the illustrator's credit are not part of that text and are not included. The work is in the public domain.
"""
write_book('jane-eyre', secs, front, body, indent='verse')
