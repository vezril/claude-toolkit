---
name: textbook-digest
description: Reads a textbook PDF chapter by chapter and writes ONE checked draft digest per chapter, plus an index, with summary, definitions, claims-and-evidence, worked examples, verbatim quotes with page locators, sourced context, keyword candidates and self-test questions, in a fixed template, for the Librarian bot to file into Calvin's Obsidian vault. Use when Calvin asks to digest, distill or prepare a textbook, manual, course book or other non-fiction PDF for the Librarian or the vault. Never writes to the vault.
---

# Textbook Digest

Turn a textbook PDF into one structured draft file per chapter, plus an index, that
another agent - the Librarian of Calvin's Obsidian vault - will later verify, link and
file. This skill is portable: it needs `pdftotext` (poppler) and Python 3 (standard
library), and `qpdf` when you want the PDF's own outline. Scripts and templates live
next to this file (`<skill-dir>` below is the directory holding this SKILL.md): run them
as `python3 -I <skill-dir>/scripts/<script>.py`. It does NOT need, and must not touch,
the vault.

You are the heavy reader; the Librarian is the editor. Your job is a faithful,
well-evidenced draft per chapter. Its job is linking, filing and the discussion with
Calvin.

This is the non-fiction counterpart of the `novel-digest` skill. Use that one for
novels and other narrative fiction from an epub.

## When to Use
- Asked to "digest", "distill", "summarise for the Librarian" or "prepare a textbook",
  manual, course book, handbook or other non-fiction PDF.
- Not for novels or narrative fiction: that is `novel-digest`.

## Inputs (from the request)
- Path to the `.pdf`.
- Scope: the whole book (default) or named chapters. Appendices, exercise answers and
  front matter are out of scope unless asked for; say so in the index's "Not Digested".
- Optional: the reader's purpose (a course, a project, an exam), which aims the
  self-test questions and the "Assumes you know" line.
- Output directory (default: `~/Textbook Digests/<Author> - <Short Title>/`; create it if
  needed). Never write inside `~/Mindmap` (the vault).

## Procedure
1. `python3 -I <skill-dir>/scripts/pdf_fulltext.py <pdf> --toc` to see the outline,
   how the pages are numbered, and whether the text layer is real. Read the three
   header lines before anything else: they tell you whether your locators can cite
   printed page numbers at all.
2. Decide the chapter list. Outline entries are not necessarily chapters - a PDF
   outline also holds "Cover Page", "Contents" and section-level entries. Cross-check
   the entries against the book's own table of contents (extract the contents pages and
   read them) before you accept a chapter boundary. With no outline at all, work from
   the printed table of contents and `--from/--to`.
3. Per chapter, extract its text to a scratch or temporary directory, NOT next to the
   digests:
   - `pdf_fulltext.py <pdf> --outline K > ch<N>.txt` when the outline is trustworthy, or
   - `pdf_fulltext.py <pdf> --printed --from <first> --to <last> > ch<N>.txt` by printed
     page, or `--from/--to` alone for physical pages.
   - Add `--layout` for a chapter heavy with tables, code or equations; it keeps columns
     readable at the cost of ragged prose.
4. Read ALL of the chapter text. For a long chapter, read in page ranges and keep running
   notes; never summarise from memory, from the chapter's own summary box, or from
   outside summaries of the book.
5. Fill `<skill-dir>/templates/textbook-chapter-digest.md` exactly (keep every heading,
   in order) and save it as `<NN> - <Chapter title>.md`, where `NN` is the book's OWN
   zero-padded chapter number, never a renumbering: a digest of chapters 3 and 7 alone is
   `03 - ...` and `07 - ...`, and the index says the set is partial. A section that
   genuinely does not apply gets `Not applicable: <why>`, never an empty heading.
6. Quotes: copy verbatim from the chapter text, with the book's punctuation and spelling;
   mark cuts with "..."; put the locator after the closing quote - `(p. 123)` from the
   `[[P..]]` marker at the top of that page. **Text AFTER a `[[P..]]` marker is ON that
   page** (the opposite of the epub markers in `novel-digest`). When the locator reads
   `phys<n>`, cite it as `(physical p. <n>)` and say in Verification that the PDF has no
   printed page numbers. Never invent a printed page number, paraphrase inside quote
   marks, or "fix" a quote.
7. Run `python3 -I <skill-dir>/scripts/check_quotes.py <NN - Chapter.md> ch<N>.txt`. Fix
   every MISSING item (re-copy from the text, or drop the quote marks). Paste the final
   result line into that digest's `## Verification` section.
8. When every chapter is done, fill `<skill-dir>/templates/textbook-index.md` as
   `00 - Index.md`, then run
   `python3 -I <skill-dir>/scripts/check_digest_set.py <digest-dir>` and fix every
   PROBLEM. Paste its final result line into the index's `## Verification`.
9. Report the directory, the chapters digested, and both checkers' result lines.

## Page numbers are the thing to get right
A citation with a confident but wrong page number is worse than one that admits it has
none, because nobody downstream can tell. `pdf_fulltext.py` establishes printed pages
from, in order: the PDF's own page labels; a printed-minus-physical offset voted on by
the running heads (applied only when most numbered pages agree); otherwise nothing, and
locators read `phys<n>`. If `--toc` reports no reliable numbering, either open the book,
compare one page, and pass `--page-offset N` (printed = physical + N), or cite physical
pages and say so. Do not guess the offset from a single page's text.

## Pitfalls
- **Scanned books.** If `--toc` reports very little text per page, the PDF is page
  images. OCR it first (`ocrmypdf in.pdf out.pdf`, or `tesseract` page by page), digest
  the OCR output, and say in Verification that the quotes come from OCR - OCR
  mis-reads characters, so a "verbatim" quote is only as good as the OCR.
- Cloud-synced PDFs (iCloud) can be placeholders; the script then reports it cannot read
  the file. Download it first (`brctl download "<path>"` on macOS) and retry.
- Two-column and equation-heavy pages interleave badly without `--layout`; check a
  sample page before trusting a quote from such a chapter.
- Running-head stripping can swallow a short heading that opens many pages. If a chapter
  reads as if a heading is missing, re-extract it with `--keep-furniture`.
- Exercises and answer keys are not the chapter's argument. Summarise what the chapter
  teaches, not its problem set, unless asked.

## Long books (Claude Code)
- One chapter at a time is the unit of work: extract, read, write, check, then the next.
- For a long book you may give whole chapters to subagents, one chapter each, with the
  template, the chapter text path and these rules. Each returns a filled digest; you run
  `check_quotes.py` on every file yourself, and write `00 - Index.md` yourself, since the
  index is the one artifact that needs the whole book in view.
- Do not use web summaries, study guides or the publisher's blurb as a substitute for
  reading the chapter. Outside sources are only for the Context section.

## Writing rules
- Plain Markdown only. NO wikilinks (`[[...]]`) anywhere in the digests; the Librarian
  adds links. `check_digest_set.py` fails on any it finds.
- Canadian/British spelling, no em dashes, concise sentences.
- Frontmatter values are plain strings; leave an optional field blank rather than guess.
- Definitions go in the book's own terms, not a better definition you know; where the
  book's usage differs from the field's, say so in Context with a source.
- Outside facts (author, edition history, errata, where the field has moved on) must name
  a source in the same line ("Wikipedia, <article>", a paper with year, a publisher
  errata page). If you can't source it, leave it out. Label your own judgements
  "Agent's reading".
- Length guide per chapter: summary 200-500 words; 5-20 concepts; 3-12 claims;
  5-15 quotes; 10-30 keyword candidates; 4-8 self-test questions.

## Format
The templates are the definition of the format: `check_digest_set.py` reads the required
frontmatter keys and section headings out of them, so a template edit changes the gate
too. Keep them in step - a key renamed in a template is a key the checker then demands.

## Output
One directory: `00 - Index.md` and one `NN - <Chapter title>.md` per chapter. Report its
path, the chapter count, and the two checker result lines. Create no other file outside
the scratch directory that holds the extracted chapter text.
