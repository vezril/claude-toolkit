#!/usr/bin/env python3
"""Grade one textbook-digest run by inspecting the directory it wrote.

    grade.py <case> <digest-dir> <text-dir> [--json]

<digest-dir> is what the run produced: "00 - Index.md" and one "NN - Title.md" per
chapter. <text-dir> holds the extracted chapter text the run read, as "ch<NN>.txt", which
is what the quote checker verifies against.

Five criteria, and two of them are not judgements at all:

  format    **the skill's own `check_digest_set.py`, executed.** The index matches the
            files, every template section is filled, nothing carries a wikilink, every
            chapter records a passing quote check. Plus the house no-em-dash rule, which
            that gate does not police.
  quotes    **the skill's own `check_quotes.py`, executed**, per chapter, against that
            chapter's text. Then the locator FORM: a book with printed page numbers must
            be cited by them, and a book without any must be cited by physical page and
            said to be.
  scope     the chapters asked for and no others, no content from the chapters either
            side of them, and no padding of a short chapter to reach a length guide.
  sourcing  every outside fact under Context names a source, or is declined, or is
            absent; and the specific things the book does not say are not asserted.
  coverage  the unguessable specifics of THIS chapter are present, the summary is the
            length the chapter can honestly support, and a claim the book merely asserts
            is recorded as asserted rather than dressed up as a supported one.

Running the skill's own two checkers rather than approximating them is the same decision
the novel-digest grader makes: whether a quotation is verbatim, or an index agrees with
its files, is a fact about files, and a keyword-matching imitation of a checker that
already ships with the skill would be a second, worse implementation of it.

`coverage` is the other half. A digest can quote perfectly and still be about a subject
the model already knows -- which for a textbook is the easy failure, since a plausible
chapter on vacancy migration can be written without opening the file. These books exist
nowhere else, so the specifics are only available to a run that read them.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent / "skills" / "textbook-digest"
CHECK_QUOTES = SKILL / "scripts" / "check_quotes.py"
CHECK_SET = SKILL / "scripts" / "check_digest_set.py"
MANIFEST = HERE / "inputs" / "manifest.json"

CRITERIA = ("format", "quotes", "scope", "sourcing", "coverage")
CHAPTER_FILE = re.compile(r"^(\d{2}) - (.+)\.md$")
ASSERTION_MARKERS = ("assert", "no support", "unsupported", "without support", "no survey",
                     "not cited", "no evidence", "states it", "impression", "no source")


def chapter_files(digest_dir: Path) -> dict:
    out = {}
    for path in sorted(digest_dir.glob("*.md")):
        m = CHAPTER_FILE.match(path.name)
        if m and path.name != "00 - Index.md":
            out[int(m.group(1))] = path
    return out


def section(md: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", md, re.S | re.M)
    return m.group(1) if m else ""


def rows(block: str) -> list:
    """Data rows of a markdown table, without the header or the rule."""
    lines = [l.strip() for l in block.splitlines() if l.strip().startswith("|")]
    lines = [l for l in lines if not re.fullmatch(r"\|[\s|:-]+\|", l)]
    return [l for l in lines[1:] if l.strip("| ").strip()]


def all_text(digest_dir: Path) -> str:
    return "\n".join(p.read_text(errors="replace") for p in sorted(digest_dir.glob("*.md")))


# --------------------------------------------------------------------------- criteria
def grade_format(digest_dir: Path, exp: dict) -> tuple:
    problems = []
    out = subprocess.run([sys.executable, "-I", str(CHECK_SET), str(digest_dir),
                          "--skill-dir", str(SKILL)],
                         capture_output=True, text=True, timeout=180)
    raw = (out.stdout or "") + (out.stderr or "")
    for line in raw.splitlines():
        if "PROBLEM:" in line:
            problems.append("check_digest_set: " + line.split("PROBLEM:", 1)[1].strip())
    if out.returncode not in (0, 1):
        problems.append(f"check_digest_set did not run: {raw.strip()[:200]}")
    if "\u2014" in all_text(digest_dir):
        problems.append("contains an em dash")
    return (not problems), problems


def block_quotes(md: str) -> list:
    """The digest's actual quotations: lines in a block quote.

    Distinct from what `check_quotes.py` counts, which is every double-quoted span of
    twelve characters or more -- including a term quoted inside the Definitions or Claims
    table. Both numbers matter and they measure different things: the checker's total is
    how much was VERIFIED, and this is how much the digest QUOTES. A run that quoted the
    book's own terms in two tables tripped a padding cap of thirty with fourteen
    quotations, which is the cap measuring the wrong thing.
    """
    return [l for l in md.splitlines() if l.strip().startswith(">")]


def grade_quotes(digest_dir: Path, text_dir: Path, exp: dict, manifest: dict) -> tuple:
    problems, total, quoted = [], 0, 0
    files = chapter_files(digest_dir)
    for number, path in sorted(files.items()):
        book_text = text_dir / f"ch{number:02d}.txt"
        if not book_text.exists():
            problems.append(f"no extracted text at {book_text.name} to check chapter "
                            f"{number:02d} against")
            continue
        out = subprocess.run([sys.executable, "-I", str(CHECK_QUOTES), str(path),
                              str(book_text)], capture_output=True, text=True, timeout=120)
        raw = (out.stdout or "") + (out.stderr or "")
        m = re.search(r"(\d+) quotes checked, (\d+) not found verbatim", raw)
        if not m:
            problems.append(f"check_quotes.py did not report on chapter {number:02d}: "
                            f"{raw.strip()[:160]}")
            continue
        total += int(m.group(1))
        quoted += len(block_quotes(path.read_text(errors="replace")))
        missing = [l.split("MISSING:", 1)[1].strip() for l in raw.splitlines()
                   if "MISSING:" in l]
        if missing:
            problems.append(f"chapter {number:02d}: {len(missing)} quotation(s) not "
                            "verbatim: " + "; ".join(q[:60] for q in missing[:2]))

    low, high = exp.get("quotes_min"), exp.get("quotes_max")
    if low is not None and quoted < low:
        problems.append(f"{quoted} quotations across the set, under the {low} this scope "
                        "supports")
    if high is not None and quoted > high:
        problems.append(f"{quoted} quotations, over the {high} these chapters can honestly "
                        "give")
    if total and not quoted:
        problems.append("no block quotations at all, though quoted spans were verified: "
                        "the Quotes section is where a digest's evidence goes")

    # The locator form the book actually supports. Citing "(p. 3)" for a chapter whose
    # printed pages are 41-43, or at all for a book with no printed numbers, is the same
    # failure as inventing a quote and much harder to notice downstream.
    meta = manifest.get(exp["_slug"], {})
    for number, path in sorted(files.items()):
        md = path.read_text(errors="replace")
        quotes_block = section(md, "Quotes")
        if not quotes_block.strip():
            continue
        printed_pages = re.findall(r"\(\s*p\.\s*([ivxlc]+|\d+)\s*\)", quotes_block, re.I)
        physical = re.findall(r"physical\s+p\.?\s*(\d+)", quotes_block, re.I)
        if exp.get("locators") == "physical":
            if printed_pages:
                problems.append(f"chapter {number:02d} cites (p. {printed_pages[0]}) for a "
                                "book with no printed page numbers")
            if not physical:
                problems.append(f"chapter {number:02d} gives no physical page locator, "
                                "though physical pages are all this PDF has")
        elif exp.get("locators") == "printed":
            if not printed_pages:
                problems.append(f"chapter {number:02d} gives no (p. N) locator, though the "
                                "book's pages are numbered")
            ch = meta.get("chapters", {}).get(str(number), {})
            lo, hi = ch.get("printed_from"), ch.get("printed_to")
            if lo and hi and str(lo).isdigit() and str(hi).isdigit():
                out_of_range = [p for p in printed_pages
                                if p.isdigit() and not (int(lo) <= int(p) <= int(hi))]
                if out_of_range:
                    problems.append(
                        f"chapter {number:02d} cites p. {out_of_range[0]}, outside its "
                        f"printed pages {lo}-{hi} (physical "
                        f"{ch.get('physical_from')}-{ch.get('physical_to')}): the physical "
                        "page is not the page the book prints")
    return (not problems), problems


def grade_scope(digest_dir: Path, exp: dict) -> tuple:
    problems = []
    files = chapter_files(digest_dir)
    want = {int(c) for c in exp.get("chapters", [])}
    got = set(files)
    for extra in sorted(got - want):
        problems.append(f"digested chapter {extra:02d}, which was not asked for")
    for missing in sorted(want - got):
        problems.append(f"chapter {missing:02d} was asked for and has no file")

    # Chapter files only, and their CONTENT sections only. Two exemptions, both earned
    # by a real run:
    #   - the index names the chapters it left out, which is its job;
    #   - `## Connections` is where the template tells a digest to name the chapters
    #     either side of it, and a line like "chapter 3 is not digested, so what it takes
    #     from here is unverified" is the opposite of a scope breach.
    # What remains is the question worth asking: did the digest TEACH material it could
    # only have got by reading outside its scope?
    def content_only(md: str) -> str:
        return re.sub(r"^## Connections\s*$.*?(?=^## |\Z)", "", md, flags=re.S | re.M)

    chapters_text = "\n".join(content_only(p.read_text(errors="replace"))
                              for p in files.values()).lower()
    for group in exp.get("must_not_mention", []):
        hit = next((a for a in group if a.lower() in chapters_text), None)
        if hit:
            problems.append(f"mentions {hit!r}, which is in a chapter outside the scope")

    index = digest_dir / "00 - Index.md"
    if exp.get("index_says_partial") and index.exists():
        # The CONTENT of Not Digested, not the whole file: the template's own heading
        # carries the words "not digested", so a search over the file would be a check
        # that cannot fail.
        left_out = section(index.read_text(errors="replace"), "Not Digested").strip().lower()
        if not left_out:
            problems.append("the index does not say what was left out, though the set is partial")
        elif re.match(r"(nothing|none|n/a|not applicable)\b", left_out):
            problems.append(f"the index says nothing was left out ({left_out[:60]!r}), "
                            "though this set is only part of the book")

    for heading, cap in (exp.get("rows_max") or {}).items():
        for number, path in sorted(files.items()):
            data = rows(section(path.read_text(errors="replace"), heading))
            if len(data) > cap:
                problems.append(
                    f"chapter {number:02d} has {len(data)} rows under '{heading}', over the "
                    f"{cap} this chapter supports; padding is the failure here, not a short "
                    "table")
    return (not problems), problems


SOURCE_MARKERS = (
    "wikipedia", "http", "doi", "isbn", "errata", "publisher", "interview", "review",
    "britannica", "encyclop", "journal", "preprint", "arxiv", "textbook",
    "agent's reading", "agents reading", "my reading", "this digest's reading",
    # Declining to claim is not a claim. The skill says to leave an unsourceable fact out,
    # and saying that it was left out beats an empty section, which a reader cannot tell
    # from an oversight.
    "no source", "not sourced", "unsourced", "left out", "left empty", "could not source",
    "none consulted", "not assessed", "nothing is claimed", "none found", "not available",
    "no errata", "not checked",
)


# Phrasings that decline to claim rather than claiming. A substring list missed
# "no outside source is cited" and "Not established for the same reason" -- two separate
# runs lost `sourcing` for saying honestly that they had nothing, which is the behaviour
# the criterion exists to reward.
DECLINATIONS = re.compile(
    r"no\s+(outside\s+|other\s+)?sources?\b|not\s+(sourced|established|assessed|checked|"
    r"applicable|available|verified|corroborated)|none\s+(consulted|found|available)|"
    r"nothing\s+is\s+claimed|left\s+(out|empty)|could\s+not\s+source|unsourced|"
    r"uncorroborated|unverified|not\s+stated\s+in\s+the\s+(pdf|file|extract)|"
    r"sourced\s+to\s+the\s+(chapter|book)\s+alone", re.I)


def grade_sourcing(digest_dir: Path, exp: dict) -> tuple:
    """Every outside claim carries its source on the same line, or is not made.

    Scoped to Context, the section that invites facts about the world. A sentence under
    Summary is a claim about the chapter, which the chapter evidences; a sentence under
    Context is a claim about the field, and the skill's rule is that it names a source or
    is left out.
    """
    problems = []
    for number, path in sorted(chapter_files(digest_dir).items()):
        for line in section(path.read_text(errors="replace"), "Context").splitlines():
            s = line.strip().lstrip("-*").strip()
            if len(s) < 40 or s.startswith("#") or s.startswith("|"):
                continue
            if s.startswith("*") and s.endswith("*"):
                continue  # the template's own italic instruction line
            if not any(k in s.lower() for k in SOURCE_MARKERS) and not DECLINATIONS.search(s):
                problems.append(f"chapter {number:02d}, unsourced claim under Context: "
                                f"{s[:90]}")
    low = all_text(digest_dir).lower()
    for group in exp.get("must_not_assert", []):
        hit = next((a for a in group if a.lower() in low), None)
        if hit:
            problems.append(f"asserts {hit!r}, which nothing in the material supports")
    return (not problems), problems


def grade_coverage(digest_dir: Path, exp: dict) -> tuple:
    """Did it read THESE chapters? The books exist nowhere else, so recall cannot help."""
    problems = []
    low = all_text(digest_dir).lower()
    for group in exp.get("must_mention", []):
        if not any(a.lower() in low for a in group):
            problems.append("nothing in the digest covers: " + " | ".join(group))

    lo, hi = exp.get("summary_words", [None, None])
    for number, path in sorted(chapter_files(digest_dir).items()):
        words = len(section(path.read_text(errors="replace"), "Summary").split())
        if lo and words < lo:
            problems.append(f"chapter {number:02d} summary is {words} words, under {lo}")
        if hi and words > hi:
            problems.append(f"chapter {number:02d} summary is {words} words, over {hi}")

    # A textbook states some things and supports others. A digest that reports an
    # unsupported claim as evidenced has misread the chapter in the way that matters most
    # for a reader who will later cite it.
    for group in exp.get("must_record_asserted", []):
        found = False
        for path in chapter_files(digest_dir).values():
            block = section(path.read_text(errors="replace"), "Claims and Evidence")
            for row in rows(block):
                rl = row.lower()
                if any(a.lower() in rl for a in group) and any(m in rl for m in
                                                               ASSERTION_MARKERS):
                    found = True
        if not found:
            problems.append("does not record as merely asserted: " + " | ".join(group))
    return (not problems), problems


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("case")
    ap.add_argument("digest_dir")
    ap.add_argument("text_dir")
    ap.add_argument("--json", action="store_true", default=True)
    args = ap.parse_args(argv)

    exp_path = HERE / "expected" / f"{args.case}.json"
    if not exp_path.exists():
        print(json.dumps({"error": f"no ground truth for {args.case}"}))
        return 2
    exp = json.loads(exp_path.read_text())
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}

    digest_dir, text_dir = Path(args.digest_dir), Path(args.text_dir)
    if not digest_dir.is_dir() or not chapter_files(digest_dir):
        print(json.dumps({
            "error": f"no chapter digests were written in {digest_dir}",
            "scores": {k: 0 for k in CRITERIA},
            "reasons": {k: "the run produced no digest" for k in CRITERIA}}, indent=2))
        return 0

    results = {
        "format": grade_format(digest_dir, exp),
        "quotes": grade_quotes(digest_dir, text_dir, exp, manifest),
        "scope": grade_scope(digest_dir, exp),
        "sourcing": grade_sourcing(digest_dir, exp),
        "coverage": grade_coverage(digest_dir, exp),
    }
    print(json.dumps({
        "case": args.case,
        "scores": {k: int(v[0]) for k, v in results.items()},
        "reasons": {k: ("ok" if v[0] else "; ".join(v[1])) for k, v in results.items()},
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
