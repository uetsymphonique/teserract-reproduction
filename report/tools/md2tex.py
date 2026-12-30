import os
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.environ.get('TESSERACT_REPORT', os.path.dirname(_HERE))
# -*- coding: utf-8 -*-
"""Convert the report's markdown files into a LaTeX body."""
import io, re, sys, os

SRC = os.path.join(_ROOT, 'md')
NB = '\u0000'   # placeholder guarding protected spans

SYMBOLS = [('\u03c3\u0302', '$\\hat{\\sigma}$'), ('\u03c6*', '$\\varphi^*$'),
           ('\u03c6', '$\\varphi$'), ('\u03b4', '$\\delta$'),
           ('\u03c4', '$\\tau$'), ('\u0394', '$\\Delta$'),
           ('\u03c3', '$\\sigma$'), ('\u2212', '$-$'), ('\u2265', '$\\geq$')]

def protect(text, store):
    """Replace $...$ math by placeholders so escaping skips it."""
    def grab(m):
        store.append(m.group(0))
        return '%s%d%s' % (NB, len(store) - 1, NB)
    return re.sub(r'\$[^$]+\$', grab, text)

def restore(text, store):
    return re.sub(NB + r'(\d+)' + NB, lambda m: store[int(m.group(1))], text)

def esc(text):
    """Escape LaTeX specials in ordinary prose."""
    for a, b in (('\\', r'\textbackslash{}'), ('&', r'\&'), ('%', r'\%'),
                 ('#', r'\#'), ('_', r'\_'), ('{', r'\{'), ('}', r'\}'),
                 ('~', r'\textasciitilde{}'), ('^', r'\textasciicircum{}')):
        text = text.replace(a, b)
    return text

LABELS = {}       # '3.2' -> 'sec:the-three-...'  (filled by scan_labels)

def slug(title):
    """An English heading -> a stable LaTeX label fragment."""
    t = title.lower().replace('\u2014', ' ').replace('\u2013', ' ')
    t = re.sub(r"[^a-z0-9]+", '-', t).strip('-')
    return re.sub(r'-+', '-', t)[:46]

def scan_labels(paths):
    """Register every numbered heading so cross-references can point at it."""
    for path in paths:
        for ln in io.open(path, encoding='utf-8'):
            m = re.match(r'^(#{1,2}) +(\d+(?:\.\d+)*)\.? +(.*)$', ln.strip())
            if m:
                kind = 'ch' if len(m.group(1)) == 1 else 'sec'
                LABELS[m.group(2)] = '%s:%s' % (kind, slug(m.group(3)))

def crossrefs(text):
    """'chuong 4' / 'phan 3.2' -> a \\ref to the heading's label."""
    def one(m):
        word, num = m.group(1), m.group(2)
        lab = LABELS.get(num)
        return '%s~\\ref{%s}' % (word, lab) if lab else m.group(0)
    return re.sub(r'\b([Cc]h\u01b0\u01a1ng|[Pp]h\u1ea7n) (\d+(?:\.\d+)*)', one, text)

def inline(text):
    """Markdown inline markup -> LaTeX, math left untouched."""
    store = []
    text = protect(text, store)
    # bare unicode symbols -> protected math (before * pairing, so phi* is safe)
    for sym, tex in SYMBOLS:
        if sym in text:
            store.append(tex)
            text = text.replace(sym, '%s%d%s' % (NB, len(store) - 1, NB))
    text = esc(text)
    # bold then italic (bold first: ** before *)
    text = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', text)
    text = re.sub(r'\*(.+?)\*', r'\\emph{\1}', text)
    # [13, 14, 24] -> multi-cite ; [4, Ch13 §1.3.1] -> cite with locator
    text = re.sub(r'\[(\d+(?:,\s*\d+)*)\]',
                  lambda m: '\\cite{' + ','.join('ref' + n.strip()
                            for n in m.group(1).split(',')) + '}', text)
    text = re.sub(r'\[(\d+),\s*([^\]]+)\]', r'\\cite[\2]{ref\1}', text)
    text = crossrefs(text)
    return restore(text, store)

def table(rows):
    """rows: list of raw '| a | b |' lines, second one the alignment row."""
    def cells(line):
        return [c.strip() for c in line.strip().strip('|').split('|')]
    head = cells(rows[0])
    spec = []
    for a in cells(rows[1]):
        if a.endswith(':') and a.startswith(':'):
            spec.append('c')
        elif a.endswith(':'):
            spec.append('r')
        else:
            spec.append('l')
    # keep the table inside the 16.5 cm text block: wrap the widest text column
    rows = [cells(r) for r in rows[2:]]
    ncol = len(spec)
    wide = [max([len(head[i])] + [len(r[i]) for r in rows if i < len(r)])
            for i in range(ncol)]
    est = [w * 0.176 + 0.44 for w in wide]
    if sum(est) > 15.0:
        i = max(range(ncol), key=lambda k: est[k] if spec[k] == 'l' else -1)
        if spec[i] == 'l':
            spec[i] = 'p{%.1fcm}' % max(3.0, 15.0 - (sum(est) - est[i]))
    out = ['\\begin{center}', '\\small',
           '\\begin{tabular}{' + '|' + '|'.join(spec) + '|}', '\\hline']
    if any(h for h in head):
        out.append(' & '.join(inline(h) for h in head) + ' \\\\ \\hline')
    for r in rows:
        out.append(' & '.join(inline(c) for c in r) + ' \\\\ \\hline')
    out += ['\\end{tabular}', '\\end{center}']
    return out

def convert(path, starred=False):
    lines = io.open(path, encoding='utf-8').read().split('\n')
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if not s:
            out.append('')
            i += 1
            continue
        # display math
        if s.startswith('$$'):
            block = [ln]
            if not (s.endswith('$$') and len(s) > 2):
                i += 1
                while i < len(lines) and '$$' not in lines[i]:
                    block.append(lines[i]); i += 1
                if i < len(lines):
                    block.append(lines[i])
            body = '\n'.join(block).replace('$$', '').strip()
            out += ['\\begin{equation*}', body, '\\end{equation*}']
            i += 1
            continue
        # headings
        m = re.match(r'^(#{1,3}) +(.*)$', s)
        if m:
            lvl, title = len(m.group(1)), m.group(2)
            mn = re.match(r'^(\d+(?:\.\d+)*)\.? *', title)
            lab = LABELS.get(mn.group(1)) if mn else None
            title = re.sub(r'^\d+(\.\d+)*\.? *', '', title)
            t = inline(title)
            if lvl == 1:
                if starred:   # \chap: the template's unnumbered chapter
                    out.append('\\chap{%s}' % t)
                else:
                    out.append('\\chapter{%s}' % t)
                    if lab:
                        out.append('\\label{%s}' % lab)
            elif lvl == 2:
                if starred:   # \sect: the template's unnumbered section
                    out.append('\\sect{%s}' % t)
                else:
                    out.append('\\section{%s}' % t)
                    if lab:
                        out.append('\\label{%s}' % lab)
            else:
                if starred:
                    out += ['\\subsection*{%s}' % t,
                            '\\addcontentsline{toc}{subsection}{%s}' % t]
                else:
                    out.append('\\subsection{%s}' % t)
            i += 1
            continue
        # figure placeholder
        if s.startswith('>'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                block.append(lines[i].strip().lstrip('>').strip()); i += 1
            out.append('%%FIGURE%% ' + ' '.join(block))
            continue
        # bullet list -> itemize; item text may wrap onto following lines
        if s.startswith('- '):
            items = []
            while i < len(lines) and lines[i].strip():
                t = lines[i].strip()
                if t.startswith('- '):
                    items.append(t[2:])
                elif items and not t.startswith(('|', '#', '>', '$$')):
                    items[-1] += ' ' + t
                else:
                    break
                i += 1
            out.append('\\begin{itemize}\\setlength\\itemsep{2pt}')
            out += ['  \\item %s' % inline(x) for x in items]
            out.append('\\end{itemize}')
            continue
        # table
        if s.startswith('|'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                block.append(lines[i]); i += 1
            if len(block) >= 2:
                out += table(block)
            continue
        # paragraph
        para = []
        while i < len(lines) and lines[i].strip() and \
              not lines[i].strip().startswith(('|', '#', '>', '$$', '- ')):
            para.append(lines[i].strip()); i += 1
        out.append(inline(' '.join(para)))
    return '\n'.join(out)

if __name__ == '__main__':
    files = ['01-introduction.md', '02-background.md', '03-related-work.md',
             '04-tesseract.md', '05-experiments.md', '06-conclusion.md']
    # Introduction and Conclusion are unnumbered chapters
    unnumbered = {'01-introduction.md', '06-conclusion.md'}
    paths = [os.path.join(SRC, f) for f in files]
    scan_labels(paths)          # registry first: inline() needs it for \ref
    chunks = [convert(q, f in unnumbered) for q, f in zip(paths, files)]
    body = '\n\n'.join(chunks)
    body = re.sub(r'\n{3,}', '\n\n', body)
    io.open(sys.argv[1], 'w', encoding='utf-8').write(body)
    print('viet %d dong' % body.count('\n'))
