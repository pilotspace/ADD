---
type: Task
title: benchmark the planning (Direction) beat — 4.1.0 SKILL.md vs the ASD-STE100 SKILL.md
status: build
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
