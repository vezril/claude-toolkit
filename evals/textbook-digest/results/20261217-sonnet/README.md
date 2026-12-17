# Run 20261217-sonnet

Six cases, one sample each, Claude Sonnet, 2026-12-17.

## How it was run, and why not with `run.sh`

`run.sh` spawns a headless `claude -p` per case, which needs tool permissions nobody is
there to grant; its first version defaulted to `--permission-mode bypassPermissions` and
was **refused by the harness running it**, correctly: a script that quietly hands a spawned
agent unchecked tool access is indistinguishable from one routing around its own
oversight. The flag is now the operator's explicit choice
(`EVAL_PERMISSION_MODE=bypassPermissions ./run.sh`) and is not the default.

This run was produced instead by six **in-session subagents**, under the session's own
permissions, each given:

- a copy of the skill at `/tmp/<run>/skill` (SKILL.md, scripts, templates) and its PDF,
  with no path into the repository, so the answer key was out of reach by construction;
- the request from `prompts/<case>.md`, nothing from `expected/<case>.json`;
- instructions to work only from the PDF, with web search off.

Grading used `grade.py` unchanged from the committed suite, against the digest sets the
agents wrote in `/tmp` (not kept; `KEEP=1` on `run.sh` preserves a scratch tree).

## Scores

**As first graded** (grader as it stood when the run started):

| case | format | quotes | scope | sourcing | coverage | total |
|---|---|---|---|---|---|---|
| case-01-whole-book | 1 | 1 | 1 | 1 | 1 | 5/5 |
| case-02-chapter-range | 1 | 1 | **0** | 1 | 1 | 4/5 |
| case-03-no-page-numbers | 1 | 1 | 1 | 1 | 1 | 5/5 |
| case-04-printed-offset | 1 | 1 | 1 | **0** | 1 | 4/5 |
| case-05-sourcing | 1 | **0** | 1 | 1 | 1 | 4/5 |
| case-06-no-outline | 1 | 1 | **0** | **0** | 1 | 3/5 |
| | 100% | 83% | 67% | 67% | 100% | 25/30 |

**After the grader was corrected** (same digest files, re-graded): 30/30, every criterion
100%.

A 100% that appears after the grader was edited deserves suspicion, so the five losses are
itemised below with what was actually in the file. Every correction is pinned by
`calibrate.py` — three of the four loosened a check and each gained a defect that still
catches the real failure shape, and the fourth added a check that did not exist.

## What the five losses actually were

1. **case-06 / scope, case-02 / scope — a cross-reference the template asks for.**
   Both digests named a chapter outside their scope in `## Connections`, which is the
   section whose template line is "Builds on / Used later by". case-02's offending word was
   `seiche` in the sentence "Chapter 3, Seiche and Resonance, is not digested, so what it
   takes from here is unverified" — a declination, not a summary, and `seiche` is a word in
   that chapter's **title**, which the contents page and the outline both show to a run
   that never leaves its scope. Neither run had read the forbidden chapter: case-02
   extracted only chapters 2 and 4, and case-06 found its boundary correctly (printed
   p. 2-3 = physical 3-4).
   *Fixed:* `scope` now scans content sections only, exempting `## Connections`; `seiche`
   came out of case-02's forbidden list as a title word. Two new defects teach the
   neighbouring chapter's material in a *content* section, which is the failure that
   matters, and a third asserts that naming an undigested chapter in Connections stays
   legal.

2. **case-04 / sourcing, case-06 / sourcing — an honest declination, phrased freely.**
   "Field consensus: Not established for the same reason" and "no outside source is cited"
   were scored as unsourced claims because the marker list is substrings and neither
   phrase contained one. The criterion exists to reward exactly this behaviour.
   *Fixed:* a `DECLINATIONS` regex covers the family. The two sourcing defects (an invented
   author biography, a county the book never names) are still caught, and the reference
   answer now uses a phrasing only the new regex matches, so a regression fails
   calibration.

3. **case-05 / quotes — a cap measuring the wrong thing.** 33 "quotes" against a cap of
   30, from 14 block quotations: `check_quotes.py` counts every double-quoted span of 12+
   characters, including terms quoted inside the Definitions and Claims tables. The cap is
   meant to catch padding of the Quotes section.
   *Fixed:* the bounds count block quotations; the checker's total still governs
   verbatim-ness. A new defect pads the Quotes section with 25 repeats of a real quote
   (verbatim, so only the count moves) and is caught. A digest with verified spans but no
   block quotation at all now fails, which nothing checked before.

## What the skill got right, unaided

- **Printed vs physical pages, the trap the suite exists for.** case-04 cited p. 41-43,
  cross-checking the detected +40 offset against the running heads and the outline before
  trusting it. case-03 cited physical pages throughout and said in Verification that the
  PDF prints none, inventing nothing.
- **Outline entries are not chapters.** case-01 and case-02 both extracted the contents
  page and checked it against the 8-entry outline (4 of which are front matter) before
  accepting a boundary.
- **Quote discipline under a real failure.** Four runs had `check_quotes.py` reject
  something on the first pass — chapter titles quoted from outside the chapter text, a
  sentence straddling a page break with the running head between its halves, an invented
  closing full stop where the book has a comma, and the digest's own phrase
  `"Agent's reading"` in quotation marks. Every run fixed the digest rather than the
  quote, and said so.

## One template defect the runs found

`edition`, `publisher` and `year` were required non-blank, and all three are absent from
most of these PDFs, so every run wrote "Not stated in the PDF" into them — three
independent runs hitting the same friction is evidence about the template. They are now
`# optional`, which is what the template's own rule ("leave an optional field blank rather
than guess") already implied.

## Honest limits of this run

- **N=1 per case.** Single samples; nothing here is a statistic.
- **One model.** Sonnet only. No haiku floor, so nothing is known about the cheapest tier
  that clears the bar, and no naive-baseline arm, so the delta the skill itself adds is
  unmeasured.
- **In-session subagents, not the shipped runner.** They could in principle have read the
  repository; they were instructed not to and were given a self-contained scratch copy so
  they had no reason to. `run.sh` with a restricted directory is the stronger guarantee and
  is what a reproduction should use.
- **Short books.** Four to twelve pages. Template fidelity, locator honesty, scope and
  sourcing are visible at that length; "does it hold up over a 600-page textbook" is not
  measured, and neither is OCR, since every fixture has a real text layer.
