---
type: Task
title: EVIDENCE says what the green does not show
status: build
milestone: evidence-without-lean
risks: [method-drift, turn-cost]
scope: [add-method/skill/add/, add-method/src/add_method/_bundled/skill/add/, .claude/skills/add/, add-method/tests/test_trust_line.py, add-method/docs/, add-method/CHANGELOG.md, ADD-proof-design.md, .add/]
gives: [S1 the shipped skill tree skill/add]
---
## CARD
goal: a reviewer reads one line and knows what was sampled, assumed or left out · why: Rattle states its trusted base beside every guarantee; ADD's PASS leaves the reader to infer its limits
## RULES
- M1 the verdict step asks for a `trust:` line naming what the green does not show: sampled, assumed, not covered (from: ADD-proof-design.md §6)
- M2 the format example and the book's verdict chapter show it (from: derived: the example is what gets copied)
- R:EMPTY `trust: none` is refused: every green has a limit (from: derived: a line that can say nothing will)
- R:BUDGET SKILL.md stays ≤ 200 lines, three trees identical, no fifth reference (from: PROJECT.md invariants)
## ASSUMPTIONS
- A1 [which] Quick keeps its own record and gets no `trust:` line → a Quick reader still infers the limits → ceremony on the commonest lane if wrong the other way
- A2 [which] closed tasks and the book's recorded real runs are not back-filled → old EVIDENCE has no `trust:` → history stays true
## PLAN
strategy: guard first; one clause in the verdict step, paid for by cutting the sentence it replaces · check: cd add-method && python3 -m pytest -q tests/test_trust_line.py · regression: cd add-method && python3 -m pytest -q
observes: M1 → share of EVIDENCE sections with a specific `trust:` line in the next benchmark run · below half → move or cut it
## CHECKS
- C1 covers: M1, R:EMPTY · acceptance · add-method/tests/test_trust_line.py::test_the_verdict_step_asks_for_it · falsifier: `trust:` advised in prose but absent from the EVIDENCE list
- C2 covers: M2 · acceptance · add-method/tests/test_trust_line.py::test_the_examples_show_a_specific_limit · falsifier: an example that says "none"
- C3 covers: R:BUDGET · regression · add-method/tests/test_skill_only.py · falsifier: a 201st line, a drifted tree
