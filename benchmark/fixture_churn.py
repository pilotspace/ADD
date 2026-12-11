"""Count the refreezes a wm2 run makes in its own step, and how many repair test fixtures.

A wm2 workspace is a clone of the same rep's wm1 workspace, so its git log carries wm1's
commits. Only commits absent from wm1 are counted. fixture-isolation, M2.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
from pathlib import Path

_FIXTURE = re.compile(r"fixture|isolat|collid|collision|clash|stale|test[- ]data|overlap", re.IGNORECASE)
_TEST_RUN = re.compile(r"pytest|unittest")


def classify(subject: str) -> str | None:
    """'fixture' or 'other' for a refreeze subject; None for any other commit."""
    if not subject.startswith("refreeze("):
        return None
    return "fixture" if _FIXTURE.search(subject) else "other"


def _log(ws: Path) -> list[tuple[str, str]]:
    if not (ws / ".git").exists():
        return []
    out = subprocess.run(["git", "-C", str(ws), "log", "--format=%H%x09%s"],
                         capture_output=True, text=True, check=False).stdout
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if "\t" in line]


def _transcript(path: Path) -> tuple[int, int]:
    turns = tests = 0
    if not path.exists():
        return 0, 0
    for line in path.read_text().splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") != "assistant":
            continue
        turns += 1
        for c in (e.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") == "Bash":
                if _TEST_RUN.search(str((c.get("input") or {}).get("command", ""))):
                    tests += 1
    return turns, tests


def score_rep(arm_dir: Path) -> dict:
    """One rep's wm2 row: fixture/other refreezes in the wm2 step, turns, test runs, cost."""
    arm_dir = Path(arm_dir)
    wm1 = {sha for sha, _ in _log(arm_dir / "wm1" / "workspace")}
    subjects = [s for sha, s in _log(arm_dir / "wm2" / "workspace") if sha not in wm1]
    kinds = [classify(s) for s in subjects]
    turns, tests = _transcript(arm_dir / "wm2" / "transcript.jsonl")
    rec = arm_dir / "wm2" / "record.json"
    cost = json.loads(rec.read_text())["metrics"].get("cost_usd") if rec.exists() else None
    return {"fixture": kinds.count("fixture"), "other": kinds.count("other"),
            "subjects": [s for s, k in zip(subjects, kinds) if k], "turns": turns,
            "test_runs": tests, "cost": cost}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--runs", required=True, type=Path)
    a = ap.parse_args(argv)
    rows = []
    for arm_dir in sorted(a.runs.glob("rep*/add-4")):
        if not (arm_dir / "wm2").exists():
            continue
        r = score_rep(arm_dir)
        rows.append(r)
        print(f"{arm_dir.parent.name}\tfixture={r['fixture']}\tother={r['other']}\tturns={r['turns']}"
              f"\ttest_runs={r['test_runs']}\tcost={r['cost']}\t{' | '.join(r['subjects'])}")
    if not rows:
        print("summary\tno wm2 runs")
        return 0
    costs = [r["cost"] for r in rows if r["cost"] is not None]
    print(f"summary\truns_with_fixture_refreeze={sum(1 for r in rows if r['fixture'])}/{len(rows)}"
          f"\tfixture_refreezes={sum(r['fixture'] for r in rows)}\tother_refreezes={sum(r['other'] for r in rows)}"
          f"\tmean_turns={round(statistics.mean(r['turns'] for r in rows), 1)}"
          f"\tmean_test_runs={round(statistics.mean(r['test_runs'] for r in rows), 1)}"
          f"\tmean_cost={round(statistics.mean(costs), 3) if costs else None}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
