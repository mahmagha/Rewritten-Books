#!/usr/bin/env python3
"""The Prophet (Gutenberg #58585) -> books/the-prophet/src/. usage: prepare.py 58585.txt (repo root)"""
import sys, re; sys.path.insert(0, 'tools')
from gutlib import *
b = load(sys.argv[1]).split('\n')
titles = ['The Coming of the Ship', 'On Love', 'On Marriage', 'On Children', 'On Giving', 'On Eating and Drinking', 'On Work',
  'On Joy and Sorrow', 'On Houses', 'On Clothes', 'On Buying and Selling', 'On Crime and Punishment', 'On Laws', 'On Freedom',
  'On Reason and Passion', 'On Pain', 'On Self-Knowledge', 'On Teaching', 'On Friendship', 'On Talking', 'On Time',
  'On Good and Evil', 'On Prayer', 'On Pleasure', 'On Beauty', 'On Religion', 'On Death', 'The Farewell']
# the contents list in the source must match these titles
c = next(i for i, l in enumerate(b) if l.strip() == 'CONTENTS')
assert [l.strip() for l in b[c + 1:c + 60] if l.strip()][:28] == titles
start = [i for i, l in enumerate(b) if l == 'THE PROPHET'][1] + 1
b = [l for l in b[start:] if not l.startswith('[Illustration')]
# section openers: a double row of asterisks (two on one line, or two adjacent lines), and "And now it was evening."
cuts = []
for i, l in enumerate(b):
    nxt = next((x.strip() for x in b[i + 1:i + 3] if x.strip()), '')
    if l.strip() == '***** *****' or (l.strip() == '*****' and nxt == '*****'):
        cuts.append(i)
    if l == 'And now it was evening.': cuts.append(i - 1)
assert len(cuts) == 27, len(cuts)
bounds = [-1] + cuts + [len(b)]
def clean(lines):
    out = []
    for l in lines:
        if re.fullmatch(r'\s*(\*{5}\s*)+', l): l = '* * * * *' if l.strip() == '*****' else ''
        out.append(l)
    # drop leading/trailing markers left by the split
    t = '\n'.join(out).strip('\n')
    t = re.sub(r'^(\* \* \* \* \*\n+)+', '', t)
    return t.split('\n')
secs = []
for n, t in enumerate(titles):
    lines = clean(b[bounds[n] + 1:bounds[n + 1]])
    secs.append((t, lines, False))
front = """# Note on the Text {.unnumbered}

*The Prophet* by Kahlil Gibran.

This edition is set from Project Gutenberg eBook #58585, the 1923 Alfred A. Knopf text. The source prints a contents list of twenty-eight titles (The Coming of the Ship, twenty-six "On ..." sections, and The Farewell) but does not put those titles over the text. Here each title is set as the heading of its section. The sections begin where the source starts each new section with a double row of asterisks (and, for The Farewell, at the words "And now it was evening."); those double rows are not printed. The single rows of asterisks inside a section are kept as ornament breaks. The twelve illustration markers, the title page, the author's list of books and the epigraph are not part of the text and are not included. The work is in the public domain in the United States.
"""
write_book('the-prophet', secs, front, b, indent='verse')
