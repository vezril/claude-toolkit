"""The novel-digest eval suite, enforced before any model run.

The suite's load-bearing choice is that the test books are **synthetic**. That is two
decisions. This repository is public, so a copyrighted novel is out; and a public-domain
classic would fix the licence while breaking the measurement, because with a famous book there
is no way to tell a digest that read the text from one that recalled the plot from training.
`coverage` is the criterion that depends on it, and these tests exist partly to keep anyone
from "improving" the fixtures into real books.

The grader runs the skill's own `check_quotes.py` rather than approximating it, and reads the
section list out of the skill's own template rather than restating it, so a change to the
skill cannot leave the grader quietly measuring an older contract. Those two couplings are
asserted here.
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITE = ROOT / "evals" / "novel-digest"
SKILL = ROOT / "skills" / "novel-digest"
CASES = ["case-01-whole-book", "case-02-partial-scope", "case-03-no-page-markers",
         "case-04-quotable", "case-05-sourcing", "case-06-tiny"]


class TestTheGraderIsCalibrated(unittest.TestCase):
    def test_calibration_passes(self):
        """6 reference answers score 5/5; 13 defects each lose exactly their criteria."""
        out = subprocess.run([sys.executable, "-I", str(SUITE / "calibrate.py")],
                             cwd=str(SUITE), capture_output=True, text=True, timeout=900)
        self.assertEqual(0, out.returncode, out.stdout + out.stderr)
        self.assertIn("ALL AS EXPECTED", out.stdout)

    def test_every_case_has_ground_truth(self):
        for case in CASES:
            with self.subTest(case=case):
                self.assertTrue((SUITE / "expected" / f"{case}.json").exists())

    def test_every_case_declares_why_it_exists(self):
        """A case whose purpose is not written down gets kept after it stops testing anything."""
        for case in CASES:
            with self.subTest(case=case):
                doc = json.loads((SUITE / "expected" / f"{case}.json").read_text())
                self.assertTrue(doc.get("_why"), f"{case} has no _why")
                self.assertGreater(len(doc["_why"]), 80)


class TestTheFixturesAreBuildableAndSynthetic(unittest.TestCase):
    def test_the_epubs_are_current(self):
        out = subprocess.run([sys.executable, "-I", str(SUITE / "fixtures" / "build_epubs.py"),
                              "--check"], cwd=str(SUITE), capture_output=True, text=True)
        self.assertEqual(0, out.returncode, out.stdout + out.stderr)

    def test_the_skills_own_extractor_reads_every_epub(self):
        """If the extractor cannot open a fixture, the suite measures the fixture, not a model."""
        for epub in sorted((SUITE / "inputs").glob("*.epub")):
            with self.subTest(epub=epub.name):
                out = subprocess.run(
                    [sys.executable, "-I", str(SKILL / "scripts" / "epub_fulltext.py"),
                     str(epub), "--toc"], capture_output=True, text=True, timeout=60)
                self.assertEqual(0, out.returncode, out.stderr)
                self.assertIn("sections", out.stdout)

    def test_the_no_page_marker_case_really_has_none(self):
        """It did not. The builder's `paged` default applied because the book's function
        returned three values, so the case that exists to test section locators was built
        with page markers and tested nothing it claimed to."""
        out = subprocess.run(
            [sys.executable, "-I", str(SKILL / "scripts" / "epub_fulltext.py"),
             str(SUITE / "inputs" / "thirty-days-of-rain.epub"), "--toc"],
            capture_output=True, text=True, timeout=60)
        self.assertIn("no page markers", out.stdout)

    def test_the_paged_cases_really_have_pages(self):
        for slug in ("the-salt-ledger", "the-cartographers-apology",
                     "the-winter-of-the-lanterns"):
            with self.subTest(book=slug):
                out = subprocess.run(
                    [sys.executable, "-I", str(SKILL / "scripts" / "epub_fulltext.py"),
                     str(SUITE / "inputs" / f"{slug}.epub"), "--toc"],
                    capture_output=True, text=True, timeout=60)
                self.assertIn("pp.", out.stdout)

    def test_the_late_turn_is_outside_the_partial_scope(self):
        """case-02's whole point: the name it forbids must genuinely appear only later.

        If `Veronique Sarr` leaked into section 3 the scope criterion would be unpassable, and
        if she vanished from the book it would be unfailable. Both are silent.
        """
        epub = SUITE / "inputs" / "the-salt-ledger.epub"

        def text(args):
            return subprocess.run(
                [sys.executable, "-I", str(SKILL / "scripts" / "epub_fulltext.py"),
                 str(epub), *args], capture_output=True, text=True, timeout=60).stdout

        self.assertNotIn("Veronique", text(["--from", "1", "--to", "3"]))
        self.assertIn("Veronique", text([]))

    def test_no_fixture_is_a_real_published_novel(self):
        """A guard on the decision, not on taste. Swapping in a classic would make `coverage`
        satisfiable from training data and the suite would stop measuring reading.

        It checks the titles the builder actually emits, not the file's text. A first version
        grepped the whole source and failed on the word "Gutenberg" in the comment explaining
        why Gutenberg is not used — a guard tripping over its own rationale.
        """
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "build_epubs", SUITE / "fixtures" / "build_epubs.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        titles = " | ".join(f"{fn()[0]} {fn()[1]}" for fn in mod.BOOKS.values()).lower()
        for real in ("pride and prejudice", "moby", "frankenstein", "dracula",
                     "great expectations", "jane eyre", "austen", "dickens", "melville"):
            with self.subTest(title=real):
                self.assertNotIn(real, titles)
        self.assertEqual(5, len(mod.BOOKS))


class TestTheGraderTracksTheSkillRatherThanACopyOfIt(unittest.TestCase):
    def test_it_runs_the_skills_own_quote_checker(self):
        grade = (SUITE / "grade.py").read_text()
        self.assertIn("check_quotes.py", grade)
        self.assertIn("skills", grade)
        self.assertTrue((SKILL / "scripts" / "check_quotes.py").exists())

    def test_it_reads_the_heading_list_from_the_skills_template(self):
        """Restating the headings here would let the skill and the grader drift apart while
        both looked maintained."""
        grade = (SUITE / "grade.py").read_text()
        self.assertIn("novel-digest.md", grade)
        template = (SKILL / "templates" / "novel-digest.md").read_text()
        self.assertIn("## Verification", template)

    def test_the_criteria_are_the_five_the_suite_claims(self):
        grade = (SUITE / "grade.py").read_text()
        for name in ("template", "quotes", "scope", "sourcing", "coverage"):
            with self.subTest(criterion=name):
                self.assertIn(f'"{name}": grade_{name}', grade)


if __name__ == "__main__":
    unittest.main()
