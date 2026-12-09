---
type: Task
kind: explore
title: Would diffing two independent plans catch the ambiguities one plan misses?
status: done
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

## FINDINGS
- Q1 Pairwise disagreement between two runs of the same skill version, per item: A-cancel-authority 0.51 · A-adjacent-boundary 0.16 · A-list-scope 0.05 · A-conflict-response, A-cancelled-visibility, A-position-ordering, A-priority-vs-fifo 0.00. A diff can see only the first two at a useful rate · confidence: high · evidence: scratchpad `pairs.py` over the 5 roots (266–280 ordered pairs per item) → table in benchmark/results/2026-12-plan-calibration.md's data via `benchmark.calibration.score_root`
- Q2 A random same-version partner run ships the other reading for 58 of 362 silent-wrong cases (0.16). By item: A-cancel-authority 0.51, A-adjacent-boundary 0.71 (14 cases), A-list-scope 0.02 (252 cases). The errors are correlated: the same model makes the same wrong guess, so a second plan from it almost never disagrees on the worst item · confidence: high · evidence: same command, "ALL silent_wrong caught … 58/362 = 0.16"
- Q3 Partly. Where two runs disagree, at least one frozen contract has a RULES or ASSUMPTIONS line attributed to the item: A-cancel-authority 63/68, A-adjacent-boundary 16/22, A-list-scope 7/7 (e.g. "GET /bookings lists all bookings (from: request)" against "lists only the caller's own bookings … (from: derived …)"). But keyword attribution over-counts: "DELETE cancels a booking (from: request)" counts for cancel-authority, and a cancellation-window line counted for adjacent-boundary. A plan-time diff would need a semantic comparison of two contracts, which this data does not test · confidence: low · evidence: scratchpad `q3.py` → "disagreeing pairs … either …" lines and the quoted examples
- Q4 One extra Direction pass costs $0.71 a task (planning slice, mean of 40 runs, sd 0.20), about +50% on a $1.41 amb1 run · confidence: medium (planning cost is an estimate from usage weights) · evidence: `benchmark.planning.planning_slice` over the 40 transcripts → "mean 0.711 sd 0.203"

decision: do not add a same-model two-plan diff to Direction. It would catch about 1 in 6 silent-wrong readings for about +50% cost, and it misses list scope (2%), the worst item, because both plans make the same guess. A targeted rule fixes correlated errors cheaply (task least-privilege-reads). A diff could still pay with diverse planners (another model, or a planner told to argue the opposite reading); that is untested here.

## EVIDENCE
verdict: PASS
freeze: 1a5f5c3 · seal: `git diff 1a5f5c3 HEAD -- .add/tasks/two-plan-diff.md` → empty before this commit
- all four questions answered and cited; Q3 at low confidence, stated. Budget: 4 tool calls of analysis, $0, no subagent.
- probes: none — read-only analysis of existing run records.
- lens: own cold reread; caught that keyword attribution over-counts Q3, so Q3 is reported low.
