#!/usr/bin/env python3
"""Summarise a run directory: per-case and per-criterion, with errors counted apart.

    score.py evals/textbook-digest/results/<run-id>

A single pass rate hides which dimension regressed, and an errored case scores zero on
every criterion, which looks exactly like a case the model got wrong. Both are reported
separately here for that reason.
"""

import json
import sys
from pathlib import Path

CRITERIA = ("format", "quotes", "scope", "sourcing", "coverage")


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    run = Path(sys.argv[1])
    docs = {}
    for path in sorted(run.glob("case-*.json")):
        try:
            docs[path.stem] = json.loads(path.read_text())
        except ValueError:
            docs[path.stem] = {"error": "unreadable result file"}
    if not docs:
        print(f"no results in {run}")
        return 1

    width = max(len(c) for c in docs)
    print(f"{'case':<{width}}  " + "  ".join(f"{c[:8]:>8}" for c in CRITERIA) + "   total")
    totals = {c: 0 for c in CRITERIA}
    errored = []
    for case, doc in docs.items():
        scores = doc.get("scores", {})
        if doc.get("error") or doc.get("agent_exit"):
            errored.append(case)
        cells = []
        for c in CRITERIA:
            v = scores.get(c)
            totals[c] += 1 if v else 0
            cells.append(f"{'1' if v else '0':>8}")
        got = sum(1 for c in CRITERIA if scores.get(c))
        print(f"{case:<{width}}  " + "  ".join(cells) + f"   {got}/{len(CRITERIA)}")

    n = len(docs)
    print(f"{'PASS RATE':<{width}}  " + "  ".join(
        f"{totals[c] * 100 // n:>7}%" for c in CRITERIA) +
        f"   {sum(totals.values())}/{n * len(CRITERIA)}")
    if errored:
        print(f"\nERRORED ({len(errored)}): {', '.join(errored)} "
              "-- a zero here is not a measurement")

    print("\nwhy each criterion was lost:")
    for case, doc in docs.items():
        for c in CRITERIA:
            if not doc.get("scores", {}).get(c):
                reason = doc.get("reasons", {}).get(c) or doc.get("error", "no reason given")
                print(f"  {case} / {c}: {reason[:300]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
