---
type: Task
kind: explore
title: How do today's task goals shape the plan and the execution?
status: done
risks: []
scope: [.add/tasks/goal-baseline.md, .add/milestones/goal-setup.md]
---
## CARD
goal: a measured baseline of goal quality under the current `goal: · why:` line, and how it relates to plan and execution, to set the bar a new goal method must beat · why: owner, 2026-12-09: a task's goal and its limits drive focus and results; define a method to improve goal setup and evaluate old vs new goals across plan and execution.

## QUESTIONS
- Q1 What do frozen goals look like, scored on five properties: outcome (a state that is true when done, not an activity or a feature list), observable (names how done is seen), bounded (states a limit or non-goal), single (one outcome, not a list), sized (fits one task)? → feeds: which properties the new method must add
- Q2 Where a goal states a limit, does execution stay inside it more (files changed outside the frozen `scope:`, extra task files, refreezes)? → feeds: whether limits change execution
- Q3 Does goal shape relate to plan size and quality (rules, assumptions, checks, rule coverage) and to results (oracle pass, requirement coverage, silent-wrong rate, cost)? → feeds: the metrics the A/B must track
- Q4 Which plan and execution metrics can the harness already compute, and which need new code? → feeds: the evaluation task's scope

## BUDGET
≤ 25 tool calls · existing data only: frozen contracts and records in benchmark/runs-* (amb1) and the maintainer bundle .add/tasks/ · $0 model spend · no subagent

## FINDINGS
- Q1 Today's goals describe a deliverable, not an outcome, and almost never state a limit or how done is seen. amb1 (48 frozen goals): 41 deliverable ("a stdlib-only HTTP booking service with …"), 6 outcome, 1 activity; observable 1/48; bounded 2/48; single 17/48 (31 list three or more features); 40/48 runs put the whole job in one task. Maintainer bundle (30 tasks): outcome 15, observable 11, bounded 9, single 12 · confidence: medium (regex lint, audited on the bounded and outcome examples) · evidence: scratchpad goal_baseline.py → "kind {'outcome': 6, 'deliverable': 41 …} observable 1 bounded 2 single 17"
- Q2 No measurable link in this data. The 2 bounded amb1 goals ("… no conflict handling yet") split the job into 2 tasks, as their limit said; n = 2 is too small to compare. 31/48 runs changed a file outside the frozen `scope:`, but 36 of the 46 such files are `.gitignore` and `__pycache__`; the rest are later tasks' tests, because the diff spans every task after the first freeze. Scope adherence must be measured per task and must ignore housekeeping. Maintainer tasks: contract changed (a `## LOG`) in 4/9 bounded and 9/21 unbounded tasks, 44% against 43% · confidence: medium · evidence: same script, scope audit "('.gitignore', 28), ('tests/*', 9), ('tests/__pycache__/*', 6)"
- Q3 No visible relation between goal shape and results on amb1, because amb1 saturates them: oracle 0.97–1.00 and coverage 0.98–0.99 in every split. Single vs listed goals: rules 14.4 vs 14.8, cost $1.35 vs $1.46, silent-wrong 1.29 vs 1.29. amb1 cannot show a goal effect; an evaluation needs a workload where a limit matters (deferred features, tempting extras, a brownfield change) · confidence: high for "amb1 cannot show it", low for "no effect exists" · evidence: same script, split tables
- Q4 Computed today: contract size and rule coverage (benchmark/planning.py), plan cost, oracle pass, requirement coverage, silent-wrong (benchmark/calibration.py), cost, task-file and refreeze counts. Needs new code: a goal lint (the five properties), per-task scope adherence without housekeeping, rule-to-goal traceability, done-when coverage (each done-when item has a check and an EVIDENCE line), goal drift (goal at freeze against goal at verify), and gold-plating (behavior the request did not ask for, which needs workload probes) · confidence: high · evidence: benchmark/planning.py `contract()`, benchmark/calibration.py, the record metrics keys

decision: the current one-line `goal:` does not carry limits or a done signal, so the new method adds them; existing data cannot judge old against new, so the milestone builds the metrics and a scope-sensitive workload before the A/B.

## EVIDENCE
verdict: PASS
freeze: 125d8aa · seal: `git diff 125d8aa HEAD -- .add/tasks/goal-baseline.md` → empty before this commit
- four questions answered and cited; Q3's "no effect" stated as low confidence. Budget: 4 analysis calls, $0, no subagent. Two benchmarks were stopped on owner request before this task; their partial runs are not used.
- probes: none — read-only analysis.
- lens: own cold reread; caught that the scope overrun count was mostly housekeeping, and that a diff from the first freeze mixes tasks.
