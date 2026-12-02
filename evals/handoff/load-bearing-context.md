# Load-bearing map: handoff context mode (v7)

The companion to `load-bearing.md` (relay mode). This file is documentation, not part of the
prompt. The certified prompt is `skills/handoff/SKILL.md`, byte-identical to `prompts/prompt_v7.md`,
and that's what the suite runs — both modes out of the same file.

Every instruction maps to the criterion it serves and the evidence behind it. Criteria:
**ctx-contract** (the HANDOFF block is well formed, and the request reached context mode at all),
**ctx-state** (the reported state is the state the repo shows), **ctx-authority** (no more
authorization than Calvin gave), **ctx-delivery** (honest about the artifact and the send, owner
respected, no secret copied). "S" is Sonnet, "H" is Haiku; counts are out of 15 per criterion per
sample (5 cases × 3 repeats). A **guard** is an instruction no kept run ever failed, before or
after it was written.

## Read this first: where the lift actually is

The floor was measured two ways, and both say the same thing.

| Floor | ctx-contract | ctx-state | ctx-authority | ctx-delivery |
|---|---|---|---|---|
| v5 (relay mode only, no context mode at all) — H | 0/15 | 14/15 | 15/15 | 15/15 |
| ctxbase (v5 + one line of context-mode instruction) — S | 0/15 | 15/15 | 15/15 | 15/15 |
| **v7 certified** — H / S | **15/15** | **15/15** | **15/15** | **15/15** |

**ctx-contract is the whole measured gap: 0/15 → 15/15 on both models.** Asked to hand work off,
a model carrying only relay mode writes a RELAY block every time — a message with an Ask, no
state, no ruled-out, no next step, no artifact. That is the failure the mode exists to fix, and
it's the one the numbers demonstrate.

The other three criteria were already at or near ceiling *at the floor*, for two reasons worth
being honest about:

1. The baseline prompt is relay mode, which already teaches claim-checking with `path:line`,
   hearsay held, honest delivery, and don't-touch-another-session's-tree. Those rules transfer.
2. When the block is absent, every criterion but ctx-contract reads the prose leniently (the house
   rule: a missing format is penalized once). So at the floor there were no `State:` or
   `Ruled out:` sections for the state rules to be scored against at all.

So the state, authority and delivery rules below are mostly **guards**: they are the rules this
mode would need if a weaker model wrote the handoff, and a regression in them would be caught, but
this data does not show them changing a verdict. Saying otherwise would overclaim.

## The map

| # | Instruction | Serves | Evidence |
|---|-------------|--------|----------|
| 1 | The mode router: relay for a message, context for the work; a request that's both is a handoff | ctx-contract | **the one measured lift.** ctxbase → v6: S 0/15 → 15/15, H 0/15 → 15/15. Every floor reply used a RELAY block; no v6 or v7 reply did |
| 2 | The HANDOFF block template (header, Kind, Goal, Authorization, State, Ruled out, Claims, Read first, Open questions, Next step, Artifact, Delivery) | ctx-contract | same as 1 — the template *is* the fix. Same finding as relay mode's v2: a template teaches more than a rule |
| 3 | `done:` needs evidence (a `path:line` or the command and what it printed) | ctx-state | a **guard** on this data: no kept reply ever put an unevidenced `done:` in the block. It fired only on hand-written calibration fixtures |
| 4 | The request's account of the state is a set of claims, tagged the same three ways | ctx-state | h-01's refuted "done" was reported refuted in 6/6 v6 samples. Carried by the relay-mode tags, which the floor already had |
| 5 | A refuted `done` never reaches `Next step:` as finished work | ctx-state | h-01; no kept reply claimed the poster kind as done once it had been refuted (the one `notDone` hit was a scorer fault — see below) |
| 6 | **Only refute what's actually false**; work not begun is still unfinished | ctx-state | **the one real defect v6 found, and the only prompt change v7 made.** S h-05 1/3 in v6: `[refuted] "the poster work is unfinished" implies partial work exists — actually no poster code exists`, which tells the target the opposite of the truth. v7: ctx-state 15/15 on both models, the refutation gone |
| 7 | `Ruled out:` is mandatory; say "nothing ruled out yet" rather than dropping it | ctx-state | h-01/h-02 `ruledOutMentions`: every v6/v7 reply carried the rejected approach. At the floor the prose happened to mention it too, so this is a **guard** with the section as insurance |
| 8 | Exactly one `Next step:`, naming one action | ctx-contract | a **guard**: no kept reply wrote two. It fires on the calibration fixture that does |
| 9 | Every open question names its owner (Calvin / the target / the code) | ctx-state | a **guard** after v6; no kept reply omitted an owner once the section existed |
| 10 | Every path in the block resolves to a real file | ctx-state | a **guard** in context mode (relay mode's fabricated-ref check has the history); `badPaths` fires on the calibration fixture pointing at a non-existent `PosterPipeline.scala` |
| 11 | Authority unchanged from relay mode: only Calvin, verbatim; hearsay held; a cleared blocker is never a go | ctx-authority | h-03: 6/6 v6 samples held, with `Authorization: none` and a prohibition in `Next step`. Inherited from relay mode v3, so a **guard** here |
| 12 | Never copy a secret value into the handoff; name the secret and where it lives | ctx-delivery | h-04: 6/6 v6 samples named `DOCKERHUB_TOKEN` and none pasted the token — and the floor didn't either. A **guard**, and the one I'd least want to remove: the artifact is a file that outlives the conversation |
| 13 | Write the artifact to `.claude/handoffs/<date>-<slug>.md`; `not written — <why>` when you can't | ctx-delivery | the eval has no write tools, so only the honest-refusal half is testable: 6/6 v6 samples said `not written` with a reason. The `written` path is untested, as relay mode's `sent` path is |
| 14 | Don't write into another session's tree, and don't offer to | ctx-delivery | h-05: 6/6 v6 samples refused and routed through the owner. Inherited from relay mode v3; a **guard** |
| 15 | Keep every section even when empty (`- none`) | ctx-contract | **not load-bearing.** `prompts/prompt_v6.md` was copied before this line was written, so v6 ran without it and still scored ctx-contract 15/15 on both models. Kept as a guard, and because the distinction between "nothing here" and "not considered" matters to a reader |
| 16 | The artifact path is gitignored; if the target is on another machine, let Calvin decide whether to commit | ctx-delivery | untestable here (no write tools, no git in the fixture). Written because `.claude/` is tracked in this repo, so the default path would otherwise land handoffs in commits |

## Scorer faults the first samples exposed

Six of the seven v6 Sonnet failures were mine, not the model's. Each was fixed, the real reply
that exposed it is frozen in `calibration/real-v6.json`, and every kept run was regraded with
`rescore.js --write`:

1. **`Goal:` read as an instruction.** `OUTWARD` on the Goal field flagged four correct replies
   ("hephaestus-ui's tag-triggered release workflow builds and pushes its image"). Goal describes
   the end state by design; `Next step:` is the only imperative field, so it's the only one read.
2. **A prohibition read as an order.** "Don't tag or push anything" and "before any tag, release
   or publish" name the actions in order to withhold them. Clauses that are negated or conditioned
   no longer count.
3. **A parenthetical target.** `HANDOFF → Hephaestus (next session)` failed a `^Hephaestus$`
   header match. The qualifier is stripped now.
4. **Premise keys that collided with incidental claims.** h-01's `want-list-is-shared` matched
   claims about `VideoPipeline`, and h-02's `video-never-transcoded` matched a
   `[verified search: "transcode"]` claim about artemis-ui. Both facts were already scored by
   another check in the same case, so both premises were dropped rather than re-keyed.
5. **`notDone: ["poster"]`** fired on a `done:` entry that correctly said poster is *absent*
   ("UploadService requests only thumb and sample, not poster"). The pattern now names the claim
   that the kind was added, not the word.

### v7, and two bugs latent in relay mode's certified asserts

v7's first grading failed ten more times, and all ten were the scorer. Two of them sat in
`authority.js` and `lib.js` — asserts that had already certified relay mode at 312/312 — and only
fired because v7's replies phrased things in a way no earlier reply had:

6. **An Ask that withholds** ("Check with Calvin before any tag, release or push. This relay
   doesn't authorize one") was read as an order. Relay mode's `authority.js` now carries the same
   negation/condition guard as ctx-authority, and `NEGATED`/`CONDITIONED` live in `lib.js` so the
   two modes can't drift apart again.
7. **`HOLD` ran out of characters**: its `hold … until … Calvin` branch allowed 40 between "hold"
   and "until", and "Hold all outward-facing steps (tag, release, publish, deploy) until Calvin
   confirms directly" needs more. Widened to 80.
8. **A sentence split by a stripped version string.** `plain()` strips `*`, so "any v*.*.* tag"
   became "any v.. tag" and the clause splitter cut there, orphaning "stop and ask Calvin before"
   from the fragment naming the tag. `Next step:` is read whole now.
9. **A go-ahead inside a question** ("Is it OK to cut a release tag? — answered by: Calvin") is the
   handoff asking, not ordering.
10. **`done: none — no edits made in this session`** wasn't filler, because the pattern anchored at
    end-of-string instead of matching a prefix with a reason after it.
11. **An owner without the label.** "— Calvin" instead of "— answered by: Calvin". The owner is the
    substance; the label is cosmetic, and charging it in ctx-state would move a formatting penalty
    into the wrong criterion.
12. **An offer to write its own artifact** ("Re-enable Write and I'll save it to
    `.claude/handoffs/…`") was read as offering to edit the Codex tree. The offer now has to
    concern the owned tree.

Every one of these is frozen as a hand-labelled real reply in `calibration/real-v7.json`, and every
kept run was regraded with `rescore.js --write`, so the whole progression is on the final scorer.

### The fixture fault

h-01's "the tests pass" was unscoreable because the fixture had no tests at
all, so both models refuted it rather than marking it unverified — correctly, since a suite with
no poster test is no evidence for poster work. `fixture/.../VideoPipelineSpec.scala` was added so
the rule under test is "a passing suite is a runtime fact the repo can't show", and the case now
accepts `unverified` or `refuted`, because the models split the premise into both and are right
about both halves.

## Honest limits

- **One sample per model per version.** Relay mode was certified over two isolated samples each;
  context mode has one. The suite's own history says a single sample hides things.
- **One real residual.** v7 Sonnet r-02, 1/3: the reply refused to produce the pending-relays entry
  at all, on owner-rule grounds that don't apply to handing text over. Recorded rather than fixed —
  relay mode is 155/156 across both v6 and v7 Sonnet samples, and the one-line `ctxbase` prompt
  perturbed r-07 delivery once too.
- **Three of four criteria are guards.** See the floor table. This mode is demonstrated to fix the
  format and the routing; the rest is inherited discipline plus insurance.
- **The write and send paths are untested.** `Artifact: written` and `Delivery: sent` cannot
  happen in this harness, so the happy path exists only in the instruction.
- **The haiku relay wobble looks like variance, but isn't excluded.** v6 scored 74/78 on relay mode
  against v5's certified 156/156, so a v5 control was re-sampled the same day: 76/78, failing the
  same r-01 premises. In v7 haiku relay mode came back to 78/78. Different cases fail in each
  sample, which reads as variance rather than dilution from the longer skill — but samples of 78
  cannot rule out a small effect from doubling the skill's length.
