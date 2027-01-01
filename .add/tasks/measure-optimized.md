---
type: Task
title: does the optimized ADD 5 loop cost less than ADD 5 without failing more hidden tests
status: done
milestone: add-5-loop
kind: explore
risks: [false-assurance]
scope: [.add/tasks/measure-optimized.md, benchmark/results/2027-01-add5-pilot]
gives: []
---
## CARD
goal: measure the optimization; do not assume it

## QUESTIONS
- Q1 Are tool calls and wall time at least 20% below the ADD 5 pilot runs (same five task runs)?
- Q2 Are hidden test and probe failures no higher (pilot: 2 list-shape failures, 0 probe failures)?
- Q3 Did the runs use prove, and stay to one task per request?

## BUDGET
7 agent runs at 51754443: amb1 x3, wm1 then wm2 x2. Same prompt, model and hidden tests as the pilot.
n is small and the baseline ran hours earlier, so this is directional.

## FINDINGS
- Q1 no: tool calls +11%, wall time -13%, tokens -1%.
- Q2 yes: 0 of 179 hidden tests and 0 of 35 probes failed.
- Q3 every run used prove; some still split into two tasks. Detail: benchmark/results/2027-01-add5-pilot/OPTIMIZED.md

## EVIDENCE
- `score.py` over 5 final workspaces: results-optimized.json
verdict: RISK-ACCEPTED
