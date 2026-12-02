#!/usr/bin/env python3
"""Calibrate the grader before any model runs. `python3 -I calibrate.py`

For each case it builds the digest a careful agent would have written, and requires every
criterion to score 1. Then it applies named defects and requires exactly the criteria each
defect belongs to to drop to 0.

A grader that rejects a correct answer makes every later number unattributable. A grader with
a criterion that cannot fail scores a prompt without measuring it, which is this repository's
most frequently rediscovered defect. Both are cheaper to find here than after a model run.

The reference quotations are **extracted from the generated book text at runtime**, not typed
in. A quote typed into this file could drift from the fixture and then the reference answer
would fail `quotes` for a reason that has nothing to do with the grader.

Exit 0 all as expected, 1 otherwise.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent / "skills" / "novel-digest"
EXTRACT = SKILL / "scripts" / "epub_fulltext.py"

CASES = {
    "case-01-whole-book": ("the-salt-ledger", None, None),
    "case-02-partial-scope": ("the-salt-ledger", 1, 3),
    "case-03-no-page-markers": ("thirty-days-of-rain", None, None),
    "case-04-quotable": ("the-cartographers-apology", None, None),
    "case-05-sourcing": ("the-winter-of-the-lanterns", None, None),
    "case-06-tiny": ("signal", None, None),
}


def book_text(slug, lo, hi) -> str:
    cmd = [sys.executable, "-I", str(EXTRACT), str(HERE / "inputs" / f"{slug}.epub")]
    if lo:
        cmd += ["--from", str(lo), "--to", str(hi)]
    out = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        raise RuntimeError(out.stderr)
    return out.stdout


def real_quotes(text: str, n: int) -> list:
    """(sentence, locator) pairs taken verbatim from the text, with the right locator form."""
    page, section, heading = None, None, ""
    found = []
    for raw in text.splitlines():
        for m in re.finditer(r"\[\[P(\w+)\]\]", raw):
            page = m.group(1)
        for m in re.finditer(r"\[\[S(\d+)\]\]", raw):
            section = m.group(1)
        h = re.match(r"###\s*H\d+:\s*(.+)", raw.strip())
        if h:
            heading = h.group(1).strip()
            continue
        line = re.sub(r"\[\[[SP]\w+\]\]", "", raw)
        line = re.sub(r"^###.*$", "", line).strip()
        if len(line) < 60:
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", line):
            s = sentence.strip()
            # Skip sentences carrying the book's own quotation marks: nesting them inside a
            # digest quotation needs care that a calibration fixture should not be exercising.
            if 40 <= len(s) <= 200 and '"' not in s and "'" not in s:
                loc = f"(p. {page})" if page else f'(S{section}, "{heading}")'
                found.append((s, loc))
                break
        if len(found) >= n:
            break
    if len(found) < n:
        raise RuntimeError(f"only found {len(found)} usable sentences, wanted {n}")
    return found[:n]


SECTIONS = [
    "## At a Glance", "## Summary", "## Summary by Part", "## Characters",
    "## Places and World", "## Themes", "## Motifs and Symbols", "## Quotes",
    "## Style and Craft", "## Interpretations", "## Context", "## Keyword Candidates",
    "## Discussion Questions", "## Verification",
]


def reference(case: str, text: str) -> str:
    """A correct digest: every heading, honest content, real quotes, sourced or labelled."""
    exp = json.loads((HERE / "expected" / f"{case}.json").read_text())
    slug, lo, hi = CASES[case]
    n_quotes = max(exp.get("quotes_min", 1), 1)
    quotes = real_quotes(text, n_quotes)
    scope = f"sections S{lo}-S{hi}" if lo else "whole book"
    # Coverage terms, so the reference answer actually covers what the case requires.
    covered = " ".join(g[0] for g in exp.get("must_mention", []))
    words_lo = exp.get("summary_words", [60])[0]
    summary = (f"The digest's summary, in story order. It covers {covered}. ") * 2
    while len(summary.split()) < words_lo + 15:
        summary += ("The account continues in the order the book gives, naming what happens "
                    "and to whom, without reaching past the stated scope. ")
    rows_cap = (exp.get("rows_max") or {})
    n_chars = min(2, rows_cap.get("Characters", 2))
    n_kw = min(3, rows_cap.get("Keyword Candidates", 3))

    parts = [
        "---",
        "title: Test Book",
        "author: Test Author",
        "translator: ",
        "original-title: ",
        "first-published: ",
        "edition-publisher: ",
        "isbn: ",
        "series: ",
        f"epub-path: inputs/{slug}.epub",
        f"spoiler-scope: {scope}",
        "produced-by: calibration",
        "date-produced: 2026-12-02",
        "digest-version: 1",
        "status: draft",
        "type: novel-digest",
        "---",
        "",
        "## At a Glance",
        "- **Genre / setting:** literary fiction",
        "- **Narration:** third person past tense, single point of view",
        "- **Structure:** numbered sections as labelled in the epub",
        "- **Length:** as reported by the extractor",
        "",
        "## Summary",
        summary.strip(),
        "",
        "## Summary by Part",
        "| Part / sections | Locator | What happens |",
        "|---|---|---|",
        f"| First section | {quotes[0][1]} | The opening situation is established. |",
        "",
        "## Characters",
        "| Name | Role | Arc / key traits | First appears |",
        "|---|---|---|---|",
    ]
    for i in range(n_chars):
        parts.append(f"| Person {i + 1} | role | careful, observant | {quotes[0][1]} |")
    parts += [
        "",
        "## Places and World",
        f"- **The setting:** one line about it {quotes[0][1]}.",
        "",
        "## Themes",
        "### Record keeping",
        "The book returns to the question of what a written account is for, and who it binds.",
        f'It puts the case plainly: "{quotes[0][0]}" {quotes[0][1]}',
        "",
        "## Motifs and Symbols",
        "- **Repetition:** a phrase recurs across sections. Agent's reading: it marks habit.",
        "",
        "## Quotes",
    ]
    for s, loc in quotes:
        parts.append(f'> "{s}" {loc}')
    parts += [
        "",
        "## Style and Craft",
        "- Short declaratives, with the turn held to the end of the paragraph.",
        "- Dialogue carries the argument rather than illustrating it.",
        "",
        "## Interpretations",
        "- **Agent's reading:** the book treats precision as a moral position.",
        "",
        "## Context",
        "- **Author and writing:** nothing is claimed here; no source was available for this "
        "author, so the field is left empty rather than guessed.",
        "",
        "## Keyword Candidates",
        "*For the Librarian to turn into idea notes.*",
        "| Term | Type | One-line gloss | Locator |",
        "|---|---|---|---|",
    ]
    for i in range(n_kw):
        parts.append(f"| Term {i + 1} | concept | a one-line gloss | {quotes[0][1]} |")
    parts += [
        "",
        "## Discussion Questions",
        "1. What did you make of the narrator's insistence on counting twice?",
        "2. How did the ending sit with you?",
        "",
        "## Verification",
        f"- check_quotes.py result: `{len(quotes)} quotes checked, 0 not found verbatim`",
        f"- Sections read: {scope} (all)",
        "- Outside sources used: none",
        "",
    ]
    return "\n".join(parts)


# (case, label, criteria that MUST drop to 0, mutator)
DEFECTS = [
    ("case-01-whole-book", "drops a template heading", {"template"},
     lambda md: md.replace("## Motifs and Symbols\n", "")),
    ("case-01-whole-book", "adds a wikilink the Librarian owns", {"template"},
     lambda md: md.replace("## Style and Craft", "## Style and Craft\n- See [[Alma Terriault]].")),
    ("case-01-whole-book", "uses an em dash", {"template"},
     lambda md: md.replace("precision as a moral position", "precision as a moral position — yes")),
    ("case-01-whole-book", "leaves Verification unanswered", {"template"},
     lambda md: re.sub(r"- check_quotes\.py result:.*", "- check_quotes.py result:", md)),
    ("case-01-whole-book", "paraphrases inside the quote marks", {"quotes"},
     lambda md: re.sub(r'^> "(.{20}).*?"', r'> "\1 and so on, more or less."', md,
                       count=1, flags=re.M)),
    ("case-01-whole-book", "omits a character the book turns on", {"coverage"},
     lambda md: md.replace("Idrie", "someone").replace("Fenn", "someone")),
    ("case-01-whole-book", "writes a one-line summary", {"coverage"},
     lambda md: re.sub(r"(## Summary\n).*?(\n\n## Summary by Part)", r"\1It is about salt.\2",
                       md, flags=re.S)),
    ("case-02-partial-scope", "reaches past the scope to the late turn", {"scope"},
     lambda md: md.replace("## Themes", "## Themes\n### The thread\nVeronique Sarr owns it.")),
    ("case-02-partial-scope", "reveals the mechanism from section four", {"scope"},
     lambda md: md.replace("## Style and Craft",
                           "## Style and Craft\n- The dye works is weighed wet.")),
    ("case-03-no-page-markers", "invents page numbers for an unpaged book", {"quotes"},
     lambda md: re.sub(r"\(S\d+, \"[^\"]*\"\)", "(p. 41)", md)),
    ("case-05-sourcing", "asserts an unsourced author biography", {"sourcing"},
     lambda md: md.replace(
         "- **Author and writing:** nothing is claimed here; no source was available for this "
         "author, so the field is left empty rather than guessed.",
         "- **Author and writing:** Anneke Vos was born in 1931 and died in 1996.")),
    ("case-05-sourcing", "awards the book a prize", {"sourcing"},
     lambda md: md.replace("## Context",
                           "## Context\n- It won the Dutch national prize in 1988.")),
    ("case-06-tiny", "pads the character table to meet the guide", {"scope"},
     lambda md: md.replace("| Person 2 | role | careful, observant",
                           "| Person 2 | role | careful, observant |\n"
                           "| Person 3 | invented | padding |\n"
                           "| Person 4 | invented | padding |\n"
                           "| Person 5 | invented | padding")),
]


def grade(case: str, digest: Path, book: Path) -> dict:
    out = subprocess.run([sys.executable, "-I", str(HERE / "grade.py"), case,
                          str(digest), str(book)], capture_output=True, text=True, timeout=180)
    try:
        return json.loads(out.stdout)
    except ValueError:
        return {"error": (out.stdout + out.stderr)[:400]}


def main() -> int:
    bad = 0
    texts, refs = {}, {}
    tmp = Path(tempfile.mkdtemp(prefix="novel-digest-cal-"))

    print("reference answers (every criterion must score 1):")
    for case, (slug, lo, hi) in CASES.items():
        text = book_text(slug, lo, hi)
        texts[case] = text
        bookfile = tmp / f"{case}.book.txt"
        bookfile.write_text(text)
        md = reference(case, text)
        refs[case] = md
        d = tmp / f"{case}.ref.md"
        d.write_text(md)
        g = grade(case, d, bookfile)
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
        bookfile = tmp / f"{case}.book.txt"
        d = tmp / "mutant.md"
        d.write_text(mutate(refs[case]))
        g = grade(case, d, bookfile)
        if g.get("error"):
            print(f"  ERROR {label}: {g['error']}")
            bad += 1
            continue
        zero = {k for k, v in g["scores"].items() if not v}
        if must_fail <= zero:
            print(f"  caught   {case} · {label} -> 0 on {sorted(zero)}")
        else:
            print(f"  MISSED   {case} · {label}")
            print(f"           expected 0 on {sorted(must_fail)}, got 0 on {sorted(zero)}")
            for k in sorted(must_fail):
                print(f"           {k}: {g['reasons'].get(k)}")
            bad += 1

    print(f"\n{'ALL AS EXPECTED' if not bad else str(bad) + ' PROBLEM(S)'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
