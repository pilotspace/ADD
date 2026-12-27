---
type: Task
title: Goal block — every task CARD states one outcome, what it leaves out, and how done is seen
status: done
milestone: goal-setup
risks: [compatibility]
scope: [.add/tasks/goal-block.md, add-method/tests/test_goal_block.py, benchmark/tests/test_goal_block_template.py, add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/skill/add/references/format.md, add-method/src/add_method/_bundled/skill/add/references/format.md, .claude/skills/add/references/format.md, add-method/CHANGELOG.md]
gives: [S1 the task CARD format — goal / why / out / done-when — that benchmark.goal_metrics reads]
---
## CARD
goal: the task template and its rules make every new CARD carry one outcome, an `out:` list and `done-when:` items tied to checks, and the build and verify steps enforce them
why: owner, 2026-12-09: a goal and its limits decide focus; failures named: scope overrun / gold-plating, no clear done, goals too big. Baseline: 0/38 benchmark CARDs had a limit or a done signal (goal-metrics)
out: measuring the effect → goal-ab; milestone CARD format → unchanged (it has SCOPE and EXIT); the Quick lane → no CARD, unchanged
done-when: C1, C2, C3, C4, C5

## RULES
- M1 SKILL.md's task template CARD has four lines: `goal:` (one outcome, true when done), `why:`, `out:` (what the request leaves for later → where it goes, or `none — <why>`), `done-when:` (check ids or a measured threshold) (from: milestone DECISIONS — out: list, done-when ↔ CHECKS)
- M2 SKILL.md states the CARD rules: one outcome; two outcomes are two tasks; build none of `out:`; each done-when item is a check id or a threshold (from: DECISIONS — one goal = one outcome; scope overrun)
- M3 Build stays out of `out:` as it stays inside `scope:`; a changed goal is a reason to refreeze (from: METHOD — build stays inside the limits; goal drift is a refreeze)
- M4 A PASS answers each done-when item (from: DECISIONS — verify records evidence per line)
- M5 references/format.md's Task example CARD has the same four fields (derived: the long reference must not teach the old one-line form)
- M6 benchmark.goal_metrics parses SKILL.md's template CARD into all four fields (from: gives S1 — the meter goal-ab uses must read the format the skill teaches)
- R:PIN every existing add-method test stays green with no test edited; trees byte-identical; STE holds; skill-trim's budget (≤ 2,100 words, ≤ 192 lines) holds (from: PROJECT invariants; skill-trim refreeze d6a4ae8)

## ASSUMPTIONS
- A1 [which] "No stop-and-ask": an unclear goal is a reading the model takes and writes as an ASSUMPTION, as today → no new rule text (owner decision) → cost: none in text; goal-ab shows whether goals still drift
- A2 [experience] the model reads `out:` as a ban on building, not on mentioning or designing for → "build none of it" says build → cost: a model that also stops designing for later items; goal1's oracle would not see it, extras would read 0, so goal-ab could overstate the gain
- A3 [compatibility] existing task files with the one-line CARD stay valid: nothing parses CARD strictly, and goal_metrics reads both forms → cost: none known

## PLAN
strategy: the drafted text (2,096 words, 191 lines, STE clean) into the three SKILL.md trees; the format.md example in three trees; a pinning test per rule; a benchmark test that the meter parses the template · check: `cd add-method && python3 -m pytest -q tests/test_goal_block.py` and `python3 -m pytest -q benchmark/tests/test_goal_block_template.py` · regression: `cd add-method && python3 -m pytest -q` (pins, STE, parity, budgets) and `python3 -m pytest -q benchmark/tests`
observes: M2 → goal-ab's g3_bounded, g2_observable and extras built per run · bounded below 0.5 on the new arm → rework the CARD bullet

## CHECKS
- C1 covers: M1 · add-method/tests/test_goal_block.py::test_template_card_has_four_fields · falsifier: the one-line `goal: · why:` kept, or `out:` without a `none — why` form
- C2 covers: M2 · test_card_rules_are_stated · falsifier: a bullet that says "limits" but never "build none", or no split rule
- C3 covers: M3, M4 · test_build_and_verify_use_the_card · falsifier: Build still names only `scope:`; PASS never mentions done-when
- C4 covers: M5 · test_format_reference_example_uses_the_block · falsifier: format.md still shows only goal and why
- C5 covers: M6, R:PIN · benchmark/tests/test_goal_block_template.py::test_meter_reads_the_template + the full add-method suite · falsifier: a field name the meter does not parse (e.g. `limits:` spelled `non-goals:`)

## EVIDENCE
verdict: PASS
- freeze 21e893e · head b38bed2 · seal diff (task file + two test files): empty; no add-method test edited since the freeze
- check: `cd add-method && python3 -m pytest -q tests/test_goal_block.py` → 4 passed; `python3 -m pytest -q benchmark/tests/test_goal_block_template.py` → 1 passed (red before build: 5 failed)
- regression: `cd add-method && python3 -m pytest -q` → exit 0, 220 passed, 2 skipped (pins, STE, parity, trees byte-identical, skill-trim budget); `python3 -m pytest -q benchmark/tests` → exit 0, 604 passed, 16 skipped
- done-when: C1 ✓ C2 ✓ C3 ✓ C4 ✓ C5 ✓ (above)
- consumers (S1): benchmark.goal_metrics reads the template CARD into all four fields (C5); the old one-line form still parses (goal-metrics C1)
- size: SKILL.md 2,096 words, 191 lines (trim 2,026 / 186 + goal block 70 / 5; before the trim 2,205 / 200)
- residue: text-only change; compatibility — existing one-line CARDs stay valid, nothing parses CARD strictly
- second kind of evidence (risks: compatibility): the meter test (C5) is a consumer check of the format, apart from the text pins
- probes: none — the behavior question (does the model fill the block, and does it change scope and done) is goal-ab's
- lens: own cold reread of RULES and ASSUMPTIONS against the owner decisions; caught A2 — "build none of it" can also suppress designing for later items, which goal1's meters would not see; it stays an ASSUMPTION for goal-ab to read in the transcripts
