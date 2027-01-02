---
type: Task
title: at most three tries, a person's feedback after each
status: done
milestone: add-5-loop
kind: feature
risks: [false-assurance]
scope: [.add/tasks/try-loop.md, add-method, .claude/skills/add, README.md]
gives: [S1 seal.sh commands, exit codes and the lines audit reads]
---
## CARD
goal: a task is solved in at most three tries, and a person answers after each one
why: the user asked for a loop that tries at most 3 times, each time with human feedback

## RULES
- M1 `tries:` in PROJECT.md (1 to 3) is fixed into the task at freeze (from: request · derived: a later edit must not lift the limit)
- M2 `feedback <slug> accept|again <person> '<words>'` records the person's answer to a proven try and commits it (from: request)
- M3 new projects get `tries: 3` from the skill's PROJECT.md template (from: request)
- R:UNANSWERED verify refuses PASS and RISK-ACCEPTED unless the latest proof was accepted and the code has not changed since (from: request)
- R:FOURTH once `tries` rejections are recorded, prove and feedback refuse (from: request)
- R:NOBODY a proxy, the agent itself or a placeholder is not a person (from: derived: human feedback)
- R:UNPROVEN feedback with no current proof, or twice on one proof, is refused (from: derived: one answer per try)
- R:EDITED audit fails a done task that was not accepted, or that has more tries than allowed (from: derived: hand edits must show)

## ASSUMPTIONS
- A1 [which] "3 tries inside the six beats, or instead of them" → inside, as the draft the user confirmed
- A2 [absent] a project with no `tries:` → behaves as before → existing 4.x and 5.0 projects are not stopped mid-task
- A3 [who] unattended runs → stop after the first try, task left open

## PLAN
strategy: a feedback command writes one LOG line and a try(<slug>) commit; verify, prove and audit count them
check: cd add-method && python3 -m pytest -q tests/test_seal_tries.py
regression: cd add-method && python3 -m pytest -q
deps: none

## CHECKS
- C1 covers: M1 M2 · acceptance · add-method/tests/test_seal_tries.py::test_an_accepted_try_can_be_verified · falsifier: feedback is not recorded
- C2 covers: R:UNANSWERED · acceptance · ::test_no_pass_without_acceptance · falsifier: any old accept counts after the code changed
- C3 covers: R:FOURTH · acceptance · ::test_there_is_no_fourth_try · falsifier: the count comes from a file the agent can edit
- C4 covers: R:NOBODY R:UNPROVEN · acceptance · ::test_only_a_person_answers_a_proven_try_once · falsifier: "proxy" passes
- C5 covers: M1 R:EDITED · acceptance · ::test_audit_and_the_limit_survive_edits · falsifier: removing tries: after the freeze lifts the gate
- C6 covers: M3 · acceptance · ::test_the_skill_teaches_the_loop · falsifier: only the script knows

## LOG
second reader (fresh subagent): reproduced stranded and stale accepts, forged try commits, CRLF audit bypass and an uncommitted limit lift; fixed in 649713f2 with checks in refreeze-1
residue: a typed `feedback` or `proved:` line can be forged by the agent (review catches it); a new task starts a new count; after three rejections only HARD-STOP can be recorded
sample project: three rejections stopped and refused a fourth; an accepted try reached RISK-ACCEPTED (stand-in reviewer, not a real person)
second reader (self): the agent can still type a name and words itself; the script cannot tell. Counting proofs would punish ordinary re-proving, so a try is counted when a person answers it.

## EVIDENCE
<!-- proof -->
proved: 649713f2 · 2027-01-02T17:27:29Z
  REFREEZE add/try-loop/refreeze-1: refreeze(try-loop): keeps — adds checks for the holes the second reader reproduced
  seal: intact try-loop (freeze b196e27c, last seal point 73f8f09f)
  `cd add-method && python3 -m pytest -q tests/test_seal_tries.py` → exit 0 · 14 passed in 99.96s (0:01:39)
  `cd add-method && python3 -m pytest -q` → exit 0 · 428 passed, 2 skipped in 515.33s (0:08:35)
  `python3 -m pytest -q benchmark/tests` → exit 0 · 563 passed, 17 skipped in 290.01s (0:04:50)
  gates: none declared
<!-- /proof -->
verdict: RISK-ACCEPTED
