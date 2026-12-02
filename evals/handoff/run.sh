#!/usr/bin/env bash
# Usage: [REPEAT=3] [TAG=s2] ./run.sh v1 [sonnet|haiku|all]
# Runs prompts/prompt_<v>.md through the suite without cache, and writes the evidence to results/run_<v>_<provider>[.<TAG>].json. TAG names an
# extra sample of the same version so it doesn't overwrite the first.
#
# Isolation: the agent's working directory is a fresh copy of fixture/ under a temp
# dir, not fixture/ itself. Run in place, the agent could walk up out of the fixture:
# into this eval's own expected/ answers and prompts (Sonnet read one in an early v1
# run) and into the real constellation repos in ~/Code (Haiku did). Those runs were
# deleted and re-run. The generated config sits next to the real one so file:// paths
# still resolve, and names the prompt file directly, so runs of different versions
# can go in parallel.
set -euo pipefail
cd "$(dirname "$0")"
v="$1"; p="${2:-all}"
test -f "prompts/prompt_${v}.md"

# promptfoo needs Node >= 22 and this machine's default is pinned to 18, so the
# run finds a new enough one rather than changing the global pin. NODE_BIN
# overrides it if neither of these is where yours lives. (Same guard as
# evals/application-reviewer/run.sh; without it npx exits before any eval runs
# and score.js fails on a results file that was never written.)
if [ -z "${NODE_BIN:-}" ] && [ "$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)" -lt 22 ] 2>/dev/null; then
  for candidate in \
    "$(mise where node@22 2>/dev/null || true)/bin" \
    "$(ls -d "$HOME"/.local/share/mise/installs/node/2[2-9].* 2>/dev/null | sort -V | tail -1)/bin" \
    "$(ls -d /opt/homebrew/opt/node@2[2-9]/bin 2>/dev/null | sort -V | tail -1)" \
    "$(ls -d "$HOME"/.nvm/versions/node/v2[2-9].* 2>/dev/null | sort -V | tail -1)/bin"
  do
    if [ -x "${candidate}/node" ]; then NODE_BIN="$candidate"; break; fi
  done
fi
if [ -n "${NODE_BIN:-}" ]; then export PATH="${NODE_BIN}:${PATH}"; fi
case "$(node -p 'process.versions.node.split(".")[0]')" in
  1[0-9]|2[01]) echo "promptfoo needs Node >= 22 (found $(node -v)); set NODE_BIN to a newer install" >&2; exit 1 ;;
esac
echo "--- node $(node -v)"
world="$(mktemp -d)/constellation"
cp -R fixture "$world"
cfg=".run.$$.yaml"
sed -e "s#working_dir: ./fixture#working_dir: ${world}#" -e "s#file://prompts/current.md#file://prompts/prompt_${v}.md#" promptfooconfig.yaml > "$cfg"
trap 'rm -f "$cfg"; rm -rf "$(dirname "$world")"' EXIT
filter=(); [ "$p" != all ] && filter=(--filter-providers "^${p}$")
out="results/run_${v}_${p}${TAG:+.$TAG}.json"
npx promptfoo eval -c "$cfg" --no-cache --repeat "${REPEAT:-3}" ${filter[@]+"${filter[@]}"} -o "$out" >/dev/null 2>&1 || true
node score.js "$out"
