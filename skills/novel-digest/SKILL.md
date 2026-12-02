---
name: novel-digest
description: Reads a whole novel (or a named range of sections) from an epub and writes ONE checked draft digest, with summary, characters, themes, verbatim quotes with locators, sourced context, keyword candidates and discussion questions, in a fixed template, for the Librarian bot to file into Calvin's Obsidian vault. Use when Calvin asks to digest, summarise or prepare a novel or epub for the Librarian. Never writes to the vault.
---


# Novel Digest

Turn a novel (epub) into ONE structured draft file that another agent, the Librarian of Calvin's Obsidian vault, will later verify and file. This skill is portable: it needs only Python 3 (standard library) and the epub. Scripts and template live next to this file (`<skill-dir>` below is the directory holding this SKILL.md): run them as `python3 -I <skill-dir>/scripts/<script>.py`. It does NOT need, and must not touch, the vault.

You are the heavy reader; the Librarian is the editor. Your job is a faithful, well-evidenced draft. Its job is linking, filing and the discussion with Calvin.

## When to Use
- Asked to "digest", "summarise for the Librarian" or "prepare a novel" from an epub.
- Not for non-fiction chapter ingests (those are the Librarian's book-ingest skill).

## Inputs (from the request)
- Path to the `.epub`.
- Scope: whole book (default for books Calvin has already read) or sections N to M (for a book he is still reading: never summarise beyond the scope).
- Optional: reader interests to aim the discussion questions at.
- Output path (default: `~/Novel Digests/<Author> - <Title> - Digest.md`; create the folder if needed). Never write inside `~/Mindmap` (the vault).

## Procedure
1. `python3 -I <skill-dir>/scripts/epub_fulltext.py <epub> --toc` to see the sections, word counts and page ranges. Pick the scope's section numbers.
2. `python3 -I <skill-dir>/scripts/epub_fulltext.py <epub> [--from N --to M] > book.txt`, with book.txt in a scratch or temporary directory, not next to the digest. The text carries `[[S<n>]]` section markers and, when the epub has them, `[[P<x>]]` print-page markers (text before a marker is on the previous page).
3. Read ALL of book.txt in scope. For long books, read in chunks (by section ranges) and keep running notes; do not skim or summarise from memory or from outside summaries of the book.
4. Fill `<skill-dir>/templates/novel-digest.md` exactly (keep every heading, in order).
5. Quotes: copy verbatim from book.txt, including the book's punctuation and spelling; mark cuts with "..."; put the locator after the closing quote: `(p. 123)` from the nearest preceding `[[P..]]` marker, or `(S12, "Chapter title")` when there are no page markers. Never invent, paraphrase inside quote marks, or "fix" a quote. Use double quotes for quotations even if the book uses single quotes.
6. Run `python3 -I <skill-dir>/scripts/check_quotes.py <digest.md> book.txt`. Fix every MISSING item (re-copy from the text or drop the quote marks). Paste the final result line into the digest's `## Verification` section.
7. Outside facts (author biography, publication history, critical readings, real history or science in the book) must name a source in the same line ("Wikipedia, <article>", a review with outlet and year, an interview). If you can't source it, leave it out. Label your own readings "Agent's reading".

## Pitfalls
- Cloud-synced epubs (iCloud) can be placeholders: the script then says it cannot open the file. Download it first (`brctl download "<path>"` on macOS) and retry.
- Many novels have no page markers; use `(S<n>, "Heading")` locators then.
- Translated books: quote the translation as printed; name the translator in frontmatter.

## Long books (Claude Code)
- Prefer reading the text yourself in full: the synthesis needs the whole arc.
- For very long books (over about 250,000 words) you may give section ranges to subagents and ask each for running notes: events, characters, candidate quotes copied verbatim with locators. You still write every section of the digest yourself and run check_quotes.py on the final file.
- Do not use web summaries of the book as a substitute for reading it; outside sources are only for the Context and Interpretations sections.

## Writing rules
- Plain Markdown only. NO wikilinks (`[[...]]`) anywhere except the locator markers you quote from; the Librarian adds links.
- Canadian/British spelling, no em dashes, concise sentences.
- Frontmatter values are plain strings; leave a field blank rather than guess.
- Spoilers: state the scope in `spoiler-scope`; with a partial scope, write nothing from later sections.
- Length guide: summary 300-600 words; 6-12 characters; 4-8 themes; 10-20 quotes; 15-40 keyword candidates; 4-6 discussion questions.
- Discussion questions ask what the reader thinks or felt, one idea per question, no leading answers.

## Output
One file, the filled template. Report its path and the check_quotes result line. Do not create any other files outside the scratch directory that holds book.txt.
