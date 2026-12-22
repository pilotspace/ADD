---
type: Task
title: A `model` check for rules that span a sequence of operations
status: done
milestone: evidence-without-lean
risks: [method-drift, turn-cost, false-assurance]
scope: [add-method/skill/add/, add-method/src/add_method/_bundled/skill/add/, .claude/skills/add/, add-method/tests/test_reference_model.py, add-method/docs/, add-method/CHANGELOG.md, ADD-proof-design.md, .add/]
gives: [S1 the shipped skill tree skill/add]
---
## CARD
goal: a bug that appears only when two operations combine is caught before the verdict · why: 5 of 9 seeded bugs passed one-example-per-rule checks and none passed a reference model (ADD-proof-design.md §3)
## RULES
- M1 a rule that must hold across a sequence of operations gets a `model` check (from: ADD-proof-design.md §4)
- M2 references/evidence.md shows one that runs with the standard library alone and says when to use it (from: derived: the example is what gets copied)
- M3 it says what the check does not catch: a misreading the model shares with the code (from: ADD-proof-design.md T2)
- R:COMBINED the shown example fails a build whose bug needs two operations (from: the CARD)
- R:EVERYWHERE the check is not asked of every task (from: PROJECT.md method D5, adherence is not free)
- R:BUDGET SKILL.md stays ≤ 200 lines, three trees identical, no fifth reference (from: PROJECT.md invariants)
## ASSUMPTIONS
- A1 [which] the design's `evidence: L0–L2` PLAN field is dropped: a mode on the CHECKS line already says it → no ladder is named in the skill until Lean is measured → one field fewer to write
- A2 [experience] the example is Python; other stacks translate it → friction for non-Python users → it is about 25 plain lines
- A3 [which] effect on cost and escapes is not measured here → the milestone's last EXIT box stays open until model-check-yield
## PLAN
strategy: guard executes the documented example against a correct build and combined-operation mutants · check: cd add-method && python3 -m pytest -q tests/test_reference_model.py · regression: cd add-method && python3 -m pytest -q
observes: M1 → `model` checks written, and defects they alone caught, in the next benchmark run · zero caught → cut it
## CHECKS
- C1 covers: M1, R:EVERYWHERE · acceptance · add-method/tests/test_reference_model.py::test_the_checks_step_names_its_trigger · falsifier: a `model` check demanded with no condition
- C2 covers: M2 · acceptance · add-method/tests/test_reference_model.py::test_the_documented_example_passes_a_correct_build · falsifier: an example that does not run
- C3 covers: R:COMBINED · acceptance · add-method/tests/test_reference_model.py::test_the_documented_example_fails_a_combined_bug · falsifier: traces too short or values too sparse to collide
- C4 covers: M3 · acceptance · add-method/tests/test_reference_model.py::test_it_says_what_it_cannot_catch · falsifier: the model sold as proof
- C5 covers: R:BUDGET · regression · add-method/tests/test_skill_only.py · falsifier: a 201st line, a drifted tree
## EVIDENCE
freeze: bd805ca · head: 119a70f
seal: git diff bd805ca 119a70f -- .add/tasks/reference-model.md add-method/tests/test_reference_model.py → empty
check: `cd add-method && python3 -m pytest -q tests/test_reference_model.py` → exit 0 · 6 passed
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 213 passed, 2 skipped; `pytest -q benchmark/tests` → exit 0 · 557 passed, 16 skipped; `mkdocs build --strict` → exit 0; book_lint clean
consumers: S1 → three skill trees byte-identical; both installer twins green in the regression run
budget: SKILL.md 200 lines before and after; 13538 → 13709 bytes, shared by the three tasks of this milestone
residue: security — the example runs local code only; false-assurance — the section says it samples and shares the builder's misreadings; turn-cost — asked only where a rule spans a sequence
probes: none — no security risk; the guard already runs the documented example on one correct build and three combined-operation bugs
trust: 20,000 sequences, seed 1, up to 12 operations; the 4-of-9 against 9-of-9 comes from one fixture whose bugs and checks have one author; effect on real tasks, cost and escapes not covered
lens: build=method-steward · refute=self cold reread · found: 1 in the milestone (a floor sentence in constraint 2 had been cut to save a line; restored before the commit)
verdict: RISK-ACCEPTED — every check held on this commit. Yield and cost are not measured until model-check-yield. Owner: the repository owner, who approved part A on 2026-12-22.
