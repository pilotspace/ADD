---
type: Task
title: a benchmark hard enough to separate ADD 5 from 4.1 on security and sequence bugs
status: build
milestone: add-5-loop
risks: [false-assurance]
scope: [.add/tasks/hard-benchmark.md, benchmark/hard, benchmark/tests/test_hard_workloads.py]
gives: []
---
## CARD
goal: a runner and two tasks that can fail a bad build, ready to run where `claude` is signed in
why: the 2027-01-01 pilot saturated (no probe failed) and no run could start a subagent

## RULES
- M1 each task states its API exactly, so a hidden failure is behaviour, not a guessed response shape
- M2 each task's reference app passes all its hidden tests; each of 8 or more planted flaws fails one
- M3 the runner builds both arms from git refs, runs the headless agent, scores from outside the workspace,
  and records failed tests, dollar cost, tokens, time, whether a subagent ran, and any read of the hidden tests
- R1 reject: running the real agent on a machine without an explicit flag accepting unattended shell access

## CHECKS
- benchmark/tests/test_hard_workloads.py reference passes -> covers: M1, M2
- benchmark/tests/test_hard_workloads.py planted flaws are caught -> covers: M2
- benchmark/tests/test_hard_workloads.py scripted agent end to end -> covers: M3
- benchmark/tests/test_hard_workloads.py real agent refused without the flag -> covers: R1

## EVIDENCE
