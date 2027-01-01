---
type: Task
title: two seal.sh faults the rerun hit
status: build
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
