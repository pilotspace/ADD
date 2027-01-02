---
type: Task
title: two seal.sh faults the rerun hit
status: done
milestone: add-5-loop
risks: [false-assurance]
scope: [.add/tasks/pilot-seal-bugs.md, add-method/skill/add, add-method/src/add_method/_bundled/skill/add, .claude/skills/add, add-method/tests/test_seal_pilot_bugs.py]
gives: [S1 seal.sh commands, exit codes and the lines audit reads]
---
## CARD
goal: a sealed test directory survives build caches, and a refused proof cannot be followed by a pass
why: ws11 froze __pycache__ and could never pass check; ws13 committed verify after prove had refused

## RULES
- M1 freezing a directory leaves build output out of the commit and of the comparison, with no .gitignore needed (from: rerun ws11)
- R:REFUSED verify refuses PASS and RISK-ACCEPTED while the last prove was refused; HARD-STOP is still recorded (from: rerun ws13)

## PLAN
strategy: one shared exclude pattern; prove leaves a refused marker until it succeeds
check: cd add-method && python3 -m pytest -q tests/test_seal_pilot_bugs.py
regression: cd add-method && python3 -m pytest -q
deps: none

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_seal_pilot_bugs.py::test_a_sealed_directory_survives_build_caches · falsifier: snapshot still counts the committed cache
- C2 covers: R:REFUSED · acceptance · ::test_a_refused_proof_blocks_a_pass · falsifier: only a missing block is noticed

## LOG
second reader (self): a project may seal a tree that keeps fixtures under __pycache__; unlikely, and already unwatched. An agent can delete the marker by hand, which nothing prevents.

## EVIDENCE
consumers: none beyond the skill
residue: the marker can be deleted by hand
probes: none — two narrow fixes, each with a red check from a real run
trust: a commit of build output made after the freeze inside a sealed directory is not watched
lens: self only
verdict: PASS
<!-- proof -->
proved: 0d8c90fa · 2027-01-01T12:12:58Z
  seal: intact pilot-seal-bugs (freeze 6ae86704, last seal point 6ae86704)
  `cd add-method && python3 -m pytest -q tests/test_seal_pilot_bugs.py` → exit 0 · 2 passed in 6.58s
  `cd add-method && python3 -m pytest -q` → exit 0 · 406 passed, 2 skipped in 274.15s (0:04:34)
  `python3 -m pytest -q benchmark/tests` → exit 0 · 563 passed, 16 skipped in 266.52s (0:04:26)
  gates: none declared
<!-- /proof -->
