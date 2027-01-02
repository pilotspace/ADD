---
type: Task
title: does ADD 5 ship fewer security and sequence bugs than 4.1, at no more than 30% extra cost
status: done
milestone: add-5-loop
kind: explore
risks: [false-assurance]
scope: [.add/tasks/measure-add5.md, benchmark/results]
gives: []
---
## CARD
goal: decide whether anything measured argues against merging ADD 5 (pull request 240)
why: the loop has never been run by an agent; the milestone's third EXIT box is open

## QUESTIONS
- Q1 Bugs: failing hidden tests and probes per run, ADD 5 against ADD 4.1.1
- Q2 Cost: tokens, tool calls and wall time per run, as a ratio
- Q3 Adherence: did each run freeze before app code, verify, and (ADD 5) use seal.sh and write threats and trust:

## BUDGET
14 agent runs: amb1 x3 per arm; wm1 then wm2 in one workspace x2 per arm. One model, one prompt for both arms.
Decision rule, fixed before the runs: "no evidence against" = ADD 5 ships no more failures than 4.1.1 and costs at most 1.3x;
the milestone bar (fewer failures) needs strictly fewer. n is too small for a significance claim either way.
Hidden probes sha256: 7176c9041f363a9a2d7100b87d263f1974b0d4e746860d79bf38ec41b1367575

## FINDINGS
- Q1 bugs: ADD 5 failed 2 hidden tests (list shape, unstated in the task), 4.1.1 none; neither failed a probe. No bug-catching gain measured.
- Q2 cost: tokens 1.18x, tool calls 1.44x, wall time 1.45x.
- Q3 adherence: all runs froze and verified; ADD 5 used seal.sh; ws4 has no trust: line or threats; no run could start a subagent.
- Rule fixed at freeze: not met. Detail: benchmark/results/2027-01-add5-pilot/README.md

## EVIDENCE
- `python3 tools/score.py` over 10 final workspaces; results in benchmark/results/2027-01-add5-pilot/results.json
- probe file changed after the first scoring (harness reset, one over-strict assert): v1 sha 7176c904, final b1daf1b4
- verdict: RISK-ACCEPTED
