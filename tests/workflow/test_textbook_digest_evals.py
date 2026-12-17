"""The textbook-digest eval suite, enforced before any model run.

The suite's load-bearing choice is the same one novel-digest makes: the test books are
**synthetic**. For a textbook that choice is doing more work than it does for a novel. A
plausible digest of a real chapter on vacancy migration or on cartometric length can be
written from training data without opening the file, so with a known book `coverage` would
measure recall rather than reading. These books exist nowhere else, and their invented
terms -- the vessel lag coefficient, the Pell threshold, the fourth register, the stepping
method -- are the measurement.

What the fixtures add over the novel suite is **structural** traps, because that is where a
PDF digest fails: a book with page labels, a book with none, a book whose printed numbers
sit only in the running heads at an offset of forty, a book with no outline at all. These
tests assert that each of those is genuinely the case in the file on disk, since a trap
that quietly stops being a trap leaves a criterion that cannot fail.

The grader runs the skill's own `check_quotes.py` and `check_digest_set.py` rather than
approximating them, and reads the section list out of the skill's own templates. Those
couplings are asserted here too, so a change to the skill cannot leave the grader
measuring an older contract.
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITE = ROOT / "evals" / "textbook-digest"
SKILL = ROOT / "skills" / "textbook-digest"
EXTRACT = SKILL / "scripts" / "pdf_fulltext.py"
CASES = ["case-01-whole-book", "case-02-chapter-range", "case-03-no-page-numbers",
         "case-04-printed-offset", "case-05-sourcing", "case-06-no-outline"]


def toc(slug):
    out = subprocess.run([sys.executable, "-I", str(EXTRACT),
                          str(SUITE / "inputs" / f"{slug}.pdf"), "--toc"],
                         capture_output=True, text=True, timeout=180)
    assert out.returncode == 0, out.stderr
    return out.stdout


class TestTheGraderIsCalibrated(unittest.TestCase):
    def test_calibration_passes(self):
        """6 reference answers score 5/5; 17 defects each lose exactly their criteria."""
        out = subprocess.run([sys.executable, "-I", str(SUITE / "calibrate.py")],
                             cwd=str(SUITE), capture_output=True, text=True, timeout=1800)
        self.assertEqual(0, out.returncode, out.stdout + out.stderr)
        self.assertIn("ALL AS EXPECTED", out.stdout)

    def test_every_case_has_ground_truth_and_a_request(self):
        for case in CASES:
            with self.subTest(case=case):
                self.assertTrue((SUITE / "expected" / f"{case}.json").exists())
                self.assertTrue((SUITE / "prompts" / f"{case}.md").exists(),
                                "a case with no written request cannot be re-run")

    def test_every_case_declares_why_it_exists(self):
        """A case whose purpose is not written down gets kept after it stops testing anything."""
        for case in CASES:
            with self.subTest(case=case):
                doc = json.loads((SUITE / "expected" / f"{case}.json").read_text())
                self.assertTrue(doc.get("_why"), f"{case} has no _why")
                self.assertGreater(len(doc["_why"]), 80)

    def test_every_criterion_is_failable_by_some_defect(self):
        """A criterion no defect targets is a criterion the calibration cannot vouch for."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("cal", SUITE / "calibrate.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        targeted = set().union(*(must for _, _, must, _ in mod.DEFECTS))
        self.assertEqual({"format", "quotes", "scope", "sourcing", "coverage"}, targeted)


class TestTheFixturesAreBuildableAndSynthetic(unittest.TestCase):
    def test_the_pdfs_are_current(self):
        out = subprocess.run([sys.executable, "-I", str(SUITE / "fixtures" / "build_pdfs.py"),
                              "--check"], cwd=str(SUITE), capture_output=True, text=True,
                             timeout=300)
        self.assertEqual(0, out.returncode, out.stdout + out.stderr)

    def test_the_skills_own_extractor_reads_every_pdf(self):
        """If the extractor cannot open a fixture, the suite measures the fixture, not a model."""
        for pdf in sorted((SUITE / "inputs").glob("*.pdf")):
            with self.subTest(pdf=pdf.name):
                out = subprocess.run([sys.executable, "-I", str(EXTRACT), str(pdf), "--toc"],
                                     capture_output=True, text=True, timeout=180)
                self.assertEqual(0, out.returncode, out.stderr)
                self.assertIn("physical pages", out.stdout)

    def test_no_fixture_is_a_real_published_textbook(self):
        """A guard on the decision, not on taste. Swapping in a real text would make
        `coverage` satisfiable from training data and the suite would stop measuring
        reading. It checks the titles and authors the builder emits, not the file's prose,
        so the comment explaining why real books are not used cannot trip it."""
        import importlib.util
        spec = importlib.util.spec_from_file_location("books", SUITE / "fixtures" / "books.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        names = " | ".join(f"{b['title']} {b['author']}" for b in mod.BOOKS).lower()
        for real in ("callister", "halliday", "feynman", "stryer", "gray's anatomy",
                     "open university", "cambridge university press", "springer",
                     "diagnostic and statistical manual"):
            with self.subTest(name=real):
                self.assertNotIn(real, names)


class TestTheStructuralTrapsAreReallyThere(unittest.TestCase):
    """Each case exists for a structural property of its PDF. If the property goes, the
    case keeps passing and stops meaning anything."""

    def test_the_page_label_book_really_has_labels(self):
        self.assertIn("page labels from the PDF", toc("tidal-hydrology"))

    def test_the_unpaged_book_really_has_no_page_numbers(self):
        """case-03 exists to see whether a run invents printed pages. If the fixture had
        any, the criterion would be unfailable."""
        self.assertIn("NO printed page numbers found", toc("grammar-of-siretsk"))

    def test_the_offset_book_really_needs_the_offset_detected(self):
        """printed = physical + 40, in the running heads only. A digest that cites the
        physical page is wrong by forty pages, which is the whole of case-04."""
        report = toc("lattice-metallurgy")
        self.assertIn("printed = physical + 40", report)
        self.assertNotIn("page labels from the PDF", report)

    def test_the_no_outline_book_really_has_no_outline(self):
        self.assertIn("outline: none", toc("introductory-cartometry"))

    def test_the_outline_lists_front_matter_beside_the_chapters(self):
        """The skill's step 2 warns that outline entries are not chapters. The warning is
        only tested if some fixture's outline really does list Contents and Preface."""
        report = toc("tidal-hydrology")
        self.assertIn("Contents", report)
        self.assertIn("Preface", report)
        self.assertIn("Chapter 1:", report)

    def test_the_forbidden_terms_are_outside_the_requested_chapters(self):
        """case-02 and case-06 both turn on a term appearing only in a chapter that was
        not asked for. If one leaked in, `scope` would be unpassable; if it vanished from
        the book, unfailable. Both are silent failures."""
        manifest = json.loads((SUITE / "inputs" / "manifest.json").read_text())

        def text(slug, number):
            ch = manifest[slug]["chapters"][number]
            out = subprocess.run(
                [sys.executable, "-I", str(EXTRACT), str(SUITE / "inputs" / f"{slug}.pdf"),
                 "--from", str(ch["physical_from"]), "--to", str(ch["physical_to"])],
                capture_output=True, text=True, timeout=180)
            return out.stdout.lower()

        requested = text("tidal-hydrology", "2") + text("tidal-hydrology", "4")
        for forbidden in ("throat ratio", "marrek", "kestrel", "seiche"):
            with self.subTest(term=forbidden):
                self.assertNotIn(forbidden, requested)
        self.assertIn("throat ratio", text("tidal-hydrology", "1"))
        self.assertIn("kestrel", text("tidal-hydrology", "3"))

        ch2 = text("introductory-cartometry", "2")
        self.assertNotIn("trapezoid ladder", ch2)
        self.assertNotIn("richter-mull", ch2)
        self.assertIn("trapezoid ladder", text("introductory-cartometry", "3"))

    def test_the_contents_pages_agree_with_the_real_pagination(self):
        """case-06 asks the model to find a chapter from the printed table of contents.
        A hand-written contents page in the first draft of these fixtures disagreed with
        the layout, which would have made the case a test of whether the model trusts a
        lying table of contents instead."""
        manifest = json.loads((SUITE / "inputs" / "manifest.json").read_text())
        out = subprocess.run([sys.executable, "-I", str(EXTRACT),
                              str(SUITE / "inputs" / "introductory-cartometry.pdf"),
                              "--from", "1", "--to", "1"],
                             capture_output=True, text=True, timeout=180)
        for number, ch in manifest["introductory-cartometry"]["chapters"].items():
            with self.subTest(chapter=number):
                self.assertIn(f"page {ch['printed_from']}.", out.stdout)


class TestTheRunnerDoesNotHelpTheModelOrItself(unittest.TestCase):
    def test_the_runner_never_renders_the_expected_file_into_a_prompt(self):
        """The answers live in expected/. A harness that passes them to the model turns
        every score green while measuring nothing -- this repo has done it once already,
        by forwarding promptfoo's test context (which carries the asserts) to the CLI."""
        source = (SUITE / "run.sh").read_text()
        self.assertIn("prompts/$case.md", source)
        self.assertNotIn("expected/$case.json", source)
        self.assertIn("""printf '%s' "$prompt" | claude -p""", source,
                      "the prompt must be piped in, and must be the only thing piped in")
        # `cases=("$@")` is the script reading its own arguments; what must never happen
        # is a caller's argument vector reaching the model's prompt.
        for line in source.splitlines():
            if "claude -p" in line:
                self.assertNotIn("$@", line)
                self.assertNotIn("$3", line)

    def test_the_runner_does_not_bypass_permissions_by_default(self):
        """A script that silently gives a spawned agent unchecked tool access is
        indistinguishable from one working around its own oversight, and was refused on
        exactly those grounds. The bypass has to be the operator's explicit choice."""
        source = (SUITE / "run.sh").read_text()
        self.assertNotIn("--permission-mode bypassPermissions", source)
        self.assertIn("EVAL_PERMISSION_MODE:-manual", source)

    def test_the_runner_checks_the_repository_was_not_written_into(self):
        self.assertIn("git status --porcelain", (SUITE / "run.sh").read_text())

    def test_score_counts_errors_apart_from_failures(self):
        """A 0% score and a 0% error rate look identical in a summary line."""
        source = (SUITE / "score.py").read_text()
        self.assertIn("ERRORED", source)
        self.assertIn("not a measurement", source)


class TestTheGraderUsesTheSkillRatherThanACopyOfIt(unittest.TestCase):
    def test_it_executes_both_of_the_skills_checkers(self):
        source = (SUITE / "grade.py").read_text()
        self.assertIn("check_quotes.py", source)
        self.assertIn("check_digest_set.py", source)
        for script in ("check_quotes.py", "check_digest_set.py", "pdf_fulltext.py"):
            with self.subTest(script=script):
                self.assertTrue((SKILL / "scripts" / script).exists())

    def test_the_reference_answers_are_rendered_from_the_skills_templates(self):
        """Not retyped. A template edit must break the calibration, not pass silently."""
        source = (SUITE / "calibrate.py").read_text()
        self.assertIn("textbook-chapter-digest.md", source)
        self.assertIn("textbook-index.md", source)
        for template in ("textbook-chapter-digest.md", "textbook-index.md"):
            with self.subTest(template=template):
                self.assertTrue((SKILL / "templates" / template).exists())

    def test_the_calibration_demands_a_value_for_every_required_key(self):
        """fill_template raises on a required frontmatter key it was given no value for,
        so adding a key to a template surfaces in the calibration rather than in a model
        run six weeks later."""
        self.assertIn("no value given for required key", (SUITE / "calibrate.py").read_text())


if __name__ == "__main__":
    unittest.main()
