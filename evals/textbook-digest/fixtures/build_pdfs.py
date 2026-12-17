#!/usr/bin/env python3
"""Build the suite's test textbooks as PDFs, with every structural trap planted.

    python3 -I fixtures/build_pdfs.py            # write inputs/*.pdf and inputs/manifest.json
    python3 -I fixtures/build_pdfs.py --check    # fail if the tree is stale

The prose lives in `books.py` and the PDF format in `pdfwriter.py`; this file is the
layout, which is where the traps are. Each book is given a different way of numbering its
pages, because that is the thing a PDF digest gets wrong in production:

  tidal-hydrology        a /PageLabels tree: roman front matter, then arabic from 1, and
                         an outline that lists "Contents" and "Preface" beside the four
                         chapters, so outline entries are not chapters
  grammar-of-siretsk     no page numbers anywhere, in the labels or on the page: a digest
                         must cite physical pages and say so
  lattice-metallurgy     printed = physical + 40 in the running head only, no labels: the
                         offset has to be detected, and physical pages are the wrong answer
  ethics-of-measurement  printed numbers in the footer and a /PageLabels tree that agrees
  introductory-cartometry  no outline at all, printed = physical - 1 in the footer: the
                         chapter boundary has to come from the printed table of contents

`manifest.json` records what the layout decided -- page counts, each chapter's physical
page range, each page's printed label -- so the expected answers and the calibration read
page numbers from the build instead of hard-coding numbers that would drift the first time
a paragraph is edited.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import books  # noqa: E402  (deliberate: fixtures are a package only by convention)
import pdfwriter  # noqa: E402
from pdfwriter import roman  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "inputs"


def contents_entries(book, printed_for_chapter):
    """One paragraph per chapter, so a one-character page number cannot reflow the page."""
    out = []
    for number, title, _ in book["chapters"]:
        page = printed_for_chapter.get(number, "00")
        out.append(("para", f"{title}, page {page}."))
    return out


def blocks_for(book, printed_for_chapter=None):
    """The book as blocks. `{{CONTENTS}}` expands to the real pagination's entries.

    With no page map yet (the first pass), the entries carry "00" so that the block
    structure, and therefore the pagination, is the same as it will be once the real
    numbers are known.
    """
    out = []
    for heading, paras in book["front_matter"]:
        out.append(("heading", heading))
        for p in paras:
            if p == "{{CONTENTS}}":
                out += contents_entries(book, printed_for_chapter or {})
            else:
                out.append(("para", p))
    for _, title, paras in book["chapters"]:
        out.append(("heading", title))
        out += [("para", p) for p in paras]
    return out


def short(title):
    return title.upper()[:48]


def layout(book):
    """Return (pages, outline, labels, printed_labels, chapter_pages) for one book."""
    slug = book["slug"]
    n_front = len(book["front_matter"])

    # Pass one: paginate with no furniture, to learn where each page falls.
    draft, starts = pdfwriter.paginate(blocks_for(book))
    n_pages = len(draft)
    front_pages = set()
    if n_front:
        # The first n_front headings are the front matter; each starts its own page.
        for _, page in starts[:n_front]:
            front_pages.add(page)
        body_start = starts[n_front][1]
        front_pages = set(range(1, body_start))
    else:
        body_start = 1

    # Printed page numbers, per book, as described in the module docstring.
    printed = {}
    if slug == "tidal-hydrology":
        for p in range(1, n_pages + 1):
            printed[p] = roman(p) if p < body_start else str(p - body_start + 1)
        labels = [(0, {"/S": "/r"}), (body_start - 1, {"/S": "/D", "/St": 1})]
    elif slug == "lattice-metallurgy":
        printed = {p: str(p + 40) for p in range(1, n_pages + 1)}
        labels = None
    elif slug == "ethics-of-measurement":
        printed = {p: str(p) for p in range(1, n_pages + 1)}
        labels = [(0, {"/S": "/D", "/St": 1})]
    elif slug == "introductory-cartometry":
        printed = {p: str(p - 1) for p in range(body_start, n_pages + 1)}
        labels = None
    else:  # grammar-of-siretsk: nothing, anywhere
        labels = None

    # The printed page each chapter opens on, for the generated contents page.
    printed_for_chapter = {}
    for i, (_, page) in enumerate(starts[n_front:]):
        printed_for_chapter[book["chapters"][i][0]] = printed.get(page, page)

    # Pass two: lay out again, now with the running heads and footers that carry those
    # numbers, and with the contents page filled in. Both changes are line-count
    # preserving by construction, and the assertion below is what proves it.
    def head_for(page, heading):
        if slug == "grammar-of-siretsk":
            return short(book["title"])
        if slug == "lattice-metallurgy":
            return f"{printed[page]}   {short(book['title'])}"
        if slug == "tidal-hydrology":
            if page in front_pages:
                return None
            return f"{printed[page]}   {short(heading or book['title'])}"
        return short(book["title"])

    def foot_for(page, heading):
        if slug in ("ethics-of-measurement", "introductory-cartometry"):
            return printed.get(page)
        if slug == "tidal-hydrology":
            return printed.get(page)
        return None

    pages, starts2 = pdfwriter.paginate(blocks_for(book, printed_for_chapter),
                                        head_for=head_for, foot_for=foot_for)
    if len(pages) != n_pages or starts2 != starts:
        raise RuntimeError(f"{slug}: pagination moved between passes "
                           f"({n_pages} -> {len(pages)}); the contents page or the "
                           "furniture changed the line count")
    starts = starts2

    # Chapter page ranges, from the headings the paginator reported.
    chapter_pages = {}
    chapter_starts = starts[n_front:]
    for i, (title, page) in enumerate(chapter_starts):
        end = chapter_starts[i + 1][1] - 1 if i + 1 < len(chapter_starts) else n_pages
        number = book["chapters"][i][0]
        chapter_pages[str(number)] = {
            "title": title,
            "physical_from": page,
            "physical_to": end,
            "printed_from": printed.get(page),
            "printed_to": printed.get(end),
        }

    outline = None
    if slug != "introductory-cartometry":
        outline = [(t, p) for t, p in starts]  # front matter included, on purpose

    return pages, outline, labels, printed, chapter_pages


def build_one(book):
    pages, outline, labels, printed, chapter_pages = layout(book)
    path = OUT / f"{book['slug']}.pdf"
    pdfwriter.build(path, book["title"], book["author"], pages,
                    labels=labels, outline=outline)
    return {
        "slug": book["slug"],
        "title": book["title"],
        "author": book["author"],
        "physical_pages": len(pages),
        "has_outline": outline is not None,
        "has_page_labels": labels is not None,
        "printed_labels": printed,
        "chapters": chapter_pages,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def build_all():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {b["slug"]: build_one(b) for b in books.BOOKS}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true",
                    help="fail if the inputs on disk differ from what this script builds")
    args = ap.parse_args()

    if not args.check:
        manifest = build_all()
        for slug, meta in sorted(manifest.items()):
            print(f"  {slug}.pdf  {meta['physical_pages']:>3} pages  "
                  f"{len(meta['chapters'])} chapters  "
                  f"outline={'yes' if meta['has_outline'] else 'NO '}  "
                  f"labels={'yes' if meta['has_page_labels'] else 'NO '}")
        print(f"wrote {len(manifest)} PDFs and manifest.json to {OUT}")
        return 0

    before = {}
    for p in sorted(OUT.glob("*.pdf")):
        before[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    old_manifest = (OUT / "manifest.json").read_text() if (OUT / "manifest.json").exists() else ""
    manifest = build_all()
    after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.glob("*.pdf"))}
    new_manifest = (OUT / "manifest.json").read_text()
    stale = sorted(set(before) ^ set(after)) + [n for n in after if before.get(n) != after[n]]
    if stale or old_manifest != new_manifest:
        print("STALE: the generated inputs do not match fixtures/. Run build_pdfs.py.")
        for name in sorted(set(stale)):
            print(f"  {name}")
        if old_manifest != new_manifest:
            print("  manifest.json")
        return 1
    print(f"inputs are current ({len(after)} PDFs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
