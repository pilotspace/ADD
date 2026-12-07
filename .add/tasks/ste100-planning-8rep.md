---
type: Task
title: planning A/B at 8 reps per arm — 4.1.0 SKILL.md vs ASD-STE100 SKILL.md, on the fixed harness
status: build
kind: explore
risks: [method-drift]
scope: [.add/tasks/ste100-planning-8rep.md, benchmark/results/2026-12-ste100-planning-8rep.md, .add/milestones/bench-harness-and-cut.md]
gives: []
---
## CARD
goal: a planning verdict on the STE rewrite that n can support · why: ste100-planning-bench was n=2 vs 3 (RISK-ACCEPTED); the harness now retries infrastructure cuts cleanly, excludes failed runs and stamps the skill (bench-harness-fixes PASS at f721d91)

## QUESTIONS
- Q1 Does Direction cost change (API calls, input tokens, exact output tokens, estimated cost to the first freeze commit)? Report the difference of means with a 95% interval → feeds: keep STE / revert
- Q2 Does the contract change (RULES, ASSUMPTIONS, CHECKS; rule coverage; falsifier rate)? → feeds: keep STE / revert
- Q3 Do the per-item ambiguity verdicts change? → feeds: keep STE / revert
- Q4 Does the outcome change (oracle pass, requirement coverage, total cost, turns)? → feeds: whether a planning delta matters

## DESIGN
- harness at f721d91 (bench-harness-fixes PASS); workload amb1; arm `add-4`; claude-sonnet-5, medium effort
- base: `--skill-file` = 5323fec:add-method/skill/add/SKILL.md (4.1.0); ste: the shipped skill at HEAD. Each record's skill_sha256 must name its arm's text
- 8 reps per arm, `--retries 3 --backoff-s 60`; the two arms run side by side
- interval: Welch difference of means, 95% normal approximation (n=8 per arm); stated as approximate

## BUDGET
≤ 16 completed runs plus their retries · ≤ $60 · no harness change during the runs
