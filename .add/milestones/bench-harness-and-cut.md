---
type: Milestone
title: a trustworthy planning benchmark, 8 reps per arm, and an evidence-based cut list for ADD
status: active
---
## CARD
goal: fix what makes the benchmark harness measure wrong, re-run the 4.1.0-vs-STE planning A/B at 8 reps per arm, and name which ADD controls the model never uses · why: owner request 2026-12-07; ste100-planning-bench was underpowered (n=2 vs 3), lost a run to a rate-limit cut, and found per-message output tokens are placeholders

## SCOPE
in: benchmark/ harness code and its tests · a re-run on amb1 · a usage census of SKILL.md controls over the run transcripts and workspaces · a ranked cut list
out: cutting anything from the shipped skill (that is a later Task per cut, owner-approved) · new workloads · SWE-bench runs

## EXIT
- [x] every confirmed harness defect is fixed under a sealed check, or recorded as accepted with a reason (bench-harness-fixes PASS)
- [ ] 8 completed reps per arm (base 4.1.0, ste) on amb1, with failed-for-infrastructure runs retried, not counted as zeros
- [ ] a results file with the planning metrics, per-item ambiguity verdicts and an effect-size statement
- [ ] a cut list: each SKILL.md control with its observed use rate across all runs, cost where measurable, and a keep / cut / fix call

## TASKS
- bench-harness-fixes — Task: the defects from the harness review, fixed with checks
- ste100-planning-8rep — Explore: the 8-rep A/B
- add-cut-census — Explore: which controls the model uses, and what to cut
