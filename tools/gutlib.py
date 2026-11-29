"""Shared helpers for the per-book prepare.py scripts (no paraphrase, no abridgement)."""
import re, collections

def load(path):
    t = open(path, encoding='utf-8').read().lstrip('\ufeff').replace('\r\n', '\n')
    s = re.search(r'\*\*\* START OF.*?\*\*\*[ ]*\n', t, re.S)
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
        if re.match(r'^\s*(\*\s+){3,}\*\s*$', l) or re.match(r'^\s*-{20,}\s*$', l):          # a row of asterisks is a scene break
            if cur: paras.append(cur); cur = []
            paras.append(['* * * * *']); continue
        if l.strip() == '':
            if cur: paras.append(cur); cur = []
        else:
            if preface_italic_split and cur and cur[-1].endswith('_') and l.startswith('_'):
                paras.append(cur); cur = []
            cur.append(l.rstrip())
    if cur: paras.append(cur)
    # underscore italics: toggle on each '_', carried across paragraphs (closed and reopened at paragraph edges)
    state = False; np = []
    for p in paras:
        t = '\n'.join(p)
        if p == ['* * * * *']: np.append(p); continue
        t = re.sub(r'_\{([^}]*)\}', r'~\1~', t); t = re.sub(r'\^\{([^}]*)\}', r'^\1^', t)
        o = ('*' if state else '')
        for ch in t:
            if ch == '_': o += '*'; state = not state
            else: o += ch
        if state: o += '*'
        np.append(o.split('\n'))
    if state: print('WARNING: italics left open at end of section')
    paras = np
    out = []
    ind = lambda l: len(l) - len(l.lstrip(' '))
    for p in paras:
        if p == ['* * * * *']:
            out.append('* * * * *'); continue
        mode = None
        if indent and all(ind(l) >= 1 for l in p):
            mode = indent
            if indent == 'auto':
                mode = 'quote' if max(len(l.strip()) for l in p) > 52 and len({ind(l) for l in p}) == 1 else 'verse'
        elif indent in ('verse', 'auto') and len(p) > 1 and any(ind(l) >= 2 for l in p) and sum(ind(l) >= 2 for l in p) >= len(p) // 3:
            mode = 'verse'
        if mode == 'verse':
            m = min(ind(l) for l in p)
            out.append('\n'.join('| ' + ' ' * (ind(l) - m) + dashes(l.strip()) for l in p))
        elif mode == 'quote':
            out.append('\n'.join('> ' + dashes(l.strip()) for l in p))
        else:
            out.append(dashes('\n'.join(p)))
    return '\n\n'.join(out).strip('\n')

def write_book(slug, sections, front, body_lines=None, indent='verse', preface_italic=()):
    """sections: [(title, lines, unnumbered)]. Writes books/<slug>/src/NN-*.md; prints the word check."""
    out = pathlib.Path('books') / slug / 'src'
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob('*.md'): f.unlink()
    (out / '000-front-matter.md').write_text(front.strip() + '\n', encoding='utf-8')
    allsrc, allout = [], []
    for n, (title, lines, unnum) in enumerate(sections, 1):
        md = convert(lines, sec_indent(title, indent), title in preface_italic)
        slug_t = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:40]
        suf = ' {.unnumbered}' if unnum else ''
        (out / f'{n:03d}-{slug_t}.md').write_text(f'# {title}{suf}\n\n{md}\n', encoding='utf-8')
        allsrc.append('\n'.join(lines)); allout.append(md)
    na, nb, miss, extra = compare('\n'.join(allsrc), '\n'.join(allout))
    print(f'{len(sections)} sections; section words source {na} output {nb}; lost {dict(list(miss.items())[:10])}; added {dict(list(extra.items())[:10])}')
    if body_lines is not None:
        tot = sum(words('\n'.join(body_lines)).values())
        print(f'whole Gutenberg body {tot} words; in sections {na}; left out {tot - na}')
    left = len(re.findall('_', '\n'.join(allout)))
    print('stray underscores in output:', left)

INDENT_OVERRIDE = {}
def sec_indent(title, indent):
    return INDENT_OVERRIDE.get(title, indent)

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

def peel(sections, sep='. '):
    """Move the first non-blank line of each section into its title: ('Chapter I', ['', 'The Bertolini', ...]) -> 'Chapter I. The Bertolini'."""
    out = []
    for t, lines in sections:
        k = next((i for i, l in enumerate(lines) if l.strip()), None)
        if k is not None and t.startswith(('Chapter', 'I', 'V', 'X')) and lines[k].strip():
            e = k
            while e < len(lines) and lines[e].strip(): e += 1      # a title may run over several lines
            out.append((t + sep + ' '.join(l.strip() for l in lines[k:e]), lines[e:]))
        else:
            out.append((t, lines))
    return out
