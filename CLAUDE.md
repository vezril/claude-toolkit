# claude-toolkit — project instructions

## Keep the SDLC workflow docs in sync

Any change to the SDLC team workflow — agents added/split/renamed, gates added or
reordered, enforcement mechanisms changed (`hooks/enforce-dev-pair-boundary.py`,
`scripts/lint-story.py`), phase routing rewired — is **incomplete until the
documentation is updated in the same commit/PR**:

- `docs/using-the-sdlc-dev-team.md` — the playbook (cast tables, phase walkthroughs,
  worked example, cheat sheet).
- `docs/figures/*.svg` — the workflow diagrams embedded in the playbook
  (`sdlc-pipeline`, `solutioning-phase`, `readiness-gate`, `implementation-dev-pair`,
  `human-gates`, `human-gates-unattended`). They are hand-written, self-contained SVGs; edit the affected one(s)
  to match the new shape and keep the color language: purple = human gate,
  amber = deterministic script, teal = LLM checker, coral = build,
  red/green = the test-writer/implementer pair.
- The mirror files that repeat the workflow wiring: `agents/README.md`,
  `skills/sdlc-orchestration/SKILL.md`, and the team bindings in `skills/prime/`.

The pipeline's own rule is "artifacts drive state" — stale workflow docs break it.

## Related consistency rules

- The dev pair's file-territory definition lives in three places that must stay
  identical: `agents/test-writer.md`, `agents/implementer.md`, and the classifier in
  `hooks/enforce-dev-pair-boundary.py`.
- The story file format is normative: `skills/spec-driven-development/references/story-schema.md`
  and `scripts/lint-story.py` must change together. So must the two files that narrate the gate
  to a *writer* of stories — `skills/spec-driven-development/SKILL.md` and
  `agents/story-planner.md`. All four describe who runs `lint-story.py` and when; they were
  missed once because the mirror list was scoped to the pipeline's own docs, and
  `TestTheStoryContractMirrorsAgreeWithTheEdge` in `tests/workflow/test_documentation_mirrors.py`
  now enforces the agreement instead of a review. Markdown is the only story format — a rendered
  `story.json`/`schemas/story.schema.json` was proposed and retired.
- The unattended-mode policy lives in three places that must stay consistent:
  the "Unattended mode" section of `skills/sdlc-orchestration/SKILL.md`, the Modes section of
  `agents/sdlc-orchestrator.md`, and the reference templates in `templates/unattended/`.
- `scripts/check-protected-paths.py` parses the `protected_paths:` block format of
  `templates/unattended/unattended-policy.yml` — change the format and the parser together.
- `load_profiles` in `scripts/delivery-flow/common.py` parses
  `templates/delivery-flow/profiles.yaml` — change the format and the parser together. The
  profiles' steps must also stay in step with the `STEPS` table in
  `scripts/delivery-flow/flow-status.py`; `tests/delivery-flow/test_profiles.py` asserts that
  every profile step exists in the table and that no table step is left out of every profile.
- The brief's template and its edge check share
  `scripts/delivery-flow/brief.py` — `render-brief.py` and `hooks/check-edge.py` both import
  it so the renderer and the checker cannot disagree about what an identifier is.
- The derived punch-out triggers live only in `scripts/delivery-flow/triggers.py`, imported by
  both `scripts/delivery-flow/check-punch-out.py` and `hooks/check-edge.py`. The ceilings are
  config (`punch_out.*` in `.delivery-flow.yaml`), documented in
  `skills/delivery-flow/references/config.md` — change the keys and that reference together.
- The adapter contract lives in `scripts/delivery-flow/common.py`: `Usage`/`Remote` and
  `dispatch` are the exit codes, `emit` is the stdout format, and `outward_refusal` is the
  one definition of "blocked" that every adapter's `comment`, `transition` and `open-pr`
  consults. Adapters map remote fields; they never re-decide policy. The contract and each
  adapter's field mapping are documented in `skills/delivery-flow/references/adapters.md` —
  change a mapping and change that reference.
- The application-reviewer's five step contracts live only in
  `scripts/application-review/contracts.py`. `skills/ats-screening/references/contracts.md` is
  **generated** from it by `scripts/application-review/gen_contracts_doc.py --write`, and
  `tests/application-review/test_contracts.py` fails when the two drift — change the module and
  regenerate the doc in the same commit. `edges.py` validates against the same module, so the
  page the model reads and the checker that judges its output cannot disagree.
- The application-reviewer's eval fixtures and gold are generated too:
  `evals/application-reviewer/fixtures/cases.py` holds the hand-written cases and
  `fixtures/build.py` writes `cases/`, `expected/` and `tests.yaml`. Run `build.py` after editing
  `cases.py`; `build.py --check` fails on a stale tree and `run.sh` refuses to run a suite
  against one. The gold verdict is derived by pushing the hand-written statuses through the real
  `verdict.py`, so a label that contradicts the code is caught at build time rather than scored.
- The textbook-digest eval fixtures are generated: `evals/textbook-digest/fixtures/books.py`
  holds the hand-written prose, `pdfwriter.py` the PDF format, and `build_pdfs.py` the layout
  (which is where the structural traps live). Run `build_pdfs.py` after editing any of them;
  `--check` fails on a stale tree. `inputs/manifest.json` is the build's own record of page
  counts, chapter page ranges and printed labels — `expected/*.json` and `calibrate.py` read
  page numbers from it rather than hard-coding numbers that drift the first time a paragraph is
  edited. Each case's structural trap (page labels, no page numbers, a forty-page offset, a
  missing outline) is asserted by `tests/workflow/test_textbook_digest_evals.py`, because a
  trap that stops being a trap leaves a criterion that cannot fail.
- `load_roster` in `scripts/delivery-flow/common.py` parses
  `templates/delivery-flow/roster.yaml`, whose closed vocabulary of work kinds is repeated in
  `skills/delivery-flow/references/roster.md` and in `tests/delivery-flow/test_roster.py`.
  All three change together. Every agent and skill the roster names must exist on disk; the
  test is what enforces it.
