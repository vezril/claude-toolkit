"""The textbook-digest skill's two gates, and the coupling that keeps them honest.

The skill's whole value over a prompt is that three claims are checked by a script rather
than by the model's own say-so: a quote is verbatim, a digest set is complete, and a
printed page number is real. The third is the one that fails silently in the wild -- a
confident but wrong page offset misattributes every citation in the book -- so the
detector's refusal to apply a weakly-supported offset is asserted here, not just its
ability to find a well-supported one.

`check_digest_set.py` reads the required frontmatter keys and section headings out of the
skill's own templates instead of restating them. That coupling is what stops the gate and
the format from drifting apart, so it is asserted too: rename a key in a template and the
checker must start demanding the new name.
"""

import subprocess
import sys
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "textbook-digest"
SCRIPTS = SKILL / "scripts"
TEMPLATES = SKILL / "templates"


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, timeout=120)


def fill(template_text, body_overrides=None, **frontmatter):
    """Turn a template into a filled digest: every blank key set, every section given text."""
    head, _, body = template_text.partition("\n---\n")
    lines = []
    for line in head.lstrip("-\n").split("\n"):
        key, sep, rest = line.partition(":")
        if not sep or line.startswith("#"):
            lines.append(line)
            continue
        value, _, comment = rest.partition("#")
        if key.strip() in frontmatter:
            lines.append(f"{key}: {frontmatter[key.strip()]}")
        elif value.strip() or "optional" in comment.lower():
            lines.append(line)
        else:
            lines.append(f"{key}: filled")
    out = ["---", *lines, "---", ""]
    for line in body.split("\n"):
        if line.startswith("## "):
            heading = line[3:].strip()
            out.append(line)
            out.append((body_overrides or {}).get(heading, f"Real content for {heading}."))
    return "\n".join(out) + "\n"


class TestQuoteVerification(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(__import__("tempfile").TemporaryDirectory()))
        (self.tmp / "ch.txt").write_text(
            "[[P12]] (phys 3)\nThe mitotic spindle forms from microtubules and pulls the\n"
            "chromatids apart.\n", encoding="utf-8")

    def digest(self, quotes):
        path = self.tmp / "d.md"
        path.write_text("## Quotes\n" + quotes + "\n", encoding="utf-8")
        return path

    def test_a_verbatim_quote_passes_across_the_line_break_it_was_printed_on(self):
        out = run("check_quotes.py",
                  self.digest('> "The mitotic spindle forms from microtubules" (p. 12)'),
                  self.tmp / "ch.txt")
        self.assertEqual(0, out.returncode, out.stdout)
        self.assertIn("1 quotes checked, 0 not found verbatim", out.stdout)

    def test_a_paraphrase_inside_quote_marks_fails(self):
        out = run("check_quotes.py",
                  self.digest('> "The spindle is formed out of microtubules" (p. 12)'),
                  self.tmp / "ch.txt")
        self.assertEqual(1, out.returncode)
        self.assertIn("MISSING", out.stdout)

    def test_the_locator_is_not_read_as_part_of_the_quote(self):
        """A page locator after the closing quote must not be searched for in the text."""
        out = run("check_quotes.py",
                  self.digest('> "chromatids apart" (p. 12, "Mitosis")'),
                  self.tmp / "ch.txt")
        self.assertEqual(0, out.returncode, out.stdout)

    def test_an_elided_quote_is_checked_fragment_by_fragment(self):
        ok = run("check_quotes.py",
                 self.digest('> "The mitotic spindle ... pulls the chromatids apart" (p. 12)'),
                 self.tmp / "ch.txt")
        self.assertEqual(0, ok.returncode, ok.stdout)
        bad = run("check_quotes.py",
                  self.digest('> "The mitotic spindle ... pulls the nucleus apart" (p. 12)'),
                  self.tmp / "ch.txt")
        self.assertEqual(1, bad.returncode)


class TestTheDigestSetGate(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(__import__("tempfile").TemporaryDirectory()))
        self.chapter_tpl = (TEMPLATES / "textbook-chapter-digest.md").read_text(encoding="utf-8")
        self.index_tpl = (TEMPLATES / "textbook-index.md").read_text(encoding="utf-8")

    def write_set(self, chapter_overrides=None, index_overrides=None, chapter="3"):
        verification = ("- check_quotes.py result: `4 quotes checked, 0 not found verbatim`\n"
                        "- Pages read: p. 51-88, all.")
        overrides = {"Verification": verification}
        overrides.update(chapter_overrides or {})
        (self.tmp / f"0{chapter} - Mitosis.md").write_text(
            fill(self.chapter_tpl, overrides, chapter=chapter), encoding="utf-8")
        idx = {"Chapters": f"| File | Pages |\n|---|---|\n| 0{chapter} - Mitosis | p. 51-88 |"}
        idx.update(index_overrides or {})
        (self.tmp / "00 - Index.md").write_text(fill(self.index_tpl, idx), encoding="utf-8")
        return run("check_digest_set.py", self.tmp)

    def test_a_complete_set_passes(self):
        out = self.write_set()
        self.assertEqual(0, out.returncode, out.stdout)
        self.assertIn("1 chapter digests checked, 0 problems", out.stdout)

    def test_a_partial_set_keeps_the_books_own_chapter_numbers(self):
        """Chapter 07 alone is a legitimate set: the file number is the book's, not a rank."""
        out = self.write_set(chapter="7")
        self.assertEqual(0, out.returncode, out.stdout)

    def test_a_failing_quote_check_fails_the_set(self):
        out = self.write_set({"Verification": "- check_quotes.py result: "
                                              "`4 quotes checked, 2 not found verbatim`"})
        self.assertEqual(1, out.returncode)
        self.assertIn("not found verbatim", out.stdout)

    def test_a_digest_with_no_quotes_at_all_fails(self):
        out = self.write_set({"Verification": "- check_quotes.py result: "
                                              "`0 quotes checked, 0 not found verbatim`"})
        self.assertEqual(1, out.returncode)
        self.assertIn("0 quotes", out.stdout)

    def test_an_unrun_quote_check_fails(self):
        out = self.write_set({"Verification": "- check_quotes.py result: not run yet"})
        self.assertEqual(1, out.returncode)
        self.assertIn("no check_quotes.py result line", out.stdout)

    def test_a_wikilink_fails_because_linking_is_the_librarians_job(self):
        out = self.write_set({"Connections": "- Builds on [[Cell Division]]."})
        self.assertEqual(1, out.returncode)
        self.assertIn("wikilink", out.stdout)

    def test_a_section_left_as_template_text_fails(self):
        template_summary = "(200-500 words, in the chapter's own order, covering its argument not just its topics.)"
        out = self.write_set({"Summary": template_summary})
        self.assertEqual(1, out.returncode)
        self.assertIn("still template text", out.stdout)

    def test_not_applicable_is_accepted_as_content(self):
        out = self.write_set({"Formulas, Notation and Results":
                              "Not applicable: this chapter states no formulas."})
        self.assertEqual(0, out.returncode, out.stdout)

    def test_a_chapter_the_index_does_not_list_fails(self):
        out = self.write_set(index_overrides={"Chapters": "| File | Pages |\n|---|---|"})
        self.assertEqual(1, out.returncode)
        self.assertIn("does not list", out.stdout)

    def test_a_chapter_listed_but_absent_fails(self):
        out = self.write_set(index_overrides={
            "Chapters": "| File | Pages |\n|---|---|\n| 03 - Mitosis | p. 51-88 |\n"
                        "| 09 - Meiosis | p. 89-120 |"})
        self.assertEqual(1, out.returncode)
        self.assertIn("09", out.stdout)

    def test_a_file_number_that_contradicts_its_frontmatter_fails(self):
        (self.tmp / "05 - Mitosis.md").write_text(
            fill(self.chapter_tpl,
                 {"Verification": "- check_quotes.py result: `4 quotes checked, 0 not found verbatim`"},
                 chapter="3"), encoding="utf-8")
        (self.tmp / "00 - Index.md").write_text(
            fill(self.index_tpl, {"Chapters": "| 05 - Mitosis | p. 51-88 |"}), encoding="utf-8")
        out = run("check_digest_set.py", self.tmp)
        self.assertEqual(1, out.returncode)
        self.assertIn("does not match the file number", out.stdout)


class TestTheGateReadsTheTemplateRatherThanRestatingIt(unittest.TestCase):
    def test_a_key_renamed_in_the_template_is_demanded_under_its_new_name(self):
        tmp = Path(self.enterContext(__import__("tempfile").TemporaryDirectory()))
        skill = tmp / "skill"
        (skill / "templates").mkdir(parents=True)
        (skill / "scripts").mkdir()
        chapter_tpl = (TEMPLATES / "textbook-chapter-digest.md").read_text(encoding="utf-8")
        index_tpl = (TEMPLATES / "textbook-index.md").read_text(encoding="utf-8")
        (skill / "templates" / "textbook-chapter-digest.md").write_text(
            chapter_tpl.replace("source-pages:", "pages-in-the-book:"), encoding="utf-8")
        (skill / "templates" / "textbook-index.md").write_text(index_tpl, encoding="utf-8")

        digests = tmp / "digests"
        digests.mkdir()
        (digests / "03 - Mitosis.md").write_text(
            fill(chapter_tpl,
                 {"Verification": "- check_quotes.py result: `4 quotes checked, 0 not found verbatim`"},
                 chapter="3"), encoding="utf-8")
        (digests / "00 - Index.md").write_text(
            fill(index_tpl, {"Chapters": "| 03 - Mitosis | p. 51-88 |"}), encoding="utf-8")

        out = run("check_digest_set.py", digests, "--skill-dir", skill)
        self.assertEqual(1, out.returncode, out.stdout)
        self.assertIn("pages-in-the-book", out.stdout)


class TestPrintedPageNumbersAreNeverGuessed(unittest.TestCase):
    """The offset detector must refuse a weak winner: see `reliable` in pdf_fulltext.py."""

    def setUp(self):
        sys.path.insert(0, str(SCRIPTS))
        self.addCleanup(sys.path.remove, str(SCRIPTS))
        import importlib
        self.mod = importlib.import_module("pdf_fulltext")

    def test_consistent_running_heads_give_the_offset(self):
        numbers = {phys: {phys + 40} for phys in range(1, 15)}
        offset, agree, seen = self.mod.detect_offset(numbers)
        self.assertEqual(40, offset)
        self.assertTrue(self.mod.reliable(offset, agree, seen))

    def test_a_running_head_number_that_is_not_the_page_number_does_not_win(self):
        """Chapter and figure numbers vote too; the page number must still carry it."""
        numbers = {phys: {phys + 40, 3, 1987} for phys in range(1, 15)}
        offset, agree, seen = self.mod.detect_offset(numbers)
        self.assertEqual(40, offset)
        self.assertTrue(self.mod.reliable(offset, agree, seen))

    def test_a_short_extract_is_believed_when_its_pages_are_unanimous(self):
        """A three-page chapter extract can never reach five agreeing pages. An absolute
        floor of five refused `lattice-metallurgy`'s unanimous 3-of-3 offset and sent
        every locator back to the physical page -- found by building the eval fixtures."""
        numbers = {phys: {phys + 40} for phys in range(1, 4)}
        offset, agree, seen = self.mod.detect_offset(numbers)
        self.assertEqual(40, offset)
        self.assertTrue(self.mod.reliable(offset, agree, seen))

    def test_a_single_numbered_page_is_not_enough(self):
        """One number in one footer could be a year. Unanimity over one page is not evidence."""
        offset, agree, seen = self.mod.detect_offset({7: {1998}})
        self.assertFalse(self.mod.reliable(offset, agree, seen))

    def test_scattered_numbers_are_refused_rather_than_applied(self):
        numbers = {phys: {phys * 7 % 23} for phys in range(1, 300)}
        offset, agree, seen = self.mod.detect_offset(numbers)
        self.assertFalse(self.mod.reliable(offset, agree, seen),
                         f"offset {offset} had only {agree} of {seen} pages behind it")

    def test_no_numbers_at_all_yields_no_offset(self):
        offset, agree, seen = self.mod.detect_offset({})
        self.assertIsNone(offset)
        self.assertFalse(self.mod.reliable(offset, agree, seen))

    def test_page_labels_render_the_front_matters_roman_numerals(self):
        labels = self.mod.labels_from_pdf(
            {"pagelabels": [{"index": 0, "label": {"/S": "/r"}},
                            {"index": 4, "label": {"/S": "/D", "/St": 1}}]}, 8)
        self.assertEqual("iii", labels[3])
        self.assertEqual("1", labels[5])


class TestTheSkillDocumentsItsOwnContract(unittest.TestCase):
    def test_the_marker_direction_is_stated_because_it_is_the_opposite_of_novel_digest(self):
        """A reader who assumes the epub convention would cite every quote one page early."""
        skill = " ".join((SKILL / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("AFTER a `[[P..]]` marker is ON that page", skill)
        script = (SCRIPTS / "pdf_fulltext.py").read_text(encoding="utf-8")
        self.assertIn("text AFTER the marker is ON that page", script)

    def test_the_skill_forbids_writing_into_the_vault(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Mindmap", skill)
        self.assertIn("Never writes to the vault", skill)

    def test_every_script_the_skill_names_exists(self):
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for script in ("pdf_fulltext.py", "check_quotes.py", "check_digest_set.py"):
            with self.subTest(script=script):
                self.assertIn(script, skill)
                self.assertTrue((SCRIPTS / script).exists())


if __name__ == "__main__":
    unittest.main()
