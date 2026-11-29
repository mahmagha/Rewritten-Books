#!/usr/bin/env python3
"""Split a Project Gutenberg plain-text book into one Markdown file per section.

usage: clean_gutenberg.py INPUT.txt OUTDIR

Rules (edit HEADING_RE / the verse rule for other books):
 - drop everything outside the START/END markers
 - drop the title block and contents list (the build generates its own)
 - a line like 'Letter 1' or 'Chapter 12' starts a new file, becomes '# Letter 1'
 - _word_ italics become *word*
 - indented runs of lines (verse) become pandoc line blocks
 - text is otherwise untouched (no paraphrase, no abridgement)
"""
import re, sys, pathlib

HEADING_RE = re.compile(r'^(Letter|Chapter) (\d+)$')

def main(src, out):
    text = pathlib.Path(src).read_text(encoding='utf-8').lstrip('\ufeff')
    text = text.replace('\r\n', '\n')
    s = re.search(r'\*\*\* START OF.*?\*\*\*\n', text)
    e = re.search(r'\*\*\* END OF', text)
    body = text[s.end():e.start()]
    lines = body.split('\n')
    # first heading occurrence after the contents list
    idx = [i for i, l in enumerate(lines) if HEADING_RE.match(l)]
    # contents entries are indented, so only real headings match
    sections = []
    for n, i in enumerate(idx):
        j = idx[n + 1] if n + 1 < len(idx) else len(lines)
        sections.append((lines[i], lines[i + 1:j]))
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob('*.md'):
        old.unlink()
    for n, (title, blk) in enumerate(sections, 1):
        md = convert(blk)
        slug = title.lower().replace(' ', '-')
        (out / f'{n:02d}-{slug}.md').write_text(f'# {title}\n\n{md}\n', encoding='utf-8')
    print(len(sections), 'sections written')

def convert(blk):
    # group into paragraphs separated by blank lines; verse = lines starting with a space
    paras, cur = [], []
    for l in blk:
        if l.strip() == '':
            if cur: paras.append(cur); cur = []
        else:
            cur.append(l.rstrip())
    if cur: paras.append(cur)
    outp = []
    for p in paras:
        if all(l.startswith(' ') for l in p):
            outp.append('\n'.join('| ' + verse(l) for l in p))
        else:
            t = ' '.join(l.strip() for l in p) if False else '\n'.join(p)
            outp.append(italics(t))
    return '\n\n'.join(outp).strip('\n')

def verse(l):
    # keep relative indentation with non-breaking-safe spaces handled by pandoc line blocks
    ind = len(l) - len(l.lstrip(' '))
    return ' ' * max(ind - 1, 0) + italics(l.strip()) if ind > 1 else italics(l.strip())

def italics(t):
    return re.sub(r'(?<![\w*])_([^_]+?)_(?![\w])', r'*\1*', t)

if __name__ == '__main__':
    main(*sys.argv[1:3])
