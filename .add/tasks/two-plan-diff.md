---
type: Task
kind: explore
title: Would diffing two independent plans catch the ambiguities one plan misses?
status: build            # sealed at freeze · → done at verify
risks: []
scope: [.add/tasks/two-plan-diff.md]
---
## CARD
goal: decide whether a "two planners, diff the contracts" step is worth adding to ADD's Direction · why: plan-calibration (verify 9bf0173) showed one plan flags only 14–30% of its own wrong readings on real gaps. A second independent plan catches a gap only where the two plans disagree.

## QUESTIONS
- Q1 For each amb1 planted item, how often do two independent runs of the same skill version ship different readings (pairwise disagreement rate)? → feeds: whether a diff can see each item at all
- Q2 For the items a single plan gets wrong and leaves silent (`silent_wrong` in benchmark.calibration), what share would a two-plan diff catch, i.e. the partner run shipped the other reading? → feeds: the expected yield of the diff step
- Q3 Does disagreement between two frozen contracts show in their text (one states a reading as a rule or ASSUMPTION, the other the opposite), so a diff of contracts, not of shipped apps, would find it? → feeds: whether the step can run at plan time, before any code
- Q4 What does the step cost: one extra Direction pass, measured as the mean planning cost of existing runs? → feeds: yield per dollar against the least-privilege-reads fix

## BUDGET
≤ 30 tool calls · existing run data only (runs-8rep base/ste, runs-routing, runs-evidence, runs-routing-v3: 40 runs) · $0 new model spend · no subagent

## EVIDENCE
<written once, at verify>
