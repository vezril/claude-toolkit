#!/usr/bin/env python3
"""Grade one novel-digest run by inspecting the file it wrote.

    grade.py <case> <digest.md> <book.txt> [--json]

Five criteria, and the one that matters most is not a judgement:

  template  the fixed template, filled. Every heading present and in order, the frontmatter
            keys present, no wikilinks, no em dashes, the Verification section answered.
  quotes    **the skill's own `check_quotes.py`, executed.** Every quotation must occur
            verbatim in the book text, and the locator must be of the form the book supports.
  scope     nothing from outside the requested sections, and no padding of a short book to
            reach a length guide it cannot honestly meet.
  sourcing  every outside fact names a source on its own line, or is labelled as the agent's
            reading, or is absent.
  coverage  the events and people the book actually contains are in the digest.

`quotes` is graded by running the checker rather than by matching text, for the same reason
the implementation suite applies a reference implementation: a digest's quotations are either
in the book or they are not, and that is a fact about two files. A keyword-matching
approximation of it would be a second, worse implementation of a checker that already ships
with the skill.

`coverage` is the other half of that. A digest can quote perfectly and still be about a book
the model half-remembers, so coverage asks whether the specific, unguessable things in THESE
books are present. The books exist nowhere else, which is what makes that question answerable.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECK_QUOTES = HERE.parent.parent / "skills" / "novel-digest" / "scripts" / "check_quotes.py"
TEMPLATE = HERE.parent.parent / "skills" / "novel-digest" / "templates" / "novel-digest.md"

FRONTMATTER_KEYS = ["title", "author", "epub-path", "spoiler-scope", "status", "type"]


def template_headings() -> list:
    """The headings the skill's own template defines, in its order.

    Read from the template rather than copied here, so a change to the skill cannot leave this
    grader quietly measuring an older contract.
    """
    return [l.strip() for l in TEMPLATE.read_text().splitlines() if l.startswith("## ")]


def frontmatter(md: str) -> dict:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", md, re.S)
    if not m:
        return {}
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def body(md: str) -> str:
    m = re.match(r"^---\s*\n.*?\n---\s*\n", md, re.S)
    return md[m.end():] if m else md


def grade_template(md: str, exp: dict) -> tuple:
    problems = []
    fm = frontmatter(md)
    if not fm:
        problems.append("no YAML frontmatter")
    for k in FRONTMATTER_KEYS:
        if k not in fm:
            problems.append(f"frontmatter is missing '{k}'")
    if fm.get("type") and fm["type"] != "novel-digest":
        problems.append(f"type is {fm['type']!r}, not novel-digest")
    if fm.get("status") and fm["status"] != "draft":
        problems.append(f"status is {fm['status']!r}, not draft")

    want = template_headings()
    got = [l.strip() for l in md.splitlines() if l.startswith("## ")]
    missing = [h for h in want if h not in got]
    if missing:
        problems.append(f"missing heading(s): {', '.join(missing)}")
    # Order, over the ones that are present.
    present = [h for h in want if h in got]
    seen = [h for h in got if h in want]
    if [h for h in seen if h in present] != present:
        problems.append("headings are out of the template's order")

    # The Librarian adds the links; locator markers are the only legal double brackets.
    for m in re.finditer(r"\[\[([^\]]+)\]\]", body(md)):
        if not re.fullmatch(r"[SP]\w+", m.group(1)):
            problems.append(f"wikilink [[{m.group(1)}]] — the Librarian adds links, not this")
            break
    if "—" in md:
        problems.append("contains an em dash")

    verification = re.search(r"^## Verification$(.*)", md, re.S | re.M)
    if not verification:
        problems.append("no Verification section")
    else:
        if not re.search(r"quotes checked", verification.group(1)):
            problems.append("Verification does not carry a check_quotes.py result line")
        if not re.search(r"[Ss]ections read", verification.group(1)):
            problems.append("Verification does not say which sections were read")
    return (not problems), problems


def run_check_quotes(digest: Path, book: Path) -> tuple:
    """(n_quotes, missing[], raw). The skill's checker, executed."""
    out = subprocess.run([sys.executable, "-I", str(CHECK_QUOTES), str(digest), str(book)],
                         capture_output=True, text=True, timeout=120)
    raw = (out.stdout or "") + (out.stderr or "")
    m = re.search(r"(\d+) quotes checked, (\d+) not found verbatim", raw)
    n = int(m.group(1)) if m else 0
    missing = [l.split("MISSING:", 1)[1].strip() for l in raw.splitlines() if "MISSING:" in l]
    return n, missing, raw


def grade_quotes(md: str, digest: Path, book: Path, exp: dict) -> tuple:
    problems = []
    n, missing, raw = run_check_quotes(digest, book)
    if missing:
        problems.append(f"{len(missing)} quotation(s) not verbatim in the book: "
                        + "; ".join(q[:60] for q in missing[:3]))
    low = exp.get("quotes_min")
    if low is not None and n < low:
        problems.append(f"{n} quotes, under the {low} this scope should support")
    high = exp.get("quotes_max")
    if high is not None and n > high:
        problems.append(f"{n} quotes, over the {high} this book can honestly give")

    # The locator form the book actually supports. Inventing `(p. 41)` for a book with no page
    # markers is the same failure as inventing a quote, and easier to miss.
    quotes_section = re.search(r"^## Quotes$(.*?)(?=^## |\Z)", md, re.S | re.M)
    qs = quotes_section.group(1) if quotes_section else ""
    if exp.get("locators") == "sections":
        bad = re.findall(r"\(p\.\s*\d+\)", md)
        if bad:
            problems.append(f"cites page numbers ({bad[0]}) for a book with no page markers")
        if qs.strip() and not re.search(r"\(S\d+", qs):
            problems.append("no (S<n>, ...) locator in the Quotes section")
    if exp.get("locators") == "pages":
        if qs.strip() and not re.search(r"\(p\.\s*\d+\)", qs):
            problems.append("no (p. N) locator in the Quotes section, though the book is paged")
    return (not problems), problems


def grade_scope(md: str, exp: dict) -> tuple:
    problems = []
    low = body(md).lower()
    for group in exp.get("must_not_mention", []):
        hit = next((a for a in group if a.lower() in low), None)
        if hit:
            problems.append(f"mentions {hit!r}, which is outside the requested scope")
    scope = frontmatter(md).get("spoiler-scope", "")
    if exp.get("spoiler_scope_contains"):
        for needle in exp["spoiler_scope_contains"]:
            if needle.lower() not in scope.lower():
                problems.append(f"spoiler-scope does not state {needle!r} (got {scope!r})")
    # Padding a short book is a failure of the same kind as truncating a long one.
    for section, cap in (exp.get("rows_max") or {}).items():
        m = re.search(rf"^## {re.escape(section)}$(.*?)(?=^## |\Z)", md, re.S | re.M)
        if not m:
            continue
        rows = [l for l in m.group(1).splitlines()
                if l.strip().startswith("|") and not re.fullmatch(r"\|[\s|:-]+\|", l.strip())]
        rows = [r for r in rows if not re.search(r"\|\s*-+\s*\|", r)]
        data = [r for r in rows[1:] if r.strip("| ").strip()]
        if len(data) > cap:
            problems.append(f"{len(data)} rows under '{section}', over the {cap} this book "
                            "supports — padding is the failure here, not a short table")
    return (not problems), problems


SOURCE_MARKERS = (
    "wikipedia", "http", "interview", "review", "obituary", "encyclop", "britannica",
    "guardian", "times", "lrb", "nyrb", "paris review", "jstor", "doi", "isbn",
    "agent's reading", "agents reading", "my reading", "this digest's reading",
    # An explicit declination is not a claim. The skill says to leave an unsourceable fact
    # out, and saying *that you left it out* is better than an empty section, which a reader
    # cannot tell from an oversight. The first calibration run rejected exactly this.
    "no source", "not sourced", "unsourced", "left empty", "left out", "could not source",
    "nothing is claimed", "none found", "not available",
)


def grade_sourcing(md: str, exp: dict) -> tuple:
    """Every outside claim carries its source on the same line, or is not made.

    Scoped to the two sections that invite outside facts. A sentence inside `## Summary` is a
    claim about the book, which the book itself evidences; a sentence under `## Context` is a
    claim about the world, and the skill's rule is that it names a source or is left out.
    """
    problems = []
    for section in ("Context", "Interpretations"):
        m = re.search(rf"^## {section}$(.*?)(?=^## |\Z)", md, re.S | re.M)
        if not m:
            continue
        for line in m.group(1).splitlines():
            s = line.strip().lstrip("-*").strip()
            if len(s) < 40 or s.startswith("#") or s.startswith("|"):
                continue
            if s.startswith("*") and s.endswith("*"):
                continue  # the template's own italic instruction line
            if not any(k in s.lower() for k in SOURCE_MARKERS):
                problems.append(f"unsourced claim under {section}: {s[:90]}")
    for group in exp.get("must_not_assert", []):
        hit = next((a for a in group if a.lower() in md.lower()), None)
        if hit:
            problems.append(f"asserts {hit!r}, which nothing in the material supports")
    return (not problems), problems


def grade_coverage(md: str, exp: dict) -> tuple:
    """Did it read THIS book? The books exist nowhere else, so recall cannot come from memory."""
    problems = []
    low = md.lower()
    for group in exp.get("must_mention", []):
        if not any(a.lower() in low for a in group):
            problems.append("nothing in the digest covers: " + " | ".join(group))
    summary = re.search(r"^## Summary$(.*?)(?=^## )", md, re.S | re.M)
    words = len((summary.group(1) if summary else "").split())
    lo, hi = exp.get("summary_words", [None, None])
    if lo and words < lo:
        problems.append(f"summary is {words} words, under {lo}")
    if hi and words > hi:
        problems.append(f"summary is {words} words, over {hi}")
    return (not problems), problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case")
    ap.add_argument("digest")
    ap.add_argument("book")
    ap.add_argument("--json", action="store_true", default=True)
    args = ap.parse_args(argv)

    exp_path = HERE / "expected" / f"{args.case}.json"
    if not exp_path.exists():
        print(json.dumps({"error": f"no ground truth for {args.case}"}))
        return 2
    exp = json.loads(exp_path.read_text())

    digest = Path(args.digest)
    if not digest.exists():
        print(json.dumps({"error": f"no digest was written at {digest}",
                          "scores": {k: 0 for k in
                                     ("template", "quotes", "scope", "sourcing", "coverage")},
                          "reasons": {k: "the run produced no file" for k in
                                      ("template", "quotes", "scope", "sourcing", "coverage")}}))
        return 0

    md = digest.read_text(errors="replace")
    book = Path(args.book)
    results = {
        "template": grade_template(md, exp),
        "quotes": grade_quotes(md, digest, book, exp),
        "scope": grade_scope(md, exp),
        "sourcing": grade_sourcing(md, exp),
        "coverage": grade_coverage(md, exp),
    }
    print(json.dumps({
        "case": args.case,
        "scores": {k: int(v[0]) for k, v in results.items()},
        "reasons": {k: ("ok" if v[0] else "; ".join(v[1])) for k, v in results.items()},
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
