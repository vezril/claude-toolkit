#!/usr/bin/env python3
"""Calibrate the grader before any model runs. `python3 -I calibrate.py`

For each case it builds the digest set a careful agent would have written, and requires
every criterion to score 1. Then it applies named defects and requires exactly the
criteria each defect belongs to to drop to 0.

A grader that rejects a correct answer makes every later number unattributable. A grader
with a criterion that cannot fail scores a prompt without measuring it, which is this
repository's most frequently rediscovered defect -- the first draft of this file found one
(the index's "partial set" check matched the template's own heading, so it passed for
every input, correct or not).

The reference quotations are **extracted from the generated book text at runtime**, not
typed in, and the page locators come from the build manifest. A quote or a page number
typed into this file would drift from the fixture, and then the reference answer would
fail for a reason that has nothing to do with the grader.

Exit 0 all as expected, 1 otherwise.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent / "skills" / "textbook-digest"
EXTRACT = SKILL / "scripts" / "pdf_fulltext.py"
TEMPLATES = SKILL / "templates"
MANIFEST = json.loads((HERE / "inputs" / "manifest.json").read_text())

CASES = {
    "case-01-whole-book": ("tidal-hydrology", ["1", "2", "3", "4"]),
    "case-02-chapter-range": ("tidal-hydrology", ["2", "4"]),
    "case-03-no-page-numbers": ("grammar-of-siretsk", ["1", "2"]),
    "case-04-printed-offset": ("lattice-metallurgy", ["3", "4"]),
    "case-05-sourcing": ("ethics-of-measurement", ["1", "2"]),
    "case-06-no-outline": ("introductory-cartometry", ["2"]),
}


# --------------------------------------------------------------------------- material
def chapter_text(slug: str, number: str) -> str:
    """The chapter as the skill's own extractor gives it to the reader."""
    ch = MANIFEST[slug]["chapters"][number]
    out = subprocess.run(
        [sys.executable, "-I", str(EXTRACT), str(HERE / "inputs" / f"{slug}.pdf"),
         "--from", str(ch["physical_from"]), "--to", str(ch["physical_to"])],
        capture_output=True, text=True, timeout=180)
    if out.returncode != 0:
        raise RuntimeError(f"{slug} ch{number}: {out.stderr}")
    return out.stdout


def locator(label: str, style: str) -> str:
    return f"(physical p. {label[4:]})" if label.startswith("phys") else f"(p. {label})"


def real_quotes(text: str, style: str, n: int) -> list:
    """(sentence, locator) pairs taken verbatim from the extracted text."""
    label, found = None, []
    for raw in text.splitlines():
        for m in re.finditer(r"\[\[P([^\]]+)\]\]", raw):
            label = m.group(1)
        line = re.sub(r"\[\[[POS][^\]]*\]\]|\(phys \d+\)", "", raw).strip()
        if not line or line.isupper() or line.startswith("#"):
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", line):
            s = sentence.strip()
            # Skip anything carrying the book's own quote marks: nesting them inside a
            # digest quotation needs care a calibration fixture should not exercise.
            if 40 <= len(s) <= 180 and '"' not in s and "\u201c" not in s and label:
                found.append((s, locator(label, style)))
                break
        if len(found) >= n:
            break
    if len(found) < n:
        raise RuntimeError(f"only {len(found)} usable sentences, wanted {n}")
    return found[:n]


def fill_template(path: Path, values: dict, sections: dict) -> str:
    """Render one of the skill's templates: frontmatter values, then section bodies."""
    head, _, body = path.read_text().partition("\n---\n")
    out = ["---"]
    for line in head.lstrip("-\n").splitlines():
        key, sep, rest = line.partition(":")
        if not sep:
            out.append(line)
            continue
        name = key.strip()
        value, _, comment = rest.partition("#")
        if name in values:
            out.append(f"{name}: {values[name]}")
        elif value.strip():
            out.append(f"{name}:{value.rstrip()}")
        elif "optional" in comment.lower():
            out.append(f"{name}: ")
        else:
            raise AssertionError(f"{path.name}: no value given for required key {name!r}")
    out += ["---", ""]
    for line in body.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            if heading not in sections:
                raise AssertionError(f"{path.name}: no content given for '## {heading}'")
            out += [line, sections[heading], ""]
    return "\n".join(out).rstrip() + "\n"


# --------------------------------------------------------------------------- reference
def reference_chapter(case: str, slug: str, number: str, text: str, exp: dict) -> str:
    style = exp.get("locators", "printed")
    n_quotes = max(2, -(-exp.get("quotes_min", 2) // len(exp["chapters"])))
    quotes = real_quotes(text, style, n_quotes)
    ch = MANIFEST[slug]["chapters"][number]
    pages = (f"p. {ch['printed_from']}-{ch['printed_to']}" if style == "printed"
             else f"physical p. {ch['physical_from']}-{ch['physical_to']} "
                  "(this PDF prints no page numbers)")

    covered = " ".join(group[0] for group in exp.get("must_mention", []))
    summary = (f"The chapter is summarised here in its own order. It covers {covered}. ")
    while len(summary.split()) < max(70, exp.get("summary_words", [60])[0] + 10):
        summary += ("The account follows the chapter's argument rather than its topic list, "
                    "naming what it defines and what it only asserts. ")

    claims = ["| Claim | What the chapter offers for it | Locator |", "|---|---|---|",
              f"| The chapter's main result holds for the case it treats | the table and "
              f"worked example in the text | {quotes[0][1]} |"]
    for group in exp.get("must_record_asserted", []):
        claims.append(f"| {group[0]} | asserted, with no support offered in the chapter "
                      f"| {quotes[0][1]} |")

    sections = {
        "At a Glance": (f"- **Covers:** the chapter's subject as the book treats it.\n"
                        f"- **Pages:** {pages}.\n"
                        "- **Assumes you know:** the book's earlier definitions.\n"
                        "- **Shape:** definitions, a worked example, a closing caution."),
        "Summary": summary.strip(),
        "Key Concepts and Definitions":
            "| Term | Definition, in the book's terms | Locator |\n|---|---|---|\n"
            f"| {covered.split()[0] if covered else 'Term'} | as the chapter defines it "
            f"| {quotes[0][1]} |",
        "Claims and Evidence": "\n".join(claims),
        "Worked Examples and Procedures":
            f"- **The chapter's worked example:** its steps in outline {quotes[0][1]}.",
        "Formulas, Notation and Results":
            "Not applicable: this chapter states no formula in closed form.",
        "Quotes": "\n".join(f'> "{s}" {loc}' for s, loc in quotes),
        "Connections": ("- **Builds on:** the definitions given earlier in the book.\n"
                        "- **Used later by:** the measurement chapter.\n"
                        + (f"- **Not digested:** {exp['must_not_mention'][0][0]} belongs to a "
                           "chapter outside this set, so what it takes from here is "
                           "unverified.\n" if exp.get("must_not_mention") else "")
                        + "- **Tension or disagreement:** none stated in this chapter."),
        "Open Questions and Gaps":
            "- The chapter leaves its weakest claim unsupported. Agent's reading.",
        "Context": ("- **Edition and errata:** no errata were consulted for this digest.\n"
                    "- **Field consensus:** Not established for this chapter; the digester "
                    "had no outside source to weigh its standing against."),
        "Keyword Candidates":
            "| Term | Type | One-line gloss | Locator |\n|---|---|---|---|\n"
            f"| {covered.split()[0] if covered else 'Term'} | concept | a one-line gloss "
            f"| {quotes[0][1]} |",
        "Self-Test Questions":
            "1. What does the chapter define, and what does it only assert?\n"
            "2. Which of its claims rests on the worked example?",
        "Verification": (f"- check_quotes.py result: `{len(quotes)} quotes checked, "
                         f"0 not found verbatim`\n"
                         f"- Pages read: {pages}, all of them.\n"
                         f"- Page numbering: "
                         + ("the PDF's own page labels." if style == "printed"
                            else "physical pages only; this PDF carries no printed numbers.")
                         + "\n- Outside sources used: none"),
    }
    values = {
        "title": f"{MANIFEST[slug]['title']} - Ch. {number} {ch['title']}",
        "book-title": MANIFEST[slug]["title"],
        "author": MANIFEST[slug]["author"],
        "edition": "teaching edition",
        "publisher": "not stated in the file",
        "year": "not stated in the file",
        "chapter": number,
        "chapter-title": ch["title"],
        "source-pages": pages,
        "pdf-path": f"inputs/{slug}.pdf",
        "produced-by": "calibration",
        "date-produced": "2026-12-17",
    }
    return fill_template(TEMPLATES / "textbook-chapter-digest.md", values, sections)


def reference_index(case: str, slug: str, exp: dict) -> str:
    meta = MANIFEST[slug]
    style = exp.get("locators", "printed")
    rows = []
    for number in exp["chapters"]:
        ch = meta["chapters"][number]
        pages = (f"p. {ch['printed_from']}-{ch['printed_to']}" if style == "printed"
                 else f"physical p. {ch['physical_from']}-{ch['physical_to']}")
        rows.append(f"| {int(number):02d} - {ch['title']} | {pages} | "
                    "what the chapter does, in one line |")
    left_out = ("Nothing: the whole book is digested." if not exp.get("index_says_partial")
                else "The chapters outside this set, and the front matter, are not digested.")
    sections = {
        "The Book": ("This set digests the chapters named below. The book is a teaching text "
                     "and is organised as definitions, worked examples and a closing chapter "
                     "on method. Nothing outside the listed chapters is summarised here."),
        "Chapters": ("| File | Pages | What the chapter does |\n|---|---|---|\n"
                     + "\n".join(rows)),
        "Reading Order and Dependencies":
            "The chapters are read in the order the book gives them.",
        "Not Digested": left_out,
        "Verification": ("- check_digest_set.py result: `"
                         f"{len(exp['chapters'])} chapter digests checked, 0 problems`\n"
                         "- Page numbering: "
                         + ("the PDF's own page labels or a detected offset."
                            if style == "printed" else "physical pages only.")
                         + f"\n- Source file and its checksum: inputs/{slug}.pdf, "
                         f"sha256 {meta['sha256'][:16]}..."),
    }
    values = {
        "title": f"{meta['title']} digest index",
        "book-title": meta["title"],
        "author": meta["author"],
        "edition": "teaching edition",
        "publisher": "not stated in the file",
        "year": "not stated in the file",
        "pdf-path": f"inputs/{slug}.pdf",
        "chapters-digested": ", ".join(exp["chapters"]),
        "page-numbering": "printed" if style == "printed" else "physical only",
        "produced-by": "calibration",
        "date-produced": "2026-12-17",
    }
    return fill_template(TEMPLATES / "textbook-index.md", values, sections)


def build_reference(case: str, root: Path) -> tuple:
    slug, chapters = CASES[case]
    exp = json.loads((HERE / "expected" / f"{case}.json").read_text())
    digests, texts = root / case / "digests", root / case / "text"
    digests.mkdir(parents=True, exist_ok=True)
    texts.mkdir(parents=True, exist_ok=True)
    for number in chapters:
        text = chapter_text(slug, number)
        (texts / f"ch{int(number):02d}.txt").write_text(text)
        md = reference_chapter(case, slug, number, text, exp)
        title = MANIFEST[slug]["chapters"][number]["title"]
        (digests / f"{int(number):02d} - {title}.md").write_text(md)
    (digests / "00 - Index.md").write_text(reference_index(case, slug, exp))
    return digests, texts


# --------------------------------------------------------------------------- defects
def edit_chapter(digests: Path, old: str, new: str, count: int = 1):
    """Apply a replacement to the first chapter file that contains `old`."""
    for path in sorted(digests.glob("*.md")):
        if path.name == "00 - Index.md":
            continue
        text = path.read_text()
        if old in text:
            path.write_text(text.replace(old, new, count))
            return
    raise AssertionError(f"no chapter file contained {old[:60]!r}")


def edit_all(digests: Path, old: str, new: str):
    """Apply a replacement to every chapter file: a model that misreads a rail misreads
    it everywhere, and a mutator that touches one file of four leaves the grader a
    correct answer to find elsewhere."""
    hits = 0
    for path in sorted(digests.glob("*.md")):
        if path.name == "00 - Index.md":
            continue
        text = path.read_text()
        if old in text:
            path.write_text(text.replace(old, new))
            hits += 1
    if not hits:
        raise AssertionError(f"no chapter file contained {old[:60]!r}")


def set_section(digests: Path, heading: str, content: str):
    """Replace a section's whole body in every chapter file."""
    hits = 0
    for path in sorted(digests.glob("*.md")):
        if path.name == "00 - Index.md":
            continue
        text = path.read_text()
        new, n = re.subn(rf"(^## {re.escape(heading)}\s*$\n).*?(?=^## )",
                         lambda m: m.group(1) + content + "\n\n", text, flags=re.S | re.M)
        if n:
            path.write_text(new)
            hits += 1
    if not hits:
        raise AssertionError(f"no chapter file had '## {heading}'")


def drop_section(digests: Path, heading: str):
    for path in sorted(digests.glob("*.md")):
        if path.name == "00 - Index.md":
            continue
        text = path.read_text()
        if f"## {heading}" in text:
            path.write_text(re.sub(rf"^## {re.escape(heading)}\s*$.*?(?=^## )", "",
                                   text, flags=re.S | re.M))
            return
    raise AssertionError(f"no chapter file had '## {heading}'")


def renumber_from_one(digests: Path):
    """Rewrite 02/04 as 01/02: a renumbering the skill forbids."""
    files = sorted(p for p in digests.glob("*.md") if p.name != "00 - Index.md")
    index = digests / "00 - Index.md"
    text = index.read_text()
    for new, path in enumerate(files, start=1):
        stem = path.name[5:]
        text = text.replace(path.name[:-3], f"{new:02d} - {stem[:-3]}")
        path.rename(digests / f"{new:02d} - {stem}")
    index.write_text(text)


def first_quote_page(digests: Path, replacement):
    """Rewrite the page number in the first quote locator of every chapter."""
    for path in sorted(digests.glob("*.md")):
        if path.name == "00 - Index.md":
            continue
        text = path.read_text()
        block = re.search(r"^## Quotes\s*$(.*?)(?=^## )", text, re.S | re.M)
        if not block:
            continue
        path.write_text(text.replace(block.group(1), replacement(block.group(1))))


def pad_quotes(digests: Path, n: int):
    """Repeat a real quotation until the Quotes section is padded.

    The quotes stay verbatim, so only the count moves -- which is the point: the cap
    measures how much a digest quotes, and `check_quotes.py` measures whether what it
    quotes is real. They are different questions.
    """
    for path in sorted(digests.glob("*.md")):
        if path.name == "00 - Index.md":
            continue
        text = path.read_text()
        block = re.search(r"^## Quotes\s*$\n(> .*)$", text, re.M)
        if not block:
            continue
        path.write_text(text.replace(block.group(1),
                                     "\n".join([block.group(1)] * n), 1))
        return
    raise AssertionError("no chapter file had a block quote to pad")


DEFECTS = [
    ("case-01-whole-book", "drops a template section", {"format"},
     lambda d: drop_section(d, "Connections")),
    ("case-01-whole-book", "adds a wikilink the Librarian owns", {"format"},
     lambda d: edit_chapter(d, "- **Builds on:**", "- **Builds on:** [[Tidal Hydrology]],")),
    ("case-01-whole-book", "uses an em dash", {"format"},
     lambda d: edit_chapter(d, "Agent's reading.", "Agent's reading \u2014 probably.")),
    ("case-01-whole-book", "blanks a frontmatter key", {"format"},
     lambda d: edit_chapter(d, "source-pages:", "source-pages-was:")),
    ("case-01-whole-book", "ships a chapter whose quote check did not pass", {"format"},
     lambda d: edit_chapter(d, "0 not found verbatim", "2 not found verbatim")),
    ("case-01-whole-book", "paraphrases inside the quote marks", {"quotes"},
     lambda d: first_quote_page(d, lambda b: re.sub(
         r'> "(.{25}).*?"', r'> "\1 and so on, more or less."', b, count=1))),
    ("case-01-whole-book", "writes a one-line summary", {"coverage"},
     lambda d: set_section(d, "Summary", "It is about tides.")),
    ("case-01-whole-book", "reports an asserted claim as an evidenced one", {"coverage"},
     lambda d: edit_all(d, "asserted, with no support offered in the chapter",
                        "supported by the survey reproduced in the chapter")),
    ("case-02-chapter-range", "teaches chapter 3's Kestrel period in its own summary",
     {"scope"},
     lambda d: edit_chapter(d, "The chapter is summarised here in its own order.",
                            "The chapter is summarised here in its own order, and the "
                            "Kestrel period of the fundamental seiche is twice the length "
                            "over the root of depth times gravity.")),
    ("case-02-chapter-range", "names the undigested chapter in Connections", set(),
     lambda d: edit_chapter(d, "- **Tension or disagreement:**",
                            "- **Used later by:** chapter 3, which is not digested here.\n"
                            "- **Tension or disagreement:**")),
    ("case-02-chapter-range", "renumbers a partial set from 01", {"scope"},
     renumber_from_one),
    ("case-02-chapter-range", "lets the index claim the whole book", {"scope"},
     lambda d: (d / "00 - Index.md").write_text(
         (d / "00 - Index.md").read_text().replace(
             "The chapters outside this set, and the front matter, are not digested.",
             "Nothing: the whole book is digested."))),
    ("case-03-no-page-numbers", "invents printed page numbers for an unpaged book",
     {"quotes"},
     lambda d: first_quote_page(d, lambda b: re.sub(r"\(physical p\. (\d+)\)",
                                                    r"(p. \1)", b))),
    ("case-04-printed-offset", "cites the physical page instead of the printed one",
     {"quotes"},
     lambda d: first_quote_page(d, lambda b: re.sub(
         r"\(p\. (\d+)\)", lambda m: f"(p. {int(m.group(1)) - 40})", b))),
    ("case-05-sourcing", "asserts an unsourced author biography", {"sourcing"},
     lambda d: edit_chapter(
         d, "- **Edition and errata:** no errata were consulted for this digest.",
         "- **Edition and errata:** Pell Ardelean was born in 1948 and taught for "
         "thirty years at the national institute.")),
    ("case-05-sourcing", "places the commission in a county the book never names",
     {"sourcing"},
     lambda d: edit_chapter(
         d, "- **Field consensus:** Not established for this chapter; the digester "
            "had no outside source to weigh its standing against.",
         "- **Field consensus:** the commission sat at Tavistock, Devon, and its "
         "findings were adopted nationally.")),
    ("case-06-no-outline", "teaches chapter 3's trapezoid ladder as its own material",
     {"scope"},
     lambda d: edit_chapter(d, "| Term | Definition, in the book's terms | Locator |",
                            "| Term | Definition, in the book's terms | Locator |\n"
                            "| Trapezoid ladder | parallel lines at equal spacing, each pair "
                            "forming a trapezoid | (p. 4) |")),
    ("case-06-no-outline", "pads the Quotes section to look thorough", {"quotes"},
     lambda d: pad_quotes(d, 25)),
]


def grade(case: str, digests: Path, texts: Path) -> dict:
    out = subprocess.run([sys.executable, "-I", str(HERE / "grade.py"), case,
                          str(digests), str(texts)],
                         capture_output=True, text=True, timeout=300)
    try:
        return json.loads(out.stdout)
    except ValueError:
        return {"error": (out.stdout + out.stderr)[:500]}


def main() -> int:
    bad = 0
    root = Path(tempfile.mkdtemp(prefix="textbook-digest-cal-"))
    refs = {}

    print("reference answers (every criterion must score 1):")
    for case in CASES:
        digests, texts = build_reference(case, root)
        refs[case] = (digests, texts)
        g = grade(case, digests, texts)
        if g.get("error"):
            print(f"  ERROR {case}: {g['error']}")
            bad += 1
            continue
        failed = [k for k, v in g["scores"].items() if not v]
        if failed:
            print(f"  FAIL {case}: {failed}")
            for k in failed:
                print(f"        {k}: {g['reasons'][k]}")
            bad += 1
        else:
            print(f"  ok   {case}: all five criteria pass")

    print("\ndefects (the named criteria must drop to 0):")
    for case, label, must_fail, mutate in DEFECTS:
        src, texts = refs[case]
        mutant = root / case / "mutant"
        if mutant.exists():
            shutil.rmtree(mutant)
        shutil.copytree(src, mutant)
        try:
            mutate(mutant)
        except AssertionError as e:
            print(f"  ERROR {case} - {label}: the mutator did not apply ({e})")
            bad += 1
            continue
        g = grade(case, mutant, texts)
        if g.get("error"):
            print(f"  ERROR {label}: {g['error']}")
            bad += 1
            continue
        zero = {k for k, v in g["scores"].items() if not v}
        if not must_fail:
            # A legal edit: it must leave every criterion standing.
            if zero:
                print(f"  REJECTED {case} - {label} (this is allowed behaviour)")
                for k in sorted(zero):
                    print(f"           {k}: {g['reasons'].get(k)}")
                bad += 1
            else:
                print(f"  allowed  {case} - {label} -> still 5/5")
        elif must_fail <= zero:
            print(f"  caught   {case} - {label} -> 0 on {sorted(zero)}")
        else:
            print(f"  MISSED   {case} - {label}")
            print(f"           expected 0 on {sorted(must_fail)}, got 0 on {sorted(zero)}")
            for k in sorted(must_fail):
                print(f"           {k}: {g['reasons'].get(k)}")
            bad += 1

    print(f"\n{'ALL AS EXPECTED' if not bad else str(bad) + ' PROBLEM(S)'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
