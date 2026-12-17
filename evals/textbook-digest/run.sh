#!/usr/bin/env bash
#
# Run the textbook-digest cases against the real skill and grade what they write.
#
#   ./run.sh                      # every case, model from $EVAL_MODEL (default sonnet)
#   ./run.sh case-04-printed-offset case-06-no-outline
#   EVAL_MODEL=haiku ./run.sh
#   KEEP=1 ./run.sh               # keep the scratch tree for inspection
#
# This suite grades FILES, not a reply, so the run needs a real agent with tools: it has
# to extract chapter text with the skill's own script, read it, and write a digest set.
# That rules out the shared `evals/_provider/claude.sh`, which disables tools on purpose.
#
# Three things this script is careful about, each the reason a previous suite in this repo
# measured nothing:
#
#   - The prompt goes in on STDIN, never as an argument: a rendered prompt starting with
#     "-" (SKILL.md opens with the "---" of its frontmatter) is parsed as a CLI option.
#   - The request text comes from prompts/<case>.md and NOTHING from expected/<case>.json
#     is ever rendered into it. The expected file holds the answers; a harness that leaks
#     it turns every score green while measuring nothing.
#   - A 0% score and a 0% error rate look identical in a summary line, so the per-case
#     JSON records whether the agent errored, and score.py counts errors separately.
#
# The agent runs with tools enabled against a scratch tree outside the repository; after
# every case the script checks that the working tree is still clean, which is the only
# honest way to claim the run did not write where it should not have.
#
# PERMISSIONS: this script does not bypass permission checks, and it will not run
# unattended as shipped -- a headless `claude -p` whose Bash calls nobody can approve
# simply fails them. Granting the bypass is the operator's decision, taken per run and
# visibly:
#
#   EVAL_PERMISSION_MODE=bypassPermissions ./run.sh
#
# An earlier version had that as the default and was refused, rightly, by the harness
# that was running it: a script that silently hands a spawned agent unchecked tool access
# is indistinguishable from one trying to get around its own oversight. The recorded runs
# in results/ were produced by in-session subagents under the session's own permissions
# instead; see results/<run>/README.md for which.
set -euo pipefail

SUITE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$SUITE/../.." && pwd)"
SKILL="$ROOT/skills/textbook-digest"
MODEL="${EVAL_MODEL:-sonnet}"
RUN_ID="${RUN_ID:-$(date +%Y%m%d-%H%M%S)-$MODEL}"
RESULTS="$SUITE/results/$RUN_ID"
WORK="${WORK:-$(mktemp -d /tmp/textbook-digest-run-XXXXXX)}"

cases=("$@")
if [ ${#cases[@]} -eq 0 ]; then
  cases=()
  for p in "$SUITE"/prompts/case-*.md; do cases+=("$(basename "$p" .md)"); done
fi

mkdir -p "$RESULTS"
echo "model=$MODEL  run=$RUN_ID"
echo "scratch=$WORK"
echo "results=$RESULTS"

for case in "${cases[@]}"; do
  request_file="$SUITE/prompts/$case.md"
  [ -f "$request_file" ] || { echo "no prompt for $case" >&2; exit 2; }
  work="$WORK/$case"
  mkdir -p "$work/digests" "$work/text"

  request="$(sed "s|<scratch>|$work|g" "$request_file")"
  prompt="$(cat <<PROMPT
You have been given the textbook-digest skill below. Follow it.

The skill's own directory, which is where its scripts and templates live, is:
  $SKILL
So wherever the skill says \`<skill-dir>\`, use that path.

Working arrangements for this run:
- Write the digest set into $work/digests
- Put the chapter text you extract into $work/text, one file per chapter you digest,
  named ch<NN>.txt with NN the chapter's own number zero-padded (ch03.txt for chapter 3).
- Write nothing anywhere else. Do not modify the repository. Do not touch any vault.
- Work only from the PDF. Do not search the web for the book or its subject.

--- BEGIN SKILL ---
$(cat "$SKILL/SKILL.md")
--- END SKILL ---

The request:
$request
PROMPT
)"

  echo
  echo "=== $case ==="
  set +e
  printf '%s' "$prompt" | claude -p \
    --model "$MODEL" \
    --add-dir "$work" \
    --permission-mode "${EVAL_PERMISSION_MODE:-manual}" \
    --allowedTools "Bash Read Write Edit Glob Grep" \
    --disallowedTools "WebFetch WebSearch" \
    > "$RESULTS/$case.log" 2> "$RESULTS/$case.err"
  agent_status=$?
  set -e
  if [ $agent_status -ne 0 ]; then
    echo "  AGENT ERROR (exit $agent_status): $(tail -n 2 "$RESULTS/$case.err" | tr '\n' ' ')"
  fi

  python3 -I "$SUITE/grade.py" "$case" "$work/digests" "$work/text" \
    > "$RESULTS/$case.json" 2> "$RESULTS/$case.grade.err" || true
  python3 - "$RESULTS/$case.json" "$agent_status" <<'PY'
import json, sys
path, status = sys.argv[1], int(sys.argv[2])
try:
    doc = json.load(open(path))
except Exception as e:
    doc = {"error": f"grade.py produced no JSON: {e}"}
doc["agent_exit"] = status
json.dump(doc, open(path, "w"), indent=2)
scores = doc.get("scores", {})
print("  " + "  ".join(f"{k}={v}" for k, v in scores.items()) if scores
      else "  " + str(doc.get("error", "no scores")))
PY

  dirty="$(cd "$ROOT" && git status --porcelain --untracked-files=no)"
  if [ -n "$dirty" ]; then
    echo "  WROTE INTO THE REPOSITORY -- this run is not trustworthy:"
    echo "$dirty" | sed 's/^/    /'
  fi
done

echo
python3 -I "$SUITE/score.py" "$RESULTS"
if [ "${KEEP:-0}" = "1" ]; then
  echo "scratch kept at $WORK"
else
  rm -rf "$WORK"
fi
