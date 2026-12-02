#!/usr/bin/env python3
"""Dump a whole epub as plain text in reading order, with locators.

Usage:
  epub_fulltext.py <book.epub>            > book.txt   # full text
  epub_fulltext.py <book.epub> --toc                   # list sections only
  epub_fulltext.py <book.epub> --from N --to M > part.txt   # sections N..M (from --toc)

Locators in the output:
  [[S<n>]]   start of spine section n (reading order from the OPF spine)
  [[P<x>]]   print page marker, when the epub has page-break spans (page_x / page-x / pagebreak)
  ### H<k>: heading text
Text before a [[P..]] marker is on the previous page. Novels often have no
page markers; then cite quotes by chapter heading instead.
Standard library only (Python 3.8+).
"""
import sys, re, html, zipfile, posixpath

def spine_order(z):
    container = z.read('META-INF/container.xml').decode('utf-8', 'ignore')
    opf_path = re.search(r'full-path="([^"]+)"', container).group(1)
    opf = z.read(opf_path).decode('utf-8', 'ignore')
    base = posixpath.dirname(opf_path)
    items = {m.group(1): m.group(2) for m in re.finditer(
        r'<item\b[^>]*\bid="([^"]+)"[^>]*\bhref="([^"]+)"', opf)}
    items.update({m.group(2): m.group(1) for m in re.finditer(
        r'<item\b[^>]*\bhref="([^"]+)"[^>]*\bid="([^"]+)"', opf)})
    order = []
    for m in re.finditer(r'<itemref\b[^>]*\bidref="([^"]+)"', opf):
        href = items.get(m.group(1))
        if href:
            order.append(posixpath.normpath(posixpath.join(base, html.unescape(href))))
    title = re.search(r'<dc:title[^>]*>(.*?)</dc:title>', opf, re.S)
    author = re.search(r'<dc:creator[^>]*>(.*?)</dc:creator>', opf, re.S)
    meta = (html.unescape(title.group(1)).strip() if title else '?',
            html.unescape(author.group(1)).strip() if author else '?')
    return order, meta

def clean(raw):
    raw = re.sub(r'<(?:span|a|div)[^>]*\bid="(?:page|pg|p)[_-]?(\w+)"[^>]*>', r'[[P\1]]', raw)
    raw = re.sub(r'<[^>]*epub:type="pagebreak"[^>]*title="([^"]+)"[^>]*>', r'[[P\1]]', raw)
    raw = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', raw, flags=re.S)
    raw = re.sub(r'<h(\d)[^>]*>', lambda m: '\n### H%s: ' % m.group(1), raw)
    raw = re.sub(r'</h\d>', '\n', raw)
    raw = re.sub(r'</p>|<br\s*/?>|</div>', '\n', raw)
    txt = html.unescape(re.sub(r'<[^>]+>', '', raw))
    txt = re.sub(r'[ \t\u00a0]+', ' ', txt)
    return re.sub(r'\n\s*\n+', '\n\n', txt).strip()

def first_heading(txt):
    m = re.search(r'### H\d: ([^\n]+)', txt)
    if m:
        return re.sub(r'\[\[P[^\]]+\]\]', '', m.group(1)).strip()
    line = next((l for l in txt.split('\n') if l.strip()), '')
    return line.strip()[:60]

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    try:
        z = zipfile.ZipFile(sys.argv[1])
    except (zipfile.BadZipFile, OSError) as e:
        sys.exit(f'Cannot open {sys.argv[1]}: {e}. If the file is in iCloud Drive or '
                 'another cloud folder it may be a placeholder: download it first '
                 '(macOS: brctl download "<path>"), then retry.')
    order, (title, author) = spine_order(z)
    names = set(z.namelist())
    secs = []
    for n in order:
        if n not in names:
            continue
        t = clean(z.read(n).decode('utf-8', 'ignore'))
        if t:
            secs.append((n, t))
    args = sys.argv[2:]
    if '--toc' in args:
        print(f'{title} | {author} | {len(secs)} sections')
        for i, (n, t) in enumerate(secs, 1):
            pm = re.findall(r'\[\[P([^\]]+)\]\]', t)
            pages = f'pp. {pm[0]}-{pm[-1]}' if pm else 'no page markers'
            print(f'S{i:>3}  {len(t.split()):>6} words  {pages:<22} {first_heading(t)}')
        return
    lo = int(args[args.index('--from') + 1]) if '--from' in args else 1
    hi = int(args[args.index('--to') + 1]) if '--to' in args else len(secs)
    print(f'# {title} | {author}')
    for i, (n, t) in enumerate(secs, 1):
        if lo <= i <= hi:
            print(f'\n[[S{i}]] ({n})\n{t}')

if __name__ == '__main__':
    main()
