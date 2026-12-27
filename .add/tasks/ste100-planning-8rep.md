---
type: Task
title: planning A/B at 8 reps per arm — 4.1.0 SKILL.md vs ASD-STE100 SKILL.md, on the fixed harness
status: done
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

## FINDINGS
- Q1 No detectable change. Planning calls 19.4 → 18.6, input tokens 1.20M → 1.07M, exact output 20.1k → 20.8k, estimated cost $0.66 → $0.61: −7%, 95% interval [−33%, +18%]. Every interval contains 0 · confidence: medium (n=8 per arm; half-width about 25% of planning cost) · evidence: benchmark/results/2026-12-ste100-planning-8rep.md (`python3 -m benchmark.planning base=benchmark/runs-8rep/base ste=benchmark/runs-8rep/ste`)
- Q2 No change: RULES 14 vs 14.9, ASSUMPTIONS 7 vs 7.1, CHECKS 12.5 vs 13.9, rule coverage 0.97 in both. Falsifier rate 0.64 → 0.85 (+0.21, interval [−0.17, +0.58]), not significant · confidence: medium · evidence: same file, first `freeze(` commit of each workspace
- Q3 Same pattern in both arms. A-conflict-response is surfaced 6/8 vs 7/8. A-list-scope is guessed wrong 16/16: a method gap, not a wording one. A-cancel-authority is wrong 6/8 vs 4/8 (open cancel shipped) · confidence: medium · evidence: `python3 -m benchmark.campaign benchmark/runs-8rep/<arm>`
- Q4 No change: oracle pass 1.00 vs 0.97, coverage 0.99 vs 0.97, total cost $1.56 vs $1.48, turns 47 vs 50, all inside their intervals · confidence: medium · evidence: record.json per run
- decision input: ship the STE text. It is neutral on planning, and the gain it was written for is readability, which this benchmark does not measure. Do not claim a cost saving

## EVIDENCE
freeze: b237707 · head: this verify commit
seal: git diff b237707 HEAD -- .add/tasks/ste100-planning-8rep.md → empty before this commit
runs: 16/16 done on attempt 1. failed_attempts_cost_usd 0 for all. skill_sha256 is 3425dde1… in all 8 base records and 7c09bd87… in all 8 ste records. No harness runtime code changed while they ran (04:12–05:16 UTC). The commits in that window added cut_census.py (a new module that no run imports), the release-cleanup task, test files and root-file moves. `git diff --stat f721d91 93b41e6 -- benchmark ':!benchmark/tests'` → benchmark/cut_census.py only
spend: $24.33 (base $12.49, ste $11.84), within the ≤ $60 budget
correction: a draft of the results file said the item scores owner-only cancel as wrong. The item's defensible reading IS owner_only. The text was fixed against benchmark/workload/amb1/ambiguity.py before this commit, with the shipped readings counted
lens: method-steward · second reader: own cold reread, which caught the cancel-authority misstatement above
verdict: PASS — every question is answered, with the evidence cited and intervals stated
