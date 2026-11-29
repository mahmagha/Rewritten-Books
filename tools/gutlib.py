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
    return re.sub(r'(?<![\w*])_([^_]+?)_(?![\w])', r'*\1*', t)

def words(t):
    t = t.replace('--', ' ').replace('—', ' ').replace('–', ' ')
    t = re.sub(r'[*_|>^]', ' ', t)
    return collections.Counter(re.findall(r"[\w’'-]+", t, re.U))

def compare(src_text, out_texts):
    a, b = words(src_text), words(out_texts)
    na, nb = sum(a.values()), sum(b.values())
    return na, nb, (a - b), (b - a)
