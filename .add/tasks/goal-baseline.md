---
type: Task
kind: explore
title: How do today's task goals shape the plan and the execution?
status: build            # sealed at freeze · → done at verify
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

## EVIDENCE
<written once, at verify>
