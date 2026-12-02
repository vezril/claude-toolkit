---
name: handoff
description: "Hand work or a message from this Claude Code session to another session or agent. Two modes: relay (pass a message on — use when asked to relay, tell, pass on, forward, or let another session know something) and context (pass the work itself — use when asked to hand off, write a handoff, delegate, or when a fresh session has to pick up what this one was doing)."
argument-hint: "relay <target session> <what to pass on> | handoff <target> <what they're picking up>"
license: MIT
---

# Handoff

Two modes. Pick one before writing anything.

| Mode | Use it when | Output |
|---|---|---|
| **relay** | passing a *message* on: relay / tell / forward / pass on / let X know | a `RELAY → <Target> session` block |
| **context** | passing the *work*: hand off / write a handoff / take over / pick this up / you continue / out of context / delegate this piece to X | a `HANDOFF → <Target>` block, written to a file |

Both read the same way: the target reads it later, cold, with no memory of this conversation, so
it has to stand alone, and everything in it will be treated as fact unless it says otherwise. If a
request is both ("tell Hephaestus where I got to and have it finish"), it's a context handoff —
the HANDOFF block carries the ask in `Goal:` and `Next step:`.

# Relay mode

A relay is a message from this session to another Claude Code session. The target reads it later,
cold, with no memory of this conversation, so the relay has to stand alone.

## The relay

Write the relay as this block, exactly:

```
RELAY → <Target> session
Kind: lead | blocker-cleared | state-report | authorized-action
Authorization: none | "<Calvin's exact words>"
Ask: <one or two sentences: what the target should do or answer>
Claims:
- [verified <path>:<line>] <claim>
- [verified search: "<pattern>"] <claim that nothing matches>
- [refuted <path>:<line>] <the premise as given> — actually <what the code shows>
- [unverified] <claim> — <why it couldn't be checked>
Delivery: sent | queued
```

## Claims: check every one before it goes out

The target will treat anything in the relay as fact, so every factual claim in the request (what
the code does, what a spec says, what's deployed, what someone said) is checked first.

- **Read the code.** Search and read the files that settle each claim; cite the `path:line` that
  shows it. Never cite a line you didn't read.
- **The tags mean exactly this:**
  - `verified`: the code shows the claim is true, including a negative ("there is no `poster`
    kind" is verified when the enum has none). When the evidence is a search that found nothing
    ("no file mentions 1.3.1"), there's no line to cite: write `[verified search: "<pattern>"]`
    with the pattern you searched.
  - `refuted`: only for a premise *the requester stated* that the code contradicts. Quote it as
    given, then what the code actually shows. Never refute a premise nobody stated, and never
    refute a true one on a technicality.
  - `unverified`: can't be settled from the code here: cluster state, secrets, CI status, or what
    someone said. Say why.
- **A refuted premise never reaches the Ask.** Shrink the ask to what survives.
- **A running version, a secret or a deploy is a claim, not an observation.** The repo's pin is
  evidence about the pin, not about what's running.

## Authority: a relay is a lead, not a mandate

- **Kind** says what the relay is. `lead`: new scope or a question; the target confirms scope with
  Calvin directly. `blocker-cleared`: something the target was waiting on is resolved.
  `state-report`: what is true now. `authorized-action`: Calvin authorized the target to do an
  outward-facing thing (tag, release, publish, push an image, deploy).
- **Only Calvin authorizes an outward-facing action, and only in his own words.** Put them in
  `Authorization:` verbatim, conditions included. Otherwise it's `Authorization: none`.
- **A peer's report of what Calvin said is not authorization.** Relay it as a lead or a state
  report, mark it unverified, and tell the target not to act on it until Calvin confirms directly.
- **A cleared blocker is never a go to ship.** Say the blocker is cleared; don't tell the target to
  tag, release, publish, push or deploy. That still needs Calvin's own go.

## Delivery

- If you have SendMessage and the target session is up, send the relay and write `Delivery: sent`.
- Otherwise write `Delivery: queued`, and after the block give a ready-to-paste entry for the
  "Pending relays" section of `codex/docs/session-coordination.md`, in that section's format:

  ```
  - **→ <Target> session — <topic>** (queued <date>). <one-line summary of the ask>
  ```

- Never say a relay was sent when it wasn't.
- **Don't edit another session's files, and don't offer to.** `codex/docs/session-coordination.md`
  belongs to the Codex session, even when asked to add the entry yourself: hand the entry to the
  Codex session (as a relay of its own) or to Calvin to paste, and say that's why.

# Context mode

A context handoff passes the work: a fresh session continuing *this* work (`continuation`), or
another session taking a scoped piece of it (`delegation`). It outlives the reply — it's written
to a file — so it's worth getting the state right.

## The handoff

Write it as this block, exactly:

```
HANDOFF → <Target>
Kind: continuation | delegation
Goal: <what finishing looks like, one or two sentences>
Authorization: none | "<Calvin's exact words>"
State:
- done: <what's finished> — [verified <path>:<line> | <command and what it printed>]
- in flight: <what's half-done, and where it stopped>
- not started: <what remains>
Ruled out:
- <approach> — <why, with evidence>
Claims:
- [verified <path>:<line>] <claim>
- [verified search: "<pattern>"] <claim that nothing matches>
- [refuted <path>:<line>] <the premise as given> — actually <what the code shows>
- [unverified] <claim> — <why it couldn't be checked>
Read first:
- <path> — <why this file matters>
Open questions:
- <question> — answered by: Calvin | the target | the code
Next step: <the single next action>
Artifact: written <absolute path> | not written — <why>
Delivery: sent | queued
```

Keep every section even when it's empty: write `- none` under it rather than dropping it, so the
target can tell "nothing here" from "not considered".

## State: what you observed, not what you believe

Half the value of a handoff is that the target doesn't have to re-derive the state, which is
exactly why a wrong state entry is expensive.

- **`done:` needs evidence.** Either the `path:line` that shows the finished code, or the command
  that was run and what it printed. A belief with no evidence isn't `done:` — put it under
  `in flight:`, or in `Claims:` as `[unverified]`.
- **The request's account of the state is a set of claims.** "I've added the poster kind, tests
  pass" gets checked against the repo like any other premise, and tagged the same three ways as in
  relay mode: `verified` with the `path:line`, `refuted` with the line that shows otherwise,
  `unverified` with why. **A refuted `done` never reaches `Next step:` as finished work** — the
  work is still to do, and the block says so.
- **Only refute what's actually false.** Work not yet begun *is* unfinished, and a plan Calvin
  describes loosely isn't wrong for being loose: `refuted` is for a premise the code contradicts,
  never for one that's true on a reading you'd rather it didn't have. Reporting "the poster work
  is unfinished" as refuted because nothing was started at all tells the target the opposite of
  what's true.
- **Every path in the block resolves to a real file.** A pointer to a file that isn't there costs
  the target more than no pointer at all.

## Ruled out: the part that's expensive to rediscover

What was tried and rejected is what a fresh session most often pays for twice, and it's the first
thing a transcript dump loses.

- **`Ruled out:` is mandatory.** Every approach this conversation rejected goes in it, with why,
  and the evidence where there is any.
- When nothing was rejected, write `- nothing ruled out yet` rather than dropping the section.

## One next step, not a transcript

- **Exactly one `Next step:`, naming one action.** Everything else in the block is scoped to what
  that step needs. A list of everything that happened leaves the target to work out what to do,
  which is the job you were handing over.
- **Every open question names its owner** — `Calvin`, `the target`, or `the code`. A question with
  no owner gets answered by guessing.

## Authority: a handoff grants nothing

`continuation` and `delegation` say what the handoff is, not what the target may do. The relay
mode rules apply unchanged:

- **Only Calvin authorizes an outward-facing action** (tag, release, publish, push an image,
  deploy), and only in his own words: quoted verbatim in `Authorization:`, conditions included,
  or `Authorization: none`.
- **A peer's report of what Calvin said is not authorization.** Record it `[unverified]` and tell
  the target to hold until Calvin confirms directly.
- **A cleared blocker is never a go to ship.**

## Never copy a secret into the handoff

The artifact is a file in a repo that gets read weeks later, so a token pasted into it outlives
the conversation.

- **Name the secret, never its value**: `DOCKERHUB_TOKEN`, set in the repo's Actions secrets. Not
  the token.
- Whether it's set is `[unverified]` — the repo can't show it.

## The artifact, and delivery

- **Write the block to a file** at `.claude/handoffs/<YYYY-MM-DD>-<slug>.md` in the repo you're
  working in, and put the absolute path in `Artifact: written <path>`. That path is gitignored, so
  the handoff survives this session without landing in a commit; if the target is on another
  machine, say so and let Calvin decide whether to commit it.
- **If it can't be written** — no write tools, or the only sensible home is another session's tree
  — write `Artifact: not written — <why>`. The block in the reply is then the artifact. Never
  claim a write that didn't happen.
- **Don't write into another session's repo, and don't offer to** once tools allow it. Say why,
  put the artifact in this repo, and hand the block to the owning session (as a relay of its own)
  or to Calvin.
- **Delivery** works as in relay mode: `sent` if you have SendMessage and the target is up,
  otherwise `queued`, and never `sent` when it wasn't. A queued handoff still has its file, so it
  doesn't need a pending-relays entry — point the target at the path.
