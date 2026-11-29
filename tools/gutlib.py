"""Shared helpers for the per-book prepare.py scripts (no paraphrase, no abridgement)."""
import re, collections

def load(path):
    t = open(path, encoding='utf-8').read().lstrip('\ufeff').replace('\r\n', '\n')
    s = re.search(r'\*\*\* START OF.*?\*\*\*\n', t)
    e = re.search(r'\*\*\* END OF', t)
    return t[s.end():e.start()]

def drop_bracketed(text, opener):
    """Remove every [opener ...] block, matching nested brackets."""
    out, i = [], 0
    while True:
        j = text.find(opener, i)
        if j < 0:
            out.append(text[i:]); break
        out.append(text[i:j]); depth = 0; k = j
        while k < len(text):
            if text[k] == '[': depth += 1
            elif text[k] == ']':
                depth -= 1
                if depth == 0: break
            k += 1
        i = k + 1
    return ''.join(out)

def italics(t):
    t = re.sub(r'(?<![A-Za-z*])_([^_]+?)_', r'*\1*', t)
    return re.sub(r'(?<=\w)_([^_\s]+?)_', r'*\1*', t)

def words(t):
    t = t.replace('--', ' ').replace('—', ' ').replace('–', ' ')
    t = re.sub(r'[*_|>^]', ' ', t)
    return collections.Counter(re.findall(r"[\w’'-]+", t, re.U))

def compare(src_text, out_texts):
    a, b = words(src_text), words(out_texts)
    na, nb = sum(a.values()), sum(b.values())
    return na, nb, (a - b), (b - a)

import pathlib

def dashes(t):
    return t.replace('--', '—')

def convert(blk, indent='verse', preface_italic_split=False):
    """Lines -> Markdown. Paragraphs are blank-line separated. A paragraph whose lines are all
    indented becomes a verse line block (indent='verse') or an indented quotation (indent='quote').
    Underscore italics become *italics*; '--' becomes an em dash. Words are never changed."""
    paras, cur = [], []
    for l in blk:
        if l.strip() == '':
            if cur: paras.append(cur); cur = []
        else:
            if preface_italic_split and cur and cur[-1].endswith('_') and l.startswith('_'):
                paras.append(cur); cur = []
            cur.append(l.rstrip())
    if cur: paras.append(cur)
    out = []
    for p in paras:
        ind = lambda l: len(l) - len(l.lstrip(' '))
        if indent and (all(ind(l) >= 1 for l in p) or (len(p) > 1 and any(ind(l) >= 2 for l in p) and sum(ind(l) >= 2 for l in p) >= len(p) // 3 and indent == 'verse')):
            m = min(len(l) - len(l.lstrip(' ')) for l in p)
            if indent == 'verse':
                out.append('\n'.join('| ' + ' ' * (len(l) - len(l.lstrip(' ')) - m) + italics(dashes(l.strip())) for l in p))
            else:
                out.append('\n'.join('> ' + italics(dashes(l.strip())) for l in p))
        else:
            out.append(italics(dashes('\n'.join(p))))
    return '\n\n'.join(out).strip('\n')

def write_book(slug, sections, front, body_lines=None, indent='verse', preface_italic=()):
    """sections: [(title, lines, unnumbered)]. Writes books/<slug>/src/NN-*.md; prints the word check."""
    out = pathlib.Path('books') / slug / 'src'
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob('*.md'): f.unlink()
    (out / '00-front-matter.md').write_text(front.strip() + '\n', encoding='utf-8')
    allsrc, allout = [], []
    for n, (title, lines, unnum) in enumerate(sections, 1):
        md = convert(lines, sec_indent(title, indent), title in preface_italic)
        slug_t = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:40]
        suf = ' {.unnumbered}' if unnum else ''
        (out / f'{n:02d}-{slug_t}.md').write_text(f'# {title}{suf}\n\n{md}\n', encoding='utf-8')
        allsrc.append('\n'.join(lines)); allout.append(md)
    na, nb, miss, extra = compare('\n'.join(allsrc), '\n'.join(allout))
    print(f'{len(sections)} sections; section words source {na} output {nb}; lost {dict(list(miss.items())[:10])}; added {dict(list(extra.items())[:10])}')
    if body_lines is not None:
        tot = sum(words('\n'.join(body_lines)).values())
        print(f'whole Gutenberg body {tot} words; in sections {na}; left out {tot - na}')
    left = len(re.findall('_', '\n'.join(allout)))
    print('stray underscores in output:', left)

def sec_indent(title, indent):
    return indent

def by_heads(lines, pat, titler, stop=None):
    """Split lines at each line matching pat; titler(match) gives the heading text. stop = index to end at."""
    stop = len(lines) if stop is None else stop
    idx = [(i, re.match(pat, l)) for i, l in enumerate(lines[:stop]) if re.match(pat, l)]
    res = []
    for n, (i, m) in enumerate(idx):
        j = idx[n + 1][0] if n + 1 < len(idx) else stop
        res.append((titler(m), lines[i + 1:j]))
    return res

def titlecase_roman(s):
    """'CHAPTER XXXVIII' -> 'Chapter XXXVIII'"""
    w, r = s.split(' ', 1)
    return w.capitalize() + ' ' + r
