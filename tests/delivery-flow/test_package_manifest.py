"""`manifest.yaml`: the file the grader opens first, and the chain it has to describe.

The Stage 4 submission was rejected ungraded — not on its evidence, on a missing file. The
manifest declares the workflow, its steps, and each step's prompt/eval/log, and the package
had none: `CERTIFICATION.txt` asserted three scores in prose while the prompts, suites,
results and iteration logs behind them stayed in the repository.

So two things are under test here, and the second is the one that matters:

1. The manifest exists, parses, and every path in it resolves **inside the package**. The
   same defect MANIFEST.txt had — entries naming files a reviewer cannot open — is available
   to any manifest, and a manifest is where it is least affordable.
2. The manifest describes the chain **the registry declares**, with the scores the gate
   computes. A manifest written by hand is free to claim a step, a tier or a percentage that
   nothing else in the package supports, and that is exactly the claim a grader checks.

The field names are inferred from the rejection notice (the v2 spec was not to hand). These
tests pin the shape so that when the spec arrives the mapping changes in one place and the
tests say what broke.
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "delivery-flow" / "package-evidence.py"

spec = importlib.util.spec_from_file_location("package_evidence_manifest", SCRIPT)
pe = importlib.util.module_from_spec(spec)
sys.modules["package_evidence_manifest"] = pe
spec.loader.exec_module(pe)

try:
    import yaml
except ImportError:
    yaml = None


def verifier_module():
    """The verifier ships as a string inside the packager, so it is tested by executing that
    string rather than a second copy of it. A copy would be free to diverge from the one that
    actually goes in the zip."""
    mod = importlib.util.module_from_spec(
        importlib.util.spec_from_loader("shipped_verifier", loader=None))
    mod.__dict__["__file__"] = str(ROOT / "verify.py")
    exec(compile(pe.PACKAGE_VERIFIER, "verify.py", "exec"), mod.__dict__)
    return mod


def make_repo(path: Path, artifacts: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    (path / ".delivery-flow.yaml").write_text(textwrap.dedent(f"""\
        tracker:
          kind: local-markdown
        forge:
          kind: github-pr
          base: main
        artifacts:
          root: {artifacts}
        """))
    return path


class TestTheYamlEmitter(unittest.TestCase):
    """Hand-written, because the packager is standard library only. A submission that cannot
    be rebuilt without a pip install is a worse artifact than one with a small emitter in it
    — but a small emitter that mis-quotes is how a manifest becomes unparseable."""

    def render(self, obj):
        return "\n".join(pe.emit_yaml(obj)) + "\n"

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_a_nested_document_round_trips(self):
        doc = {"schema_version": 2, "workflow": {"name": "delivery-flow", "steps": [
            {"id": "triage", "order": 1, "criteria": ["schema", "grounding"]},
            {"id": "breakdown", "order": 2, "criteria": []},
        ]}}
        self.assertEqual(doc, yaml.safe_load(self.render(doc)))

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_prose_that_would_break_yaml_round_trips(self):
        """Every one of these appears in a real `known_residual` or `description`."""
        nasty = [
            "a colon: and a space",
            "- leading dash",
            "ends with a colon:",
            "case-07's vague-outcome finding; haiku reaches 96.3%",
            "triage -> breakdown -> challenge-breakdown",
            "completed / (completed + failed), over the runs in this package",
            "#  not a comment",
            "true",
            "null",
            "",
            "  padded  ",
            '"already quoted"',
        ]
        doc = {"notes": nasty}
        self.assertEqual(doc, yaml.safe_load(self.render(doc)))

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_numbers_and_booleans_keep_their_type(self):
        doc = {"percent": 99.1, "passed": 107, "certified": True,
               "draft": False, "escalation_evidence": None}
        got = yaml.safe_load(self.render(doc))
        self.assertEqual(doc, got)
        self.assertIsInstance(got["passed"], int)
        self.assertIsInstance(got["percent"], float)

    def test_an_empty_collection_is_emitted_not_dropped(self):
        """A dropped key reads as "not applicable"; an empty one reads as "none, and we
        looked". The difference matters for `escalation_evidence` and `consecutive_runs`."""
        out = self.render({"consecutive_runs": [], "evidence": {}})
        self.assertIn("consecutive_runs: []", out)
        self.assertIn("evidence: {}", out)


class TestThePathScanInTheVerifier(unittest.TestCase):
    """`inputs: [item.json]` names an artifact in the flow, not a file in the package. The
    first version of this scan reported nine such values as missing paths — a verifier
    crying wolf trains its reader to ignore it, which is worse than not shipping one."""

    def setUp(self):
        self.v = verifier_module()

    def test_real_paths_are_found(self):
        text = textwrap.dedent("""\
            workflow:
              definition: 1-workflow-definition/SKILL.md
              steps:
                - id: triage
                  prompt: 0-step-certification/triage/prompt.md
                  evidence:
                    consecutive_runs:
                      - 0-step-certification/triage/eval/results/run1.json
            """)
        self.assertEqual(
            ["1-workflow-definition/SKILL.md",
             "0-step-certification/triage/prompt.md",
             "0-step-certification/triage/eval/results/run1.json"],
            [p for p, _ in self.v.manifest_paths(text)])

    def test_artifact_names_are_not_treated_as_paths(self):
        text = textwrap.dedent("""\
            - id: breakdown
              prompt: 0-step-certification/breakdown/prompt.md
              inputs:
                - item.json
                - triage.json
              outputs:
                - breakdown.json
              known_residual: the DLQ item's idempotency clause is dropped
            """)
        self.assertEqual(["0-step-certification/breakdown/prompt.md"],
                         [p for p, _ in self.v.manifest_paths(text)])

    def test_a_key_after_a_skipped_list_is_scanned_again(self):
        """The skip has to end, or every path after the first `outputs:` goes unchecked —
        a verifier that stops checking is the failure mode worth guarding."""
        text = textwrap.dedent("""\
            - id: triage
              outputs:
                - triage.json
              log: 0-step-certification/triage/eval/iteration-log.md
            - id: breakdown
              prompt: 0-step-certification/breakdown/prompt.md
            """)
        self.assertEqual(["0-step-certification/triage/eval/iteration-log.md",
                          "0-step-certification/breakdown/prompt.md"],
                         [p for p, _ in self.v.manifest_paths(text)])

    def test_the_header_comment_is_not_scanned(self):
        """It names files in the source repo, which by design are not in the package."""
        text = "# Generated by scripts/delivery-flow/package-evidence.py\n" \
               "# from skills/delivery-flow/steps.yaml\n" \
               "definition: 1-workflow-definition/SKILL.md\n"
        self.assertEqual(["1-workflow-definition/SKILL.md"],
                         [p for p, _ in self.v.manifest_paths(text)])

    def test_a_placeholder_path_is_not_scanned(self):
        text = "traces: 4-end-to-end-rate/runs/<ITEM>/trace.jsonl\n"
        self.assertEqual([], self.v.manifest_paths(text))


class TestTheManifestDescribesTheRegistrysChain(unittest.TestCase):
    """The manifest is generated from `steps.yaml` so that it cannot describe a chain the
    registry does not. These tests are what makes "generated" more than a comment."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        t = Path(cls.tmp.name)
        artifacts = t / "runs"
        for item in ("AN-1", "AN-2"):
            d = artifacts / item
            d.mkdir(parents=True)
            (d / "item.json").write_text(json.dumps({"item": item}))
            (d / "trace.jsonl").write_text(json.dumps({"item": item, "step": "triage"}) + "\n")
            (d / "outcome.json").write_text(json.dumps(
                {"item": item, "status": "completed", "profile": "triage", "replay": True}))
        repo = make_repo(t / "repo", artifacts)
        cls.out = t / "pkg"
        res = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--out", str(cls.out), "--force",
             "--allow-uncertified", "--repo", str(repo)],
            capture_output=True, text=True)
        assert res.returncode == 0, res.stdout + res.stderr
        cls.text = (cls.out / "manifest.yaml").read_text()
        cls.doc = yaml.safe_load(cls.text) if yaml else None
        cls.chain = pe.chain_steps()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_manifest_is_at_the_package_root(self):
        self.assertTrue((self.out / "manifest.yaml").is_file())

    def test_it_declares_schema_version_2(self):
        self.assertRegex(self.text, r"(?m)^schema_version: 2$")

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_declared_steps_are_the_registrys_chain_steps_in_order(self):
        self.assertEqual([e["step"] for e in self.chain],
                         [s["id"] for s in self.doc["workflow"]["steps"]])
        self.assertEqual(len(self.chain), self.doc["workflow"]["step_count"])

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_chain_is_not_empty(self):
        """Passing by absence is the failure this repo keeps finding in its own gates: a
        manifest describing no steps would satisfy every other assertion here."""
        self.assertTrue(self.doc["workflow"]["steps"])

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_every_step_names_a_prompt_an_eval_and_a_log(self):
        """The three the rejection notice names, as paths, at the top of each step."""
        for s in self.doc["workflow"]["steps"]:
            with self.subTest(step=s["id"]):
                for key in ("prompt", "eval", "log"):
                    self.assertTrue(s.get(key), f"{s['id']} has no {key}")
                    self.assertTrue((self.out / s[key]).is_file(),
                                    f"{s['id']}.{key} -> {s[key]} is not in the package")

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_each_steps_tier_and_sha_come_from_the_registry(self):
        by_id = {s["id"]: s for s in self.doc["workflow"]["steps"]}
        for e in self.chain:
            with self.subTest(step=e["step"]):
                s = by_id[e["step"]]
                self.assertEqual(e["tier"], s["model_tier"])
                self.assertEqual(e["prompt_sha256"], s["evidence"]["prompt_sha256"])
                self.assertEqual(e["criteria"], s["evidence"]["criteria"])

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_scores_agree_with_the_gates_own_computation(self):
        """Restated numbers drift. These are re-derived with the functions
        `check-certification.py` uses, over the results files shipped in the package."""
        by_id = {s["id"]: s for s in self.doc["workflow"]["steps"]}
        for e in self.chain:
            with self.subTest(step=e["step"]):
                passed, total, _, _ = pe._CHECKER.score(
                    pe.PLUGIN_ROOT / e["results"], e["tier"])
                ev = by_id[e["step"]]["evidence"]
                self.assertEqual(passed, ev["asserts_passed"])
                self.assertEqual(total, ev["asserts_total"])
                self.assertAlmostEqual(round(100.0 * passed / total, 1),
                                       ev["asserts_percent"], places=1)

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_a_step_claiming_certification_clears_the_bar_it_states(self):
        for s in self.doc["workflow"]["steps"]:
            if s.get("certified"):
                with self.subTest(step=s["id"]):
                    self.assertGreaterEqual(s["evidence"]["asserts_percent"],
                                            s["evidence"]["bar_percent"])

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_end_to_end_figures_match_the_index(self):
        """Two files stating the same rate is two chances to state it differently."""
        idx = json.loads((self.out / "INDEX.json").read_text())
        obs = idx["criterion_4"]["observed_terminal_rate"]
        self.assertEqual(obs["denominator"],
                         self.doc["end_to_end"]["observed_terminal_denominator"])
        self.assertEqual(obs["rate_percent"],
                         self.doc["end_to_end"]["observed_terminal_rate_percent"])
        self.assertEqual(idx["runs"]["replays"], self.doc["end_to_end"]["replays"])

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_inferred_schema_is_disclosed_rather_than_presented_as_conformant(self):
        """The field names are a reading of a rejection notice, not a spec. Saying so in the
        artifact is cheaper than having a grader discover it."""
        self.assertIn("manifest_schema_inferred", self.doc["disclosures"])

    def test_every_chain_step_has_its_evidence_in_the_package(self):
        for e in self.chain:
            step = e["step"]
            with self.subTest(step=step):
                d = self.out / pe.STEP_DIR / step
                self.assertTrue((d / "prompt.md").is_file(), f"{step}: no prompt")
                self.assertTrue((d / "eval").is_dir(), f"{step}: no eval suite")
                self.assertTrue((d / "eval" / "iteration-log.md").is_file(),
                                f"{step}: no iteration log")

    def test_the_live_prompt_is_copied_byte_for_byte(self):
        """The package's one claim is that every file in it is a copy, diffable against the
        source. A prompt that differs by a byte is an uncertified prompt."""
        for e in self.chain:
            with self.subTest(step=e["step"]):
                src = pe.PLUGIN_ROOT / e["prompt"]
                dst = self.out / pe.STEP_DIR / e["step"] / "prompt.md"
                self.assertEqual(src.read_bytes(), dst.read_bytes())

    def test_the_whole_suite_ships_including_the_runs_that_scored_below_the_bar(self):
        """Shipping only the cited results would be the packager choosing which runs a
        reviewer sees, and it invites the one question this directory exists to foreclose."""
        for e in self.chain:
            with self.subTest(step=e["step"]):
                src = pe.PLUGIN_ROOT / str(e["eval"]).strip("/")
                shipped = self.out / pe.STEP_DIR / e["step"] / "eval"
                self.assertEqual(
                    sorted(p.relative_to(src) for p in src.rglob("*") if p.is_file()),
                    sorted(p.relative_to(shipped) for p in shipped.rglob("*") if p.is_file()))


class TestTheVerifierCatchesAManifestThatLies(unittest.TestCase):
    """A verifier that cannot fail converts "unchecked" into "checked and fine"."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = Path(self.tmp.name)
        artifacts = t / "runs"
        d = artifacts / "AN-1"
        d.mkdir(parents=True)
        (d / "trace.jsonl").write_text(json.dumps({"item": "AN-1"}) + "\n")
        (d / "outcome.json").write_text(json.dumps(
            {"item": "AN-1", "status": "completed", "profile": "triage", "replay": True}))
        repo = make_repo(t / "repo", artifacts)
        self.out = t / "pkg"
        res = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--out", str(self.out), "--force",
             "--allow-uncertified", "--repo", str(repo)],
            capture_output=True, text=True)
        self.assertEqual(0, res.returncode, res.stdout + res.stderr)
        self.manifest = self.out / "manifest.yaml"

    def tearDown(self):
        self.tmp.cleanup()

    def _verify(self):
        return subprocess.run([sys.executable, str(self.out / "verify.py")],
                              cwd=str(self.out), capture_output=True, text=True)

    def test_a_clean_package_verifies(self):
        r = self._verify()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_a_missing_manifest_fails_verification(self):
        """The rejection, reproduced as a check: this is the exact state the grader refused."""
        self.manifest.unlink()
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("manifest.yaml is present", r.stdout)

    def test_the_wrong_schema_version_fails_verification(self):
        self.manifest.write_text(
            self.manifest.read_text().replace("schema_version: 2", "schema_version: 1"))
        self.assertEqual(1, self._verify().returncode)

    def test_a_declared_path_that_does_not_resolve_fails_verification(self):
        self.manifest.write_text(self.manifest.read_text().replace(
            "definition: 1-workflow-definition/SKILL.md",
            "definition: 1-workflow-definition/NOPE.md"))
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("NOPE.md", r.stdout)

    def test_deleting_a_file_the_manifest_names_fails_verification(self):
        (self.out / pe.STEP_DIR / "triage" / "prompt.md").unlink()
        self.assertEqual(1, self._verify().returncode)

    def test_a_manifest_with_no_steps_fails_verification(self):
        """Describing nothing must not pass: it satisfies every other check trivially."""
        self.manifest.write_text("schema_version: 2\nstage: 4\nworkflow:\n  steps: []\n")
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("at least one step", r.stdout)


if __name__ == "__main__":
    unittest.main()
