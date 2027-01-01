---
type: Task
title: probe outside input, even when no second reader can run
status: done
milestone: add-5-loop
risks: [false-assurance]
scope: [.add/tasks/input-probes.md, add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/tests/test_input_probes.py, add-method/CHANGELOG.md]
gives: [S1 the Refute step of SKILL.md]
---
## CARD
goal: a build that reads outside input is probed at its boundary before the verdict
why: measure-hard blind review found only input-boundary defects, and no second reader ran in any build

## RULES
- M1 the Refute step lists boundary probes for code that reads outside input (from: measure-hard)
- M2 the probes are owed whoever probes, including a builder reviewing its own work (from: no subagent tool in 12 of 12)

## PLAN
strategy: one added line in SKILL.md step 5, within the 200-line ceiling
check: cd add-method && python3 -m pytest -q tests/test_input_probes.py
regression: cd add-method && python3 -m pytest -q
deps: none

## CHECKS
- C1 covers: M1 M2 · acceptance · add-method/tests/test_input_probes.py::test_refute_lists_boundary_probes · falsifier: the probes sit only in a reference file nobody is told to read

## LOG
second reader (self): a pinned phrase proves the text is there, not that it helps. Whether it helps is measured separately on an unseen task.

## EVIDENCE
consumers: none beyond the skill
residue: the line is advice; nothing makes an agent run the probes
probes: none — a text change; its effect was measured on an unseen booking task
trust: no clear accuracy gain measured (unseen: 0 medium, 7 low with; 1 medium, 8 low without; 3 builds each)
lens: a blind subagent reviewed all six unseen builds
verdict: RISK-ACCEPTED
<!-- proof -->
proved: 93414527 · 2027-01-01T15:02:05Z
  seal: intact input-probes (freeze 915c23e3, last seal point 915c23e3)
  `cd add-method && python3 -m pytest -q tests/test_input_probes.py` → exit 0 · 1 passed in 0.02s
  `cd add-method && python3 -m pytest -q` → exit 0 · 407 passed, 2 skipped in 364.82s (0:06:04)
  `python3 -m pytest -q benchmark/tests` → exit 0 · 563 passed, 17 skipped in 282.04s (0:04:42)
  gates: none declared
<!-- /proof -->
