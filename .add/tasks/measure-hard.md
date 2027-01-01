---
type: Task
title: on the hard tasks, does ADD 5 fail fewer hidden tests than 4.1.1, and does a fresh review catch anything
status: build
milestone: add-5-loop
kind: explore
risks: [false-assurance]
scope: [.add/tasks/measure-hard.md, benchmark/results/2027-01-hard]
gives: []
---
## CARD
goal: run the hard pilot with in-session subagents, because claude -p cannot sign in here

## QUESTIONS
- Q1 ADD 5 against 4.1.1: hidden test failures after review, over 6 runs each
- Q2 Does one fresh reviewer per build reduce hidden failures (before against after)?
- Q3 Cost: reported tokens, tool calls, wall time, builder and reviewer

## BUDGET
12 builds (ledger, share x 3 reps x 2 arms at eb3bc646), one fresh reviewer each, one fix turn by the builder.
Bar, fixed now: ADD 5 passes if it fails strictly fewer hidden tests than 4.1.1 and costs at most 1.3x in tokens.
Differs from benchmark/hard/run.py: no dollar cost, no process isolation from the repo, reviewer started by the
orchestrator (a builder here cannot start one).

## FINDINGS

## EVIDENCE
