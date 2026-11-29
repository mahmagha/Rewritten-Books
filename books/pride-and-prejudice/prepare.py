#!/usr/bin/env python3
"""Pride and Prejudice (Gutenberg #1342) -> books/pride-and-prejudice/src/.
usage: prepare.py 1342.txt   (run from the repo root)"""
import re, sys, pathlib
sys.path.insert(0, 'tools')
from gutlib import load, drop_bracketed, italics, compare

body = load(sys.argv[1])
# chapter I's heading sits inside an illustration tag: lift it out before tags are dropped
body = re.sub(r'\[Illustration: ·PRIDE AND PREJUDICE·\s*Chapter I\.\]', 'CHAPTER I.', body)
body = drop_bracketed(body, '[Illustration')
# Gutenberg typesetting markers around letters
body = re.sub(r'/\* (NIND |RIGHT )?', '', body).replace(' */', '')
lines = body.split('\n')
lines = lines[:max(i for i, l in enumerate(lines) if 'CHISWICK PRESS' in l)]   # printer's imprint
HEAD = re.compile(r'^(?:CHAPTER|Chapter) ([IVXLC]+)\.?$')
p0 = next(i for i, l in enumerate(lines) if l.strip() == 'PREFACE.')
heads = [i for i, l in enumerate(lines) if HEAD.match(l)]
pref_end = next(i for i, l in enumerate(lines) if 'GEORGE SAINTSBURY' in l)
out = pathlib.Path('books/pride-and-prejudice/src')
for f in out.glob('*.md'): f.unlink()

def para_split(blk, preface=False):
    paras, cur = [], []
    for l in blk:
        if l.strip() == '':
            if cur: paras.append(cur); cur = []
        else:
            if preface and cur and cur[-1].endswith('_') and l.startswith('_'):
                paras.append(cur); cur = []
            cur.append(l.rstrip())
    if cur: paras.append(cur)
    return paras

def convert(blk, preface=False):
    res = []
    for p in para_split(blk, preface):
        if all(l.startswith('     ') for l in p):          # a letter set in from the margin
            res.append('\n'.join('> ' + italics(l.strip()) for l in p))
        else:
            res.append(italics('\n'.join(p)))
    md = '\n\n'.join(res).strip('\n')
    return md.replace('--', '—').replace('^{', '^').replace('}', '^') if '^{' in md else md.replace('--', '—')

files = []
files.append(('Preface', convert(lines[p0 + 1:pref_end + 1], True)))
for n, i in enumerate(heads):
    j = heads[n + 1] if n + 1 < len(heads) else len(lines)
    files.append(('Chapter ' + HEAD.match(lines[i]).group(1), convert(lines[i + 1:j])))
# the closing "THE END" tag and printer's imprint were outside the text proper
front = ("# Note on the Text {.unnumbered}\n\n"
 "*Pride and Prejudice* by Jane Austen.\n\n"
 "This edition is set from Project Gutenberg eBook #1342, the 1894 George Allen edition with a preface by George Saintsbury and illustrations by Hugh Thomson. "
 "The text is Austen's novel in 61 chapters, preceded by Saintsbury's preface (set in italic, as in the source). "
 "The illustrations, their captions, the list of illustrations, the title-page matter and the printer's imprint are not part of that text and are not included. "
 "Letters set in from the margin in the source are set as indented quotations. The source writes the dash as two hyphens; here it is an em dash. "
 "Superscripted abbreviations in the source are set as superscripts. The work is in the public domain.\n")
(out / '00-front-matter.md').write_text(front, encoding='utf-8')
for n, (t, md) in enumerate(files, 1):
    slug = t.lower().replace(' ', '-')
    suf = ' {.unnumbered}' if t == 'Preface' else ''
    (out / f'{n:02d}-{slug}.md').write_text(f'# {t}{suf}\n\n{md}\n', encoding='utf-8')
print(len(files), 'sections')
# word check: source span preface..end, minus the illustration list and printer's imprint
span = '\n'.join(lines[p0 + 1:pref_end + 1]) + '\n' + '\n'.join(lines[heads[0]:])
span = re.sub(r'^(CHAPTER|Chapter) [IVXLC]+\.?$', '', span, flags=re.M)
span = re.sub(r'\b(THE\s+END)\b', '', span.rstrip()[-40:]) if False else span
srcw = span
outw = '\n'.join(re.sub(r'^# .*$', '', f.read_text(encoding='utf-8'), flags=re.M) for f in sorted(out.glob('[0-9][0-9]-*.md') ) if not f.name.startswith('00'))
na, nb, miss, extra = compare(srcw, outw)
print('source words', na, 'output words', nb)
print('in source not output:', dict(list(miss.items())[:20]))
print('in output not source:', dict(list(extra.items())[:20]))
