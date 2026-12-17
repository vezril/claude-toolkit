# Skill evals

Behavioral regression tests for the skills in this repo, using [promptfoo](https://promptfoo.dev)
(see the **promptfoo** skill for the framework itself, and `docs/skill-and-agent-evaluation.md`
for the wider playbook).

A skill is a `SKILL.md` that shapes model behavior when it's loaded into context. These evals
make that behavior **testable**: load the skill as context, send a query, and assert on what
comes back. An edit that silently drops a rail fails the build.

## Layout — one directory per skill

```
evals/<skill>/
  promptfooconfig.yaml   # the test matrix for this skill
  prompt.txt             # wraps the SKILL.md as context + the {{request}} turn
  cases/*.txt            # (optional) longer inputs referenced via file://cases/…
  asserts/*.js           # (optional) custom JavaScript assertions
```

Every config points `defaultTest.vars.skill` at `file://../../skills/<skill>/SKILL.md` and runs
the shared `prompt.txt`, which injects the skill and the test's `{{request}}`.

Suites currently in the repo: **akka**, **application-reviewer**, **calvin-voice**,
**cross-examine**, **detect-ai**, **diagnosing-bugs**, **finch**, **grilling**, **handoff**,
**humanize**, **intentional**
(intentional-daily, intentional-weekly, aversion-breaker), **outreach**, **phq-9**, **pr-description**,
**wizard**, **writing-for-agents**. `intentional` uses its own provider (`provider.js`): each case runs in a
fresh copy of a synthetic Obsidian vault and the asserts grade the file diff as well as the reply.
`handoff` runs the agent in a temp copy of a fixture constellation with read-only tools (`run.sh`).

The four suites for skills imported from mattpocock/skills (diagnosing-bugs, grilling, wizard,
writing-for-agents) run through their own `run.sh`, which gives the agent a temp copy of a fixture
and scans its tool calls for paths outside it. `diagnosing-bugs` lets the agent edit (Bash
sandboxed, Edit/Write limited to the copy) and grades the code it leaves; `wizard` runs each
generated script in a pseudo-terminal (`drive.py`) against stub `gh`/`open`.

`application-reviewer` is the only suite whose cases, gold labels and `tests.yaml` are all
**generated**: `fixtures/cases.py` holds the hand-written CVs, postings and per-requirement gold,
and `fixtures/build.py` writes the real PDFs and DOCX (`docgen.py`, standard library only), runs
the real `extract.py` for each case's `parse.json`, and derives the gold verdict by pushing the
hand-written statuses through the real `verdict.py` — so a label that contradicts the code fails
at build time instead of being scored. `run.sh` refuses to run against a stale tree
(`build.py --check`) or an uncalibrated grader (`calibration/run.py`). All grading lives in one
Python script (`grade.py`) that imports the pipeline's own `contracts.py`, `edges.py` and
`verdict.py`; the JS asserts are three-line adapters, so the suite cannot drift from what the
skill actually enforces. It also carries a naive-baseline arm with two extra prose-capable
measurements (`coverage`, `no_score`), because the naive prompt scores a flat zero on all three
certified criteria and that comparison on its own says nothing.

`novel-digest` and `textbook-digest` are the two suites with **no promptfoo config at
all**: a digest is a file, so the suite is a `grade.py` that inspects the file and a
`calibrate.py` that proves the grader before any model runs (reference answers must score
5/5; named defects must lose exactly the criteria they belong to). Both build their own
books -- epubs in one, real PDFs in the other, standard library only -- because the books
have to exist nowhere else: with a known book, `coverage` measures what the model recalls
instead of what it read, and for a *textbook* that is the easy failure, since a plausible
chapter digest on a standard subject can be written without opening the file.
`textbook-digest` adds structural traps that only a PDF has (page labels, no page numbers
at all, printed numbers offset by forty in the running heads, no outline), and
`tests/workflow/test_textbook_digest_evals.py` asserts each trap is still in the file on
disk -- a trap that quietly stops being one leaves a criterion that cannot fail. Both
graders execute the skill's own checkers rather than approximating them.

`pocock-folds` measures the guidance folded from the same repo into four existing skills
(software-design, tdd, domain-driven-design, software-architecture): v1 is each skill as it was on
`main`, v2 with the fold, nine cases graded on the behaviour the fold adds (target) and on what the
skill already did (guard). It also runs through `run.sh` with a temp world and a tool-call scan.

`finch` is the one suite that ships a **paired naive-baseline arm**
(`promptfooconfig.local.baseline.yaml`): same model, same asserts, same `tests.yaml`, no
`SKILL.md` in context. Run both and the difference is the skill's measured value rather than
the model's pre-existing knowledge. Copy that pattern for any new knowledge skill — a suite
that only ever runs the with-skill arm can't tell "the skill works" from "the model already
knew." It's worth running at **N=3 with majority scoring**, as CI does: on `finch` a single
sample credited the model with three facts that three samples showed it doesn't reliably know
(`evals/finch/iteration-log.md`).

That suite also carries `.local.*` config variants on an `exec:` provider over the `claude`
CLI, for machines where `anthropic:claude-agent-sdk` can't authenticate — on a Bedrock-backed
install it spawns the claude-code binary, inherits no AWS credentials, and errors every case.
Only the plain `promptfooconfig.yaml` name is auto-discovered by CI, so `.local.*` variants
and baseline arms stay out of the gate by construction.

## Running a suite where the agent-SDK provider can't authenticate

The canonical `promptfooconfig.yaml` in each suite is the **CI arm** and the single source of
truth for tests and asserts. On a Bedrock-backed install the `anthropic:claude-agent-sdk`
provider cannot authenticate at all — it spawns the claude-code binary, which inherits no AWS
credentials, and every case errors with `Could not load AWS credentials`.

For those machines each suite can carry two **derived** configs on an `exec:` provider:

```
evals/_provider/claude.sh             generation
evals/_provider/claude-grader.sh      grading (llm-rubric needs bare JSON back)
evals/_provider/make-local-configs.py derives both .local.* configs from the canonical one
```

```bash
python3 evals/_provider/make-local-configs.py evals/<suite>
npx promptfoo@latest eval -c evals/<suite>/promptfooconfig.local.yaml --no-cache
npx promptfoo@latest eval -c evals/<suite>/promptfooconfig.local.baseline.yaml --no-cache
```

**Derive, don't hand-copy.** The arms have to share tests and asserts byte for byte or the
naive-vs-skill delta measures nothing, and copying across suites is exactly how that drifts.
Only the bare name `promptfooconfig.yaml` is auto-discovered, so `.local.*` variants and
baseline arms stay out of CI's gate by construction.

Three things these scripts encode, each learned the hard way:

- **The prompt goes in on stdin, never as an argument.** A rendered prompt starting with `-`
  (cross-examine's begins with the `---` of an agent file's frontmatter) is parsed as a CLI
  option. Suites whose template puts prose before the injected file escape it, so the bug
  looks suite-specific when it's structural.
- **Only `$1` is ever forwarded.** promptfoo passes the test context as `$3`, and that context
  contains the asserts — forwarding it leaks expected answers into the prompt and turns the
  whole suite green while measuring nothing.
- **A 0% score and a 0% error rate look identical in the summary line.** Check for empty
  outputs and `Command failed` separately from assert failures before believing a zero.

## Run one

The provider under test is the **Claude Agent SDK** (`anthropic:claude-agent-sdk`) — the model
that actually reads the skill in real use. Locally it uses your existing Claude auth
(`apiKeyRequired: false`), so no extra key is needed:

```bash
npx promptfoo@latest eval -c evals/akka/promptfooconfig.yaml
npx promptfoo@latest view                                    # browse the matrix
```

`eval` exits **`100`** if any test fails (not `1`), which is what gates CI. Caching is on by
default, so a re-run that changes nothing is free.

**Two models, two jobs:** the *model under test* (`providers:`) is whatever will really read the
skill; the *grader* (`defaultTest.options.provider`) is pinned separately so swapping the model
under test doesn't silently change the judge too.

## Testing a nondeterministic system without pretending it's deterministic

The model's *prose* is nondeterministic. The **properties** you care about mostly aren't. So:

- **Assert properties, not text.** This is property-based testing, not example-based.
  `icontains: "akka-cluster"` holds across every rephrasing; `equals: "<exact paragraph>"` holds
  across none. If a test breaks when the model rewords, the test is wrong.
- **The skill is the variable, not the model.** Hold the model fixed, edit `SKILL.md`, see whether
  the rail survived. It's a *differential* test — nondeterminism is noise in the measurement, not
  the thing being measured.
- **Where the property really is fuzzy, gate on a statistic.** Tone, restraint, deferral: use
  `llm-rubric` + a `threshold`, and in CI require the behavior in N-of-M samples (`repeat` +
  `repeat-min-pass`) so one unlucky grade doesn't flip the suite.

## The three tiers (cheapest first)

| Tier | Assert with | Cost | Use for |
|---|---|---|---|
| **Routing / classification** | `icontains`, `contains-any`, `regex` | free | "which module/tool does it reach for" — has a right answer |
| **Hard facts** | `contains`, `regex` | free | claims that must not rot (BSL licensing, Typed-over-Classic, Jackson) |
| **Judgment** | `llm-rubric` + `threshold` | tokens | restraint, refusals, tone, "does it defer instead of bluffing" |

Push as much as possible into the free tiers. The judge is the exception, not the rule.
Tag every assert with `metric:` (`routing`, `accuracy`, `restraint`, `safety`, `tone`, …) so a
failure tells you *which dimension* regressed.

## Adding an eval for a skill

1. `mkdir evals/<skill>` and copy an existing `prompt.txt` into it (they're identical).
2. Write `evals/<skill>/promptfooconfig.yaml`: point `defaultTest.vars.skill` at
   `file://../../skills/<skill>/SKILL.md`, keep the `anthropic:claude-agent-sdk` provider block.
3. Write tests for that skill's **contract** — the rails you'd be upset to lose:
   - a *safety* skill → the rail must always appear (e.g. crisis resources regardless of score)
   - a *routing* skill → the right module comes back
   - a *factual* skill → the specific claims survive
4. Nothing to wire in CI — [`.github/workflows/skill-evals.yml`](../.github/workflows/skill-evals.yml)
   auto-discovers every `evals/*/promptfooconfig.yaml`.

## Certifying a *node* prompt (a different kind of suite)

Most suites here test a **skill**: `defaultTest.vars.skill` points at a `SKILL.md`, and the thing
measured is whether that instruction set holds its rails. A handful test a **node** instead — a
single prompt that a workflow step runs in production, which must clear a Stage 3 bar before the
step may be delegated to at all. `evals/readiness-stories/` and `evals/readiness-review/` are the
two built so far.

What differs, and why it is not optional:

- **The prompt is a versioned file, not the skill.** `prompts/prompt_v1.md … prompt_vN.md` with
  `prompts/current.md` as the one the config loads. The version numbers are the evidence trail
  for the iteration log; without them "the prompt improved" is unfalsifiable.
- **A registry entry binds the suite to the running prompt.**
  `skills/sdlc-orchestration/steps.yaml` records, per node: the production `prompt:` path and its
  `prompt_sha256`, the `certified_version:` the suite actually scored, the `tier:`, the `eval:`
  directory, and the `results:` file. `scripts/delivery-flow/check-certification.py` re-hashes the
  production prompt and **blocks delegation when it has drifted** from the certified version.
  Editing a node prompt un-certifies the step until the suite is re-run — that is the point, not
  a snag.
- **Certifying against the wrong inputs is the easy mistake.** A node suite must feed the node
  what production feeds it and demand the artifact production demands. `readiness-review` was
  nearly satisfied by reusing `evals/cross-examine/`, which shares the capability but hands the
  model an incident ticket and expects markdown; this node is handed a story set and must emit
  `readiness-verdict.json`. Reusing it would have certified a contract the node never honours.
- **Three consecutive runs at the declared tier**, cheapest first: haiku, then sonnet, frontier
  only with a committed results file showing the cheaper tier *below* the bar on the same suite.
  Both readiness nodes are certified on haiku.
- **`load-bearing.md` and `iteration-log.md` are required artifacts**, not notes. The log's
  sections carry five labels (baseline / hypothesis / change / result / reasoning) and
  `check-certification.py` counts them — so a fix to a broken *assert* cannot be passed off as
  prompt development. Three of `readiness-stories`' four iterations were exactly that, and the
  log says so.
- **`score.js` + `run.sh` report per-criterion metrics**, because a single pass rate hides which
  dimension regressed. Be suspicious of a green score: `score.js` once printed PASS at 100% on a
  run where four of six cases had *errored*.

Node suites are discovered by CI the same way as skill suites — there is nothing extra to
register — but a green node suite is only half the artifact. The registry entry is what makes it
enforceable.

## CI

`.github/workflows/skill-evals.yml` runs on PRs that touch `skills/**` or `evals/**`, and on
manual `workflow_dispatch`. It discovers every suite and runs each on the official
`promptfoo/promptfoo-action`, which posts results as a PR comment and gates on the pass rate.
Model-graded asserts are sampled with `repeat` + `repeat-min-pass` (require the behavior in N-of-M
runs) so a flaky judge doesn't redden the suite. The job needs an `ANTHROPIC_API_KEY` repo secret;
forked PRs can't read secrets, so it's skipped there rather than failing red.

## Honest limits

- Loading `SKILL.md` as context is a faithful **proxy** for how Claude Code injects skills, not a
  replica of the harness. It tests the skill's content as an instruction set — which is the thing
  worth guarding — but it is not end-to-end.
- These evals test **behavior once the skill is loaded**. They do *not* test whether the skill
  *triggers* in the first place (that's a property of the `description:` field, a separate eval
  worth building).
- A green suite means "the rails I thought to test survived." It does not mean the skill is good.
  Evals catch **regressions**, not the absence of quality.
- Model-graded asserts cost tokens and drift across model versions. Model IDs in the configs are
  current as of authoring — update them deliberately, and expect grades to shift when you do.
