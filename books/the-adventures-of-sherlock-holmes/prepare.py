#!/usr/bin/env python3
"""The Adventures of Sherlock Holmes (Gutenberg #1661) -> books/the-adventures-of-sherlock-holmes/src/. usage: prepare.py 1661.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
b = load(sys.argv[1]).split('\n')
toc = {}                                   # Roman numeral -> story title as printed in the contents list
for l in b[:30]:
    m = re.match(r'^\s+([IVX]+)\.\s+(.+)$', l)
    if m: toc[m.group(1)] = m.group(2).strip()
raw = by_heads(b, r'^([IVX]+)\. [A-Z][A-Z\-’\' ,]+$', lambda m: m.group(1) + '. ' + toc[m.group(1)])
secs = []
for t, x in raw:
    x = ['## ' + l if re.match(r'^[IVX]+\.$', l) else l for l in x]     # the numbered parts inside a story
    secs.append((t, x, False))
front = """# Note on the Text {.unnumbered}

*The Adventures of Sherlock Holmes* by Arthur Conan Doyle.

This edition is set from Project Gutenberg eBook #1661, the twelve stories collected as *The Adventures of Sherlock Holmes* (1892), in the order of the book: A Scandal in Bohemia; The Red-Headed League; A Case of Identity; The Boscombe Valley Mystery; The Five Orange Pips; The Man with the Twisted Lip; The Blue Carbuncle; The Speckled Band; The Engineer's Thumb; The Noble Bachelor; The Beryl Coronet; The Copper Beeches. Story titles are as printed in the source's contents list. The numbered parts inside a story keep their Roman numerals as small subheadings. The source's title page and contents list are not part of the text and are not included. The work is in the public domain.
"""
write_book('the-adventures-of-sherlock-holmes', secs, front, b, indent='auto')
