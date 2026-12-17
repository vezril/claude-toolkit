#!/usr/bin/env python3
"""Dump a textbook PDF as plain text in reading order, with page locators.

Usage:
  pdf_fulltext.py <book.pdf> --toc                      # outline, page labels, scan check
  pdf_fulltext.py <book.pdf> --outline K  > ch.txt      # outline entry K to the next peer
  pdf_fulltext.py <book.pdf> --from A --to B > part.txt # physical pages A..B
  pdf_fulltext.py <book.pdf> --printed --from 51 --to 88 > ch.txt   # PRINTED page numbers

Options:
  --printed          read --from/--to as printed (book) page numbers, not physical ones
  --page-offset N    printed = physical + N; overrides auto-detection
  --layout           keep column/table layout (pdftotext -layout); use for tables and code
  --keep-furniture   do not strip repeated running heads and footers

Locators in the output:
  [[P<label>]]  start of a page; text AFTER the marker is ON that page.
                (This is the opposite of epub markers in the novel-digest skill.)
  [[O<k>]]      start of outline entry k, as numbered by --toc
  <label> is the printed page number when one is known, else "phys<n>".

Requires: pdftotext (poppler; `brew install poppler`). Uses qpdf for the outline
and page labels when it is installed; without qpdf there is no --outline and no
page-label mapping. Standard library only otherwise (Python 3.8+).
"""
import sys, re, json, shutil, subprocess
from collections import Counter

ROMAN = [(1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'),
         (50, 'l'), (40, 'xl'), (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]


def die(msg, code=1):
    sys.exit(f'pdf_fulltext.py: {msg}')


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def meta(pdf):
    """Title, author and physical page count, from pdfinfo when available."""
    title = author = '?'
    pages = 0
    if shutil.which('pdfinfo'):
        r = run(['pdfinfo', '-enc', 'UTF-8', pdf])
        for line in r.stdout.split('\n'):
            k, _, v = line.partition(':')
            v = v.strip()
            if k == 'Title' and v:
                title = v
            elif k == 'Author' and v:
                author = v
            elif k == 'Pages' and v.isdigit():
                pages = int(v)
    return title, author, pages  # pages is 0 when pdfinfo is missing; caller counts


def extract(pdf, first=None, last=None, layout=False):
    """Plain text per physical page, as a list indexed from 0."""
    if not shutil.which('pdftotext'):
        die('pdftotext not found. Install poppler (macOS: brew install poppler).')
    cmd = ['pdftotext', '-q', '-enc', 'UTF-8']
    if layout:
        cmd.append('-layout')
    if first:
        cmd += ['-f', str(first)]
    if last:
        cmd += ['-l', str(last)]
    r = run(cmd + [pdf, '-'])
    if r.returncode != 0:
        die(f'pdftotext failed: {r.stderr.strip() or "unknown error"}. If the file is in '
            'iCloud Drive it may be a placeholder: download it first '
            '(macOS: brctl download "<path>"), then retry.')
    pages = r.stdout.split('\f')
    if pages and not pages[-1].strip():
        pages.pop()
    return pages


def qpdf_json(pdf):
    if not shutil.which('qpdf'):
        return None
    r = run(['qpdf', '--json=2', '--json-key=outlines', '--json-key=pagelabels', pdf])
    if r.returncode != 0 and not r.stdout.strip():
        return None
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return None


def flat_outline(doc):
    """[(level, title, physical page or None)], document order, from qpdf's outline tree."""
    out = []

    def walk(entries, level):
        for e in entries or []:
            title = re.sub(r'\s+', ' ', (e.get('title') or '')).strip()
            out.append((level, title, e.get('destpageposfrom1')))
            walk(e.get('kids'), level + 1)

    walk((doc or {}).get('outlines'), 0)
    return out


def roman(n):
    s = ''
    for v, sym in ROMAN:
        while n >= v:
            s += sym
            n -= v
    return s


def letters(n):  # 1->A, 26->Z, 27->AA (PDF /S /A style)
    base, i = '', n - 1
    return chr(ord('A') + i % 26) * (i // 26 + 1) if n > 0 else base


def render_label(d, nth):
    """Render page label dict d for the nth page (1-based) inside its range."""
    style = (d or {}).get('/S')
    start = (d or {}).get('/St', 1)
    prefix = (d or {}).get('/P', '') or ''
    if not isinstance(start, int):
        start = 1
    num = start + nth - 1
    if style == '/D':
        return f'{prefix}{num}'
    if style == '/r':
        return f'{prefix}{roman(num)}'
    if style == '/R':
        return f'{prefix}{roman(num).upper()}'
    if style == '/a':
        return f'{prefix}{letters(num).lower()}'
    if style == '/A':
        return f'{prefix}{letters(num)}'
    return f'{prefix}{num}' if prefix else None


def labels_from_pdf(doc, npages):
    """{physical page -> printed label} from the PDF's own /PageLabels tree."""
    ranges = sorted(((r.get('index', 0), r.get('label') or {})
                     for r in (doc or {}).get('pagelabels') or []),
                    key=lambda t: t[0])
    if not ranges:
        return {}
    out = {}
    for i, (idx, d) in enumerate(ranges):
        end = ranges[i + 1][0] if i + 1 < len(ranges) else npages
        for phys in range(idx + 1, end + 1):
            lab = render_label(d, phys - idx)
            if lab:
                out[phys] = lab
    return out


def furniture(pages, first_phys):
    """Strip repeated running heads/footers; return (pages, {phys: printed number}).

    A short line that recurs, digits aside, at the top or bottom of many pages is
    furniture: a running head, a footer, or a bare page number. The numbers found
    in those lines are the book's own printed page numbers.

    A recurring edge line that CONTAINS a number ("432 Depressive Disorders", "432")
    is furniture on modest evidence, because that is what a running head looks like.
    One without a number needs much stronger evidence, so that a real heading which
    happens to open many pages ("Diagnostic Criteria") is kept.
    """
    edges, sigs = [], Counter()
    for text in pages:
        lines = [l.strip() for l in text.split('\n')]
        idx = [i for i, l in enumerate(lines) if l]
        top, bottom = idx[:2], idx[-2:] if idx else []
        here = {}
        for i in set(top + list(bottom)):
            # Running heads and footers are short; a 60-character cap keeps a
            # recurring body line (an exercise or numbered example that happens to
            # open many pages) out of the furniture set.
            if len(lines[i]) <= 60:
                here[i] = re.sub(r'\d+', '#', lines[i])
        edges.append((lines, here))
        sigs.update(set(here.values()))
    numbered = max(3, min(25, int(0.2 * len(pages))))
    plain = max(8, int(0.4 * len(pages)))
    repeated = {s for s, c in sigs.items()
                if c >= (numbered if '#' in s else plain)}
    cleaned, numbers = [], {}
    for n, (lines, here) in enumerate(edges):
        drop = {i for i, s in here.items() if s in repeated}
        found = {int(m.group()) for i in drop for m in re.finditer(r'\d+', lines[i])}
        if found:
            numbers[first_phys + n] = found
        kept = [l for i, l in enumerate(lines) if i not in drop]
        cleaned.append('\n'.join(kept))
    return cleaned, numbers


def detect_offset(numbers):
    """Vote on the printed-minus-physical offset. Returns (offset, agree, seen).

    A running head carries other numbers besides the page number, so every number
    on a page votes and the offset that most PAGES support wins. The caller must
    reject a weak winner: a wrong offset silently misattributes every citation.
    """
    votes = Counter()
    for phys, found in numbers.items():
        votes.update({n - phys for n in found})
    if not votes:
        return None, 0, 0
    offset, agree = votes.most_common(1)[0]
    return offset, agree, len(numbers)


def reliable(offset, agree, seen):
    """Is a detected offset supported by most of the pages that carried a number?

    Most of them, and enough of them. The share is what rejects a coincidence in a long
    book: ten agreeing pages out of 283 numbered ones is noise, not a page number. The
    floor is what stops a single stray year in a footer from deciding the whole book --
    but it adapts, because a three-page extract of a chapter can never reach five
    agreeing pages and unanimity across all of them is the best evidence such a file has.
    """
    if offset is None or seen < 2:
        return False
    return agree >= 0.6 * seen and agree >= min(5, seen)


def signed(offset):
    """"+ 40" / "- 1", so the report reads as a sentence rather than "+ -1"."""
    return f'{"+" if offset >= 0 else "-"} {abs(offset)}'


def tidy(text):
    text = re.sub(r'(\w+)-\n(\w)', r'\1\2', text)          # de-hyphenate line breaks
    text = re.sub(r'[ \t\u00a0]+', ' ', text)
    return re.sub(r'\n\s*\n+', '\n\n', text).strip()


def arg(args, name, cast=str, default=None):
    return cast(args[args.index(name) + 1]) if name in args else default


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    pdf, args = sys.argv[1], sys.argv[2:]
    layout = '--layout' in args
    title, author, npages = meta(pdf)
    doc = qpdf_json(pdf)
    entries = flat_outline(doc)

    # --- text, furniture and page numbers ----------------------------------
    # The whole book is extracted even for a one-chapter scope: running heads and
    # the printed-page offset can only be told apart from body text by what recurs
    # across the WHOLE book, and a short range has too little evidence.
    all_pages = extract(pdf, layout=layout)
    npages = npages or len(all_pages)
    pdf_labels = labels_from_pdf(doc, npages)
    nums = {}
    if '--keep-furniture' in args:
        stripped = all_pages
    else:
        stripped, nums = furniture(all_pages, 1)
    cand, agree, seen = detect_offset(nums)
    trusted = reliable(cand, agree, seen)
    explicit = arg(args, '--page-offset', int)
    offset = explicit if explicit is not None else (cand if trusted else None)

    # --- scope -------------------------------------------------------------
    if '--outline' in args:
        if not entries:
            die('no outline in this PDF (or qpdf is not installed): use --from/--to instead.')
        k = arg(args, '--outline', int)
        if not 1 <= k <= len(entries):
            die(f'--outline {k} out of range: this PDF has {len(entries)} outline entries.')
        level, _, start = entries[k - 1]
        if not start:
            die(f'outline entry {k} has no resolvable destination page: use --from/--to.')
        nxt = next((p for lv, _, p in entries[k:] if p and lv <= level and p > start), npages + 1)
        lo, hi = start, nxt - 1
    else:
        lo = arg(args, '--from', int, 1)
        hi = arg(args, '--to', int, npages)

    if '--printed' in args and '--toc' not in args:
        if pdf_labels:
            inv = {v: k for k, v in sorted(pdf_labels.items(), reverse=True)}
            lo_l, hi_l = str(arg(args, '--from', str, '')), str(arg(args, '--to', str, ''))
            if lo_l and lo_l in inv:
                lo = inv[lo_l]
            if hi_l and hi_l in inv:
                hi = inv[hi_l]
            if (lo_l and lo_l not in inv) or (hi_l and hi_l not in inv):
                die(f'printed page not found in this PDF\'s page labels: {lo_l} or {hi_l}.')
        elif offset is not None:
            lo, hi = lo - offset, hi - offset
        else:
            die('--printed needs page labels or a detectable printed page number; '
                'pass --page-offset N (printed = physical + N) instead.')
    lo, hi = max(1, lo), min(npages, hi)
    if lo > hi:
        die(f'empty page range: {lo}..{hi}.')

    pages = stripped[lo - 1:hi]

    def label(phys):
        if phys in pdf_labels:
            return pdf_labels[phys]
        if offset is not None:
            return str(phys + offset)
        return f'phys{phys}'

    # --- report ------------------------------------------------------------
    chars = sum(len(p.strip()) for p in pages)
    per_page = chars // max(1, len(pages))
    if '--toc' in args:
        print(f'{title} | {author} | {npages} physical pages')
        if pdf_labels:
            src = f'page labels from the PDF (p. {label(lo)} at physical {lo})'
        elif explicit is not None:
            src = f'printed = physical {signed(explicit)} (--page-offset, as given)'
        elif trusted:
            src = (f'printed = physical {signed(offset)}, detected from running heads '
                   f'({agree} of {seen} numbered pages agree)')
        elif cand is not None:
            src = (f'NO reliable printed page numbers: the best guess (physical {signed(cand)}) '
                   f'has only {agree} of {seen} numbered pages behind it, so it is NOT '
                   'applied. Locators will read "phys<n>" unless you check the book and '
                   'pass --page-offset N (printed = physical + N).')
        else:
            src = ('NO printed page numbers found: locators will read "phys<n>". Compare '
                   'one page to the book and pass --page-offset N if you want real ones.')
        print(f'page labels: {src}')
        print(f'text: ~{per_page} characters per page over pages {lo}-{hi}')
        if per_page < 100:
            print('WARNING: little or no extractable text. This PDF is probably scanned '
                  'images; OCR it first (ocrmypdf, or tesseract page by page) and digest '
                  'the OCR output, noting in the digest that quotes come from OCR.')
        if not entries:
            print('outline: none (or qpdf not installed). Use --from/--to with the '
                  "printed table of contents, and verify chapter starts by eye.")
        else:
            print(f'outline: {len(entries)} entries (K, level, start page, title)')
            for k, (lv, t, p) in enumerate(entries, 1):
                loc = f'p. {label(p)} (phys {p})' if p else 'unresolved destination'
                print(f'O{k:>3}  {"  " * lv}{t[:66]:<66} {loc}')
        return

    if per_page < 20:
        die('no extractable text in this page range: the PDF is image-only. OCR it first '
            '(ocrmypdf, or tesseract page by page), then digest the OCR output.', 2)
    if per_page < 100:
        print('WARNING: very little extractable text; this range may be scanned images.',
              file=sys.stderr)

    starts = {}
    for k, (lv, t, p) in enumerate(entries, 1):
        if p and lo <= p <= hi:
            starts.setdefault(p, []).append((k, t))
    print(f'# {title} | {author} | physical pages {lo}-{hi}')
    print(f'# locator note: text AFTER a [[P..]] marker is ON that page.')
    for n, text in enumerate(pages):
        phys = lo + n
        print(f'\n[[P{label(phys)}]] (phys {phys})')
        for k, t in starts.get(phys, []):
            print(f'[[O{k}]] {t}')
        print(tidy(text))


if __name__ == '__main__':
    main()
