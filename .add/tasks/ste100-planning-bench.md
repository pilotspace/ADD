---
type: Task
title: benchmark the planning (Direction) beat — 4.1.0 SKILL.md vs the ASD-STE100 SKILL.md
status: done
kind: explore
risks: [method-drift]
scope: [.add/tasks/ste100-planning-bench.md, benchmark/planning.py, benchmark/results/2026-12-ste100-planning.md]
gives: []
---
## CARD
goal: decide whether the STE rewrite (ste100-skill, verified RISK-ACCEPTED at ed72974) keeps, improves or hurts planning, before the next release · why: owner request 2026-12-06 "Benchmark performance in planning"; ste100-skill A4 left the change un-benchmarked

## QUESTIONS
- Q1 Does Direction cost change — turns, tokens, USD and wall seconds from the first message to the `freeze(` commit? → feeds: keep STE / revert
- Q2 Does contract quality change — RULES, ASSUMPTIONS, CHECKS counts; every RULES id on a `covers:` line; a falsifier on every check? → feeds: keep STE / revert
- Q3 Does the planted-ambiguity surface rate on amb1 change (benchmark/ambiguity.py, arm-neutral, no LLM judge)? → feeds: keep STE / revert
- Q4 Does the planning change carry into the outcome — oracle pass rate and requirement coverage? → feeds: whether a planning delta matters

## DESIGN
- workload: amb1 (seven planted ambiguities — the planning-quality probe), family `amb`, wm 1
- arms: `add-4` from a git worktree at 5323fec (4.1.0 SKILL.md, "base") vs `add-4` from 1723838+ (STE SKILL.md, "ste"); same harness, model pin claude-sonnet-5, effort medium, the arm's token and turn ceilings
- reps: 3 per arm (n = 6); the two arms run side by side
- planning slice: transcript events up to and including the Bash call that makes the `freeze(` commit (benchmark/planning.py, written for this task, reads transcripts only)

## BUDGET
≤ 6 live runs · ≤ $40 · ≤ 1 analysis script · no change to the harness, the arms or the shipped skill. n = 3 per arm finds only large effects; say so in FINDINGS.

## FINDINGS
- Q1 No measurable change. Planning cost was base $0.60 ± 0.30 for 17.5 ± 3.5 API calls (n=2) vs ste $0.75 ± 0.29 for 23 ± 11 (n=3). The ste range is 12–33 calls and spans both base runs. Planning is about 58% of run cost in both arms · confidence: low (n too small to find a difference under ~50%) · evidence: `python3 -m benchmark.planning base=benchmark/runs-ste100/base ste=benchmark/runs-ste100/ste` → benchmark/results/2026-12-ste100-planning.md
- Q2 No change in contract shape: RULES 15 vs 14.3 · ASSUMPTIONS 8.5 vs 7.3 · CHECKS 15.5 vs 14.7 · rule coverage 1.0 in all 5 runs · falsifier rate 0.97 vs 0.96 · confidence: medium · evidence: same command; each workspace's first `freeze(` commit
- Q3 No change. The surface rate is 0.143 (1 of 7) in every scored run, with the same item surfaced (A-conflict-response). The guesses are the same, and A-list-scope is wrong in all 5 runs: a method gap, not a wording gap · confidence: medium · evidence: `python3 -m benchmark.campaign benchmark/runs-ste100/<arm>` per-item tables
- Q4 No loss: every completed run passes the oracle at 1.0. Requirement coverage is 1.0, 1.0 (base) vs 1.0, 0.909, 1.0 (ste) · confidence: low · evidence: record.json per run
- note: stream-json per-message `output_tokens` are placeholders (335 summed vs 29,243 in the result event). Any per-beat cost from transcripts must apportion the real total; planning.py does so and labels the field `_est`

## EVIDENCE
freeze: 2980efa · head: 8fb3c84 (+ this verify commit)
seal: git diff 2980efa 8fb3c84 -- .add/tasks/ste100-planning-bench.md → empty
runs: 6 launched (budget ≤ 6). base rep1 failed in the harness: two attempts, each cut mid-stream after a rate_limit_event, with no result event and no commit. It is excluded as infrastructure. Spend is about $5.8 reported by the CLI for the 5 completed runs plus the partial run (budget ≤ $40)
skill installed per arm: checked in each workspace (base: 4.1.0 text with "could"; ste: no "could")
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 203 passed, 2 skipped; `python3 -m pytest -q benchmark/tests` → exit 0 · 557 passed, 16 skipped
residue: new code is benchmark/planning.py only. It reads local transcripts, workspaces and records, and runs `git` on workspaces with argument lists (no shell) · security clean · the harness, arms and shipped skill are untouched
lens: method-steward (zero-yield check: the planning result does not argue for the rewrite on cost; it argues it is safe) · second reader: own cold reread — the likeliest wrong reading was "an identical score means no effect". It is stated as "no effect large enough to see at n=3"
verdict: RISK-ACCEPTED — the question is answered but underpowered (n=2 vs 3), and one baseline run was lost to infrastructure. Owner: maintainer. More reps (≥ 8 per arm) are needed for a cost claim; the SWE-bench 300 re-run stays the release gate
