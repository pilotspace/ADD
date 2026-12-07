---
type: Task
title: which ADD controls does the model actually use — a census, and a ranked cut list
status: build
kind: explore
risks: [method-drift]
scope: [.add/tasks/add-cut-census.md, benchmark/cut_census.py, benchmark/tests/test_cut_census.py, benchmark/results/2026-12-add-cut-census.md, .add/milestones/bench-harness-and-cut.md]
gives: []
---
## CARD
goal: name each SKILL.md control the model does not use, or uses at a cost it does not repay, so the owner can cut or fix it · why: owner request 2026-12-07 "define what we can cut off unused in ADD"; SKILL.md § Learn: a control whose yield stays at zero is cut or fixed

## QUESTIONS
- Q1 For each SKILL.md control, in what share of benchmark runs does the model produce its artifact (amb1 runs: runs-8rep, runs-ste100)? → feeds: cut / keep
- Q2 For each control, in what share of this repo's own closed tasks (.add/tasks, maintainer dogfooding) does it appear? → feeds: cut / keep — a control unused by the agent but used by the maintainer is not dead
- Q3 What do the optional reads cost (references/*.md, personas, personas-index): carried tokens per run? → feeds: cut / move
- Q4 Which zero-use controls are zero because the workload cannot exercise them (milestones, Explore, escaped defects on a one-task greenfield run)? → feeds: keep with a reason, not cut

## METHOD
- benchmark/cut_census.py, stdlib, reads transcripts, workspaces and a bundle; a hermetic test pins each detector on a synthetic run
- a control is "used" only when its artifact exists (a field filled, a line written, a file read, a commit made), never from prose mentioning it
- call: KEEP (used ≥ 50% where exercisable, or load-bearing per a sealed guard) · FIX (exercised but rarely produced: < 50%) · CUT (0% in both sources, and the workload can exercise it) · UNTESTED (the workload cannot exercise it)

## BUDGET
≤ 1 script + 1 test · no live runs beyond ste100-planning-8rep · the call is advice: cutting is a later owner-approved Task per item
