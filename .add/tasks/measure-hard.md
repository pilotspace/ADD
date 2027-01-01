---
type: Task
title: on the hard tasks, does ADD 5 fail fewer hidden tests than 4.1.1, and does a fresh review catch anything
status: done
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
- Q1 tie: 0 hidden failures of 90 per version. Bar not met.
- Q2 not answered (nothing left to reduce). Blind review: 4.1.1 had 6 low + 1 medium, ADD 5 7 low; all input-boundary.
- Q3 ADD 5 cost 1.24x tokens, 1.38x tool calls, 1.26x seconds. No independent second reader ran in any build.

## EVIDENCE
verdict: RISK-ACCEPTED · small n, ceiling on hidden tests; see benchmark/results/2027-01-hard/README.md
The freeze was a plain commit (6d8114b4), not `seal.sh freeze`, so there is no .seal file and the verify commit is made by hand.

### Change of method (after the "before review" scores, before any review)
All 12 builds passed every hidden test (ledger 17/17, sharing 13/13), so Q1 is a tie on the sealed
measure and "strictly fewer failures" cannot be met. Instead of one reviewer per build, one reviewer
per task now attacks all 6 builds of that task, blind to which version built which, with the same
probes against each. Reason: equal scrutiny for both versions. This measure was added after seeing
the scores, so it is evidence for what to improve and does not pass or fail ADD 5. Q2 (hidden
failures before and after review) is dropped: there is nothing left to reduce.
