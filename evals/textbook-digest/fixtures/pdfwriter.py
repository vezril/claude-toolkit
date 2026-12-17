#!/usr/bin/env python3
"""A minimal PDF writer: enough of the format to build realistic textbook fixtures.

Standard library only, and deliberately plain: uncompressed content streams, a classic
xref table, and base-14 Helvetica. The point is not to write good PDFs, it is to write
PDFs whose *structure* varies in the ways a textbook digest has to cope with, so the
suite can plant a trap in the structure rather than only in the prose:

  - an outline (bookmarks), or none at all, so chapter boundaries must come from the
    printed table of contents instead
  - a /PageLabels tree (roman front matter, then arabic body), or none
  - a running head carrying the printed page number, offset from the physical one
  - a running head carrying no number at all, so there is nothing to detect

Page geometry is US Letter with a 72pt margin; text is 10pt Helvetica on 14pt leading,
which fits 26 lines of about 72 characters, or roughly 300 words to the page:
the density of a real textbook page, so a chapter spans pages as one really does.
"""

import re

PAGE_W, PAGE_H = 612, 792
LEFT, TOP, LEADING, FONT_SIZE = 72, 720, 16, 10
LINES_PER_PAGE = 26
WRAP = 72
ROMAN = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
         (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]


def roman(n: int) -> str:
    out = ""
    for value, sym in ROMAN:
        while n >= value:
            out += sym
            n -= value
    return out


def esc(s: str) -> str:
    """PDF string escaping. Fixtures are ASCII on purpose; anything else is dropped."""
    s = s.encode("ascii", "replace").decode("ascii")
    return s.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")


def wrap(text: str, width: int = WRAP) -> list:
    words, lines, line = text.split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 > width:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        lines.append(line)
    return lines


class Pdf:
    """An object table that knows how to serialise itself."""

    def __init__(self):
        self.objects = [None]  # object numbers are 1-based

    def add(self, body: str) -> int:
        self.objects.append(body)
        return len(self.objects) - 1

    def reserve(self) -> int:
        self.objects.append(None)
        return len(self.objects) - 1

    def set(self, num: int, body: str) -> None:
        self.objects[num] = body

    def stream(self, data: str) -> int:
        payload = data.encode("ascii", "replace")
        return self.add(f"<< /Length {len(payload)} >>\nstream\n{data}\nendstream")

    def serialise(self) -> bytes:
        out = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for num, body in enumerate(self.objects):
            if num == 0:
                continue
            if body is None:
                raise ValueError(f"object {num} was reserved and never set")
            offsets.append(len(out))
            out += f"{num} 0 obj\n{body}\nendobj\n".encode("ascii", "replace")
        xref = len(out)
        count = len(self.objects)
        out += f"xref\n0 {count}\n".encode()
        out += b"0000000000 65535 f \n"
        for off in offsets[1:]:
            out += f"{off:010d} 00000 n \n".encode()
        out += (f"trailer\n<< /Size {count} /Root 1 0 R >>\nstartxref\n{xref}\n"
                "%%EOF\n").encode()
        return bytes(out)


def content_stream(lines, head=None, foot=None):
    """One page: an optional running head, body lines, an optional footer."""
    ops = ["BT", f"/F1 {FONT_SIZE} Tf", f"{LEADING} TL"]
    if head:
        ops += [f"1 0 0 1 {LEFT} {TOP + 30} Tm", f"({esc(head)}) Tj"]
    ops += [f"1 0 0 1 {LEFT} {TOP} Tm"]
    for line in lines:
        ops.append(f"({esc(line)}) Tj")
        ops.append("T*")
    if foot:
        ops += [f"1 0 0 1 {LEFT + 180} {LEFT - 22} Tm", f"({esc(foot)}) Tj"]
    ops.append("ET")
    return "\n".join(ops)


def build(path, title, author, pages, labels=None, outline=None):
    """Write a PDF.

    pages    [(lines, head, foot), ...]  already laid out, one tuple per physical page
    labels   [(start_index, {"/S": "/r"}), ...] for a /PageLabels tree, or None
    outline  [(title, physical_page_1_based), ...] for bookmarks, or None
    """
    pdf = Pdf()
    catalog = pdf.reserve()
    pages_obj = pdf.reserve()
    font = pdf.add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    page_refs = []
    for lines, head, foot in pages:
        contents = pdf.stream(content_stream(lines, head, foot))
        page_refs.append(pdf.add(
            f"<< /Type /Page /Parent {pages_obj} 0 R "
            f"/MediaBox [0 0 {PAGE_W} {PAGE_H}] /Contents {contents} 0 R "
            f"/Resources << /Font << /F1 {font} 0 R >> >> >>"))
    kids = " ".join(f"{r} 0 R" for r in page_refs)
    pdf.set(pages_obj, f"<< /Type /Pages /Kids [{kids}] /Count {len(page_refs)} >>")

    extras = ""
    if labels:
        nums = " ".join(
            f"{idx} << {' '.join(f'{k} {v}' for k, v in spec.items())} >>"
            for idx, spec in labels)
        extras += f" /PageLabels << /Nums [{nums}] >>"
    if outline:
        root = pdf.reserve()
        items = [pdf.reserve() for _ in outline]
        for i, (otitle, page) in enumerate(outline):
            links = f"/Parent {root} 0 R"
            if i:
                links += f" /Prev {items[i - 1]} 0 R"
            if i + 1 < len(items):
                links += f" /Next {items[i + 1]} 0 R"
            pdf.set(items[i], f"<< /Title ({esc(otitle)}) {links} "
                              f"/Dest [{page_refs[page - 1]} 0 R /XYZ null null null] >>")
        pdf.set(root, f"<< /Type /Outlines /First {items[0]} 0 R "
                      f"/Last {items[-1]} 0 R /Count {len(items)} >>")
        extras += f" /Outlines {root} 0 R"

    info = pdf.add(f"<< /Title ({esc(title)}) /Author ({esc(author)}) >>")
    pdf.set(catalog, f"<< /Type /Catalog /Pages {pages_obj} 0 R{extras} >>")
    # The trailer only carries /Root; /Info is attached here so pdfinfo still finds it.
    data = pdf.serialise().replace(b"/Root 1 0 R", f"/Root 1 0 R /Info {info} 0 R".encode())
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return len(pages)


def paginate(blocks, head_for=None, foot_for=None, first_page=1):
    """Flow blocks of text into pages.

    blocks      [(kind, text), ...] where kind is "heading" or "para"; a "heading" block
                starts a new page, which is how a textbook sets a chapter opening.
    head_for    f(physical_page, current_heading) -> running head or None
    foot_for    f(physical_page, current_heading) -> footer or None
    Returns (pages, chapter_starts) with chapter_starts as [(heading, physical_page)].
    """
    pages, starts = [], []
    lines, heading = [], ""
    page_no = first_page

    def flush():
        nonlocal lines, page_no
        if not lines:
            return
        head = head_for(page_no, heading) if head_for else None
        foot = foot_for(page_no, heading) if foot_for else None
        pages.append((lines, head, foot))
        lines = []
        page_no += 1

    for kind, text in blocks:
        if kind == "heading":
            flush()
            starts.append((text, page_no))
            heading = text
            lines = [text.upper(), ""]
            continue
        for line in wrap(text):
            if len(lines) >= LINES_PER_PAGE:
                flush()
            lines.append(line)
        if len(lines) < LINES_PER_PAGE:
            lines.append("")
    flush()
    return pages, starts


def word_count(blocks) -> int:
    return sum(len(re.findall(r"\S+", t)) for kind, t in blocks if kind == "para")
