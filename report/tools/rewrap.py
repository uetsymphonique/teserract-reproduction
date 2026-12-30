import os
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.environ.get('TESSERACT_REPORT', os.path.dirname(_HERE))
# Re-wrap the report markdown at 78 columns.
# Keeps tables, headings, blockquotes and display math untouched; wraps bullet
# lists item by item with a 2-space continuation indent; prevents a line from
# beginning with a citation and keeps DMBOK locators on one line.
import io, re, glob, textwrap, os
NB = '\u0000'
SRC = os.path.join(_ROOT, 'md')

def guard(s):
    s = re.sub(r' (\[\d+(?:,[^\]]*)?\])', lambda m: NB + m.group(1), s)
    s = re.sub(r'\[4, (Ch\d\d) (§[\d.]+)\]',
               lambda m: '[4,' + NB + m.group(1) + NB + m.group(2) + ']', s)
    s = re.sub(r'(\d) %', lambda m: m.group(1) + NB + '%', s)
    return re.sub(r'\b(Hình|hình|E\d) (\d)', lambda m: m.group(1) + NB + m.group(2), s)

for f in sorted(glob.glob(os.path.join(SRC, '0[1-6]-*.md'))):
    t = re.sub(r'\n{3,}', '\n\n', io.open(f, encoding='utf-8').read())
    out = []
    for para in t.split('\n\n'):
        if para.lstrip().startswith(('|', '#', '>', '$$')) or '\n|' in para:
            out.append(para)
            continue
        if para.lstrip().startswith('- '):
            items = []
            for ln in para.split('\n'):
                if ln.lstrip().startswith('- '):
                    items.append(ln.strip()[2:])
                elif items:
                    items[-1] += ' ' + ln.strip()
            out.append('\n'.join(
                textwrap.fill(guard(x), 78, break_on_hyphens=False, initial_indent='- ',
                              subsequent_indent='  ').replace(NB, ' ')
                for x in items))
            continue
        s = ' '.join(l.strip() for l in para.split('\n')).strip()
        if s:
            out.append(textwrap.fill(guard(s), 78, break_on_hyphens=False).replace(NB, ' '))
    t = '\n\n'.join(out)
    io.open(f, 'w', encoding='utf-8').write(t if t.endswith('\n') else t + '\n')
print('rewrap xong')
