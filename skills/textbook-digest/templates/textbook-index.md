---
title: 
book-title: 
author: 
edition:  # optional: many PDFs state none of these
publisher:  # optional: many PDFs state none of these
year:  # optional: many PDFs state none of these
isbn:  # optional
pdf-path: 
chapters-digested: 
page-numbering: 
produced-by: 
date-produced: 
digest-version: 1
status: draft
type: textbook-digest-index
---

## The Book
(Three to six sentences: what the book is for, who it is written for, how it is organised, which parts this digest set covers and which it does not.)

## Chapters
| File | Pages | What the chapter does |
|---|---|---|
| 01 - Chapter title | p. 1-20 | one line |

## Reading Order and Dependencies
(The order the book assumes, and any chapter that can be read on its own. Name chapters by number.)

## Not Digested
(Front matter, appendices, exercise answers, index: what was deliberately left out, and why. Write "Nothing: the whole book is digested" when that is true.)

## Verification
- check_digest_set.py result: `<N chapter digests checked, 0 problems>`
- Page numbering: (printed labels from the PDF / detected offset / physical pages only)
- Source file and its checksum: (path, and `shasum -a 256` output, so a later run can tell it is the same PDF)
