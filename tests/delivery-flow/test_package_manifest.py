"""`manifest.yaml`: the file the grader opens first, and the chain it has to describe.

The Stage 4 submission was rejected ungraded — not on its evidence, on a missing file. The
first manifest written to fix that was a guess: the packaging instructions carrying the schema
were not on the machine, so its field names came from the one descriptive sentence in the
rejection notice. The instructions have since turned up (`stage4-submission-prompt.md`), and
the guess was wrong in every way that would have mattered — `stage` at the top level instead of
under `submission`, steps keyed `id`/`prompt`/`eval`/`log` instead of
`name`/`prompt_file`/`eval_files`/`log_files`, no `entry_point`, no `artifacts`, no
`not_judged`, and a dozen invented blocks restating scores.

What the spec makes clear, and the guess got backwards: **the manifest declares routing only**
— what each file IS, never whether it is any good. The grader reads every file regardless, so
a manifest cannot hide anything and has no reason to argue. The scores live in INDEX.json,
where `verify.py` re-derives them.

So three things are under test:

1. The manifest is in the specified shape, with no invented fields and no quality claims.
2. Its steps are the chain **the registry declares** — generated from `steps.yaml`, so it
   cannot describe a chain the gate would refuse to build.
3. Every intake rule the instructions list (R1-R7 and the log rule) is enforced by the shipped
   `verify.py`, each with a tamper case that has to fail. The last rejection cost a whole
   cycle on R1 alone; these are what make the next fault of that kind fail here instead.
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


class TestTheManifestReaderInTheVerifier(unittest.TestCase):
    """The verifier reads the manifest structurally rather than by matching lines.

    Its first version scanned for path-shaped scalars, which could check "does this resolve"
    and nothing else — not which key a path sat under, not whether a step declared the fields
    the spec requires, and not R4, which needs the whole `not_judged` list as data. A reader
    small enough to trust on sight is the price of checking the rules that actually reject.
    """

    def setUp(self):
        self.v = verifier_module()

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_it_agrees_with_pyyaml_on_a_document_in_the_manifests_shape(self):
        """The one test that matters: the hand-rolled reader and a real YAML parser must not
        disagree about the file, or the checks below are checking a different document than
        the grader will."""
        text = "\n".join(pe.emit_yaml({
            "schema_version": 2,
            "submission": {"title": "delivery-flow", "stage": 4},
            "workflow": {
                "name": "delivery-flow",
                "entry_point": "1-workflow-definition/flow-status.py",
                "artifacts": {"guardrails": "2-guardrails/hooks.json"},
                "steps": [
                    {"name": "triage", "prompt_file": "0/triage/prompt.md",
                     "eval_files": ["0/triage/eval/promptfooconfig.yaml"],
                     "log_files": ["0/triage/eval/iteration-log.md"]},
                    {"name": "breakdown", "prompt_file": "0/breakdown/prompt.md",
                     "eval_files": ["0/breakdown/eval/promptfooconfig.yaml"]},
                ],
            },
            "not_judged": [
                {"path": "runs/", "reason": "run artifacts: evidence, not a judged prompt"},
                {"path": "README.md", "reason": "orientation for a human reader"},
            ],
        })) + "\n"
        self.assertEqual(yaml.safe_load(text), self.v.parse_yaml(text))

    def test_a_reason_containing_a_colon_survives_the_reader(self):
        """Several real reasons contain `: `, which is what a line-matching reader trips on."""
        text = ('not_judged:\n'
                '  - path: runs/\n'
                '    reason: "one directory per item: evidence, not a judged eval"\n')
        self.assertEqual("one directory per item: evidence, not a judged eval",
                         self.v.parse_yaml(text)["not_judged"][0]["reason"])

    def test_comments_and_the_header_are_skipped(self):
        text = ("# Stage 4 submission manifest, schema v2. Generated by\n"
                "# scripts/delivery-flow/package-evidence.py\n"
                "schema_version: 2\n")
        self.assertEqual({"schema_version": 2}, self.v.parse_yaml(text))

    def test_an_empty_list_reads_as_a_list_not_a_string(self):
        """`steps: []` has to reach the R2 check as something with a length."""
        self.assertEqual([], self.v.parse_yaml("workflow:\n  steps: []\n")["workflow"]["steps"])

    def test_an_unreadable_document_raises_rather_than_parsing_to_nothing(self):
        """Silently returning {} would turn "I could not read this" into "it declares no
        steps", which is a different finding and a misleading one."""
        with self.assertRaises(Exception):
            self.v.parse_yaml("schema_version: 2\nthis line has no key\n")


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
    def test_the_top_level_shape_is_the_specified_one(self):
        """Field names are validated and nothing may be invented, so the key sets are the
        assertion — an extra block is a rejection exactly like a missing one."""
        self.assertEqual(["schema_version", "submission", "workflow", "not_judged"],
                         list(self.doc))
        self.assertEqual({"title", "stage"}, set(self.doc["submission"]))
        self.assertEqual(["name", "entry_point", "artifacts", "steps"],
                         list(self.doc["workflow"]))

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_stage_is_declared_under_submission(self):
        """The guessed manifest put it at the top level, where R2 would not have found it."""
        self.assertEqual(4, self.doc["submission"]["stage"])
        self.assertNotIn("stage", {k: v for k, v in self.doc.items() if k != "submission"})

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_declared_steps_are_the_registrys_chain_steps_in_order(self):
        self.assertEqual([e["step"] for e in self.chain],
                         [s["name"] for s in self.doc["workflow"]["steps"]])

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_there_are_at_least_two_steps(self):
        """A structural minimum of Stage 4, and passing by absence is the failure this repo
        keeps finding in its own gates: a manifest describing no steps would satisfy every
        other assertion here."""
        self.assertGreaterEqual(len(self.doc["workflow"]["steps"]), 2)

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_every_step_declares_the_required_fields_and_only_those(self):
        for s in self.doc["workflow"]["steps"]:
            with self.subTest(step=s["name"]):
                self.assertLessEqual(set(s),
                                     {"name", "prompt_file", "eval_files", "log_files"})
                self.assertTrue(s.get("prompt_file"), "no prompt_file")
                self.assertTrue(s.get("eval_files"), "eval_files must have at least one entry")

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_every_path_a_step_declares_is_in_the_package(self):
        """R3: cited-but-missing is a rejection, and it is the defect MANIFEST.txt already had
        to be fixed for once."""
        for s in self.doc["workflow"]["steps"]:
            for key in ("prompt_file", "eval_files", "log_files"):
                for p in ([s[key]] if isinstance(s.get(key), str) else s.get(key) or []):
                    with self.subTest(step=s["name"], path=p):
                        self.assertTrue((self.out / p).is_file(), f"{p} is not in the package")

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_entry_point_and_every_workflow_artifact_resolve(self):
        wf = self.doc["workflow"]
        self.assertTrue((self.out / wf["entry_point"]).is_file(), wf["entry_point"])
        self.assertTrue(wf["artifacts"], "no workflow-level artifacts declared")
        for key, p in wf["artifacts"].items():
            with self.subTest(artifact=key):
                self.assertTrue((self.out / p).is_file(), f"{key} -> {p}")

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_every_file_in_the_package_is_referenced_or_excluded_with_a_reason(self):
        """R4, checked against the assembled tree rather than the packager's own bookkeeping.
        This is the rule the guessed manifest had no concept of: it accounted for a dozen
        files out of ~670, and every silent extra is a rejection."""
        wf = self.doc["workflow"]
        referenced = {wf["entry_point"], *wf["artifacts"].values()}
        for s in wf["steps"]:
            referenced.add(s["prompt_file"])
            referenced.update(s.get("eval_files") or [])
            referenced.update(s.get("log_files") or [])
        rules = [(e["path"], e["reason"]) for e in self.doc["not_judged"]]
        for p in self.out.rglob("*"):
            if not p.is_file():
                continue
            rel = str(p.relative_to(self.out).as_posix())
            if rel in referenced:
                continue
            with self.subTest(path=rel):
                self.assertTrue(
                    any(rel.startswith(r) if r.endswith("/") else rel == r for r, _ in rules),
                    f"{rel} is neither referenced nor excluded")

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_no_exclusion_rule_covers_nothing(self):
        """An exclusion matching no file is itself a rejection — and it is how a `runs/` rule
        quietly stops covering `runs2/`."""
        files = [str(p.relative_to(self.out).as_posix())
                 for p in self.out.rglob("*") if p.is_file()]
        for e in self.doc["not_judged"]:
            r = e["path"]
            with self.subTest(rule=r):
                self.assertTrue(
                    any(f.startswith(r) if r.endswith("/") else f == r for f in files),
                    f"{r} matches no file in the package")
                self.assertTrue(e["reason"].strip(), f"{r} has no reason")

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_the_manifest_makes_no_claim_about_quality(self):
        """Routing only. The guessed manifest restated every score, bar and percentage, which
        the spec forbids and which handed a grader a second, drift-prone copy of numbers
        INDEX.json already carries and verify.py already re-derives.

        Checked structurally rather than by scanning for words: `score.js` is a real file in
        every eval suite, so "does the text contain 'score'" is a question about paths, not
        about claims.
        """
        forbidden = {"asserts_passed", "asserts_total", "asserts_percent", "bar_percent",
                     "certified", "certified_results", "model_tier", "tier", "score",
                     "evidence", "disclosures", "iterations", "prompt_sha256",
                     "load_bearing_mapped", "rate_percent", "step_count"}

        def walk(node, path=""):
            if isinstance(node, dict):
                for k, v in node.items():
                    self.assertNotIn(k, forbidden, f"{path}.{k} is a quality claim")
                    walk(v, f"{path}.{k}")
            elif isinstance(node, list):
                for i, v in enumerate(node):
                    walk(v, f"{path}[{i}]")
            else:
                # Every leaf is a path, a name or a reason. The only numbers in a conformant
                # manifest are the two the spec requires.
                if isinstance(node, (int, float)) and not isinstance(node, bool):
                    self.assertIn(path, (".schema_version", ".submission.stage"),
                                  f"{path} = {node} is a number the spec does not ask for")

        walk(self.doc)

    @unittest.skipUnless(yaml, "PyYAML not available")
    def test_every_step_carries_iteration_evidence(self):
        """The log rule: `log_files` per step, or one workflow-level `log`, or rejected."""
        wf_log = (self.doc["workflow"]["artifacts"] or {}).get("log")
        for s in self.doc["workflow"]["steps"]:
            with self.subTest(step=s["name"]):
                self.assertTrue(s.get("log_files") or wf_log)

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
        """R3."""
        self.manifest.write_text(self.manifest.read_text().replace(
            "entry_point: 1-workflow-definition/flow-status.py",
            "entry_point: 1-workflow-definition/NOPE.py"))
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("NOPE.py", r.stdout)

    def test_deleting_a_file_the_manifest_names_fails_verification(self):
        """R3 from the other side: the manifest is unchanged and the package moved."""
        (self.out / pe.STEP_DIR / "triage" / "prompt.md").unlink()
        self.assertEqual(1, self._verify().returncode)

    def test_a_manifest_with_fewer_than_two_steps_fails_verification(self):
        """R2. Describing nothing must not pass: it satisfies every other check trivially,
        and two steps is a structural minimum of Stage 4."""
        self.manifest.write_text(
            "schema_version: 2\nsubmission:\n  stage: 4\nworkflow:\n  steps: []\n")
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("at least 2 steps", r.stdout)

    def test_the_stage_at_the_top_level_instead_of_under_submission_fails(self):
        """The exact shape of the guess this replaced. It has to fail, or the fix is
        unfalsifiable."""
        self.manifest.write_text(self.manifest.read_text().replace(
            "submission:\n  title: delivery-flow\n  stage: 4", "stage: 4\nsubmission:\n  x: y"))
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("stage=None", r.stdout)

    def test_an_unaccounted_file_fails_verification(self):
        """R4, the rule the guessed manifest had no concept of. A file nobody routed and
        nobody excluded is a silent extra, and the grader rejects on it."""
        (self.out / "stray-notes.md").write_text("a file the manifest never mentions\n")
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("stray-notes.md", r.stdout)

    def test_an_exclusion_rule_that_covers_nothing_fails_verification(self):
        """The spec's own words: an exclusion covering nothing is itself a rejection. This is
        how `runs/` silently stops covering a directory that got renamed."""
        self.manifest.write_text(self.manifest.read_text().replace(
            "not_judged:\n", "not_judged:\n  - path: nothing-here/\n    reason: stale rule\n"))
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("nothing-here/", r.stdout)

    def test_an_exclusion_without_a_reason_fails_verification(self):
        """Each exclusion needs a human-meaningful reason; a blank one is an exclusion that
        explains nothing to the reader it exists for."""
        self.manifest.write_text(self.manifest.read_text().replace(
            "not_judged:\n", "not_judged:\n  - path: README.md\n    reason: \"\"\n"))
        self.assertEqual(1, self._verify().returncode)

    def test_a_vcs_directory_fails_verification(self):
        """R5. Never, says the spec, and it is the easiest thing in the world to zip by
        accident."""
        (self.out / ".git").mkdir()
        (self.out / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn(".git", r.stdout)

    def test_a_legacy_agents_manifest_fails_verification(self):
        """R6."""
        (self.out / "agents.json").write_text("{}\n")
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("agents.json", r.stdout)

    def test_a_step_with_no_log_evidence_fails_verification(self):
        """The log rule. Iteration evidence is the thing Stage 3 certification rests on, so a
        step without it is a step making an unbacked claim."""
        text = self.manifest.read_text()
        start = text.index("      log_files:")
        end = text.index("    - name:", start)
        self.manifest.write_text(text[:start] + text[end:])
        r = self._verify()
        self.assertEqual(1, r.returncode)
        self.assertIn("log rule", r.stdout)


if __name__ == "__main__":
    unittest.main()
