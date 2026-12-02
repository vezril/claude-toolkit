#!/usr/bin/env python3
"""Check that every quotation in a digest occurs verbatim in the book text.

Usage: check_quotes.py <digest.md> <book.txt>   (book.txt from epub_fulltext.py)

Checks: block quotes ("> ...") and any "double-quoted" span of 12+ characters.
Curly quotes, dashes and whitespace are normalised; "..." / "…" inside a quote
splits it into fragments that must each occur. Exit code 1 if anything is missing.
Standard library only.
"""
import sys, re

def norm(s):
    s = re.sub(r'\[\[[SP][^\]]*\]\]', '', s)
    s = (s.replace('\u201c', '"').replace('\u201d', '"').replace('\u2018', "'")
          .replace('\u2019', "'").replace('\u2014', '-').replace('\u2013', '-'))
    return re.sub(r'\s+', ' ', s).strip().lower()

def quotes(md):
    out = []
    for line in md.split('\n'):
        if line.startswith('>'):
            body = re.sub(r'^>\s*', '', line)
            # Stop at the closing quote that precedes the locator or ends the line,
            # so a locator like (S12, "Chapter title") is not read as part of the quote.
            m = re.match(r'\s*["\u201c](.+?)["\u201d]\s*(?:\(|$)', body)
            if m:
                out.append(m.group(1))
    for m in re.finditer(r'["\u201c]([^"\u201c\u201d\n]{12,}?)["\u201d]', md):
        out.append(m.group(1))
    return list(dict.fromkeys(out))

def main():
    md = open(sys.argv[1], encoding='utf-8').read()
    book = norm(open(sys.argv[2], encoding='utf-8').read())
    missing = []
    qs = quotes(md)
    for q in qs:
        frags = [f.strip(' ,.;:!?') for f in re.split(r'\.\.\.|\u2026', norm(q))]
        frags = [f for f in frags if len(f) >= 6]
        if frags and not all(f in book for f in frags):
            missing.append(q)
    print(f'{len(qs)} quotes checked, {len(missing)} not found verbatim')
    for q in missing:
        print('  MISSING:', q[:120])
    sys.exit(1 if missing else 0)

if __name__ == '__main__':
    main()
