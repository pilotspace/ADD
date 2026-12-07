---
type: Task
title: Put the risk → second-evidence map where the model reads it
status: build
risks: [compatibility, cost]
scope: [.add/tasks/evidence-inline.md, add-method/tests/test_evidence_inline.py, benchmark/tests/test_second_kind.py, benchmark/cut_census.py, add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/skill/add/references/evidence.md, add-method/src/add_method/_bundled/skill/add/references/evidence.md, .claude/skills/add/references/evidence.md, add-method/CHANGELOG.md, benchmark/results/2026-12-evidence-inline.md, .add/PROJECT.md]
gives: [S1 cut_census.second_evidence_kind(text) -> bool | None, and its census row risk-second-kind]
---
## CARD
goal: a task that declares `risks:` names a second kind of evidence for them, because SKILL.md carries the map · why: add-cut-census call #3. evidence.md (1,919 words) was read in 2/21 runs, though 21/21 declared `risks:`. In the 8-rep runs, 0/9 risk tasks under the shipped skill named a second kind (2/10 under 4.1.0).

## RULES
- M1 SKILL.md's Direction section maps the common risk classes to a second check kind: at least authorization, data, `gives:`/compatibility and concurrency (from: references/evidence.md §3; census call #3)
- M2 SKILL.md tells the model what to do when a risk has one kind only: say so as an ASSUMPTION (from: references/evidence.md §3)
- M3 `cut_census.second_evidence_kind(text)` returns None for a task with no `risks:`, True when a CHECKS kind slot names a kind other than acceptance, unit or regression, or an ASSUMPTION states one kind only, and False otherwise (from: derived: the measurement M4 needs)
- M4 On amb1, at least half of the risk-declaring tasks in 8 runs name a second kind (from: request "fix evidence.md"; baseline 0/9)
- R:GROW SKILL.md stays ≤ 2,209 words, ≤ 200 lines, ASD-STE100 valid; trees byte-identical; every pinned phrase and every reference stays routed (from: .add/PROJECT.md invariants; ste100-skill; test_skill_only)
- R:HOLLOW a kind slot that only decorates acceptance — "acceptance (risks: authorization)" — does not count as a second kind (from: derived: seen in base/rep4; a relabel is not a second kind)

## ASSUMPTIONS
- A1 [which] The model skips the second kind because the map sits in an unread reference, not because it judges the risks low → if wrong, M4 fails and the fix is elsewhere (for example a template slot)
- A2 [which] evidence.md stays: the invariant names it, and it holds release, escape and agentic depth. Only its header and §3 lead-in change → cost: its 1,900 words stay, but they cost nothing when unread
- A3 [which] "unit" counts as the same kind as acceptance → cost: a real unit-level property test is undercounted
- A4 [experience] claude-sonnet-5, medium effort, amb1 only; transfer is not proven
- A5 [when] Second-kind checks add planning and build cost. Cost is reported, not gated

## PLAN
strategy: Replace SKILL.md's one-line pointer with a compact map plus the ASSUMPTION fallback, funded by trimming duplicate words. Add `second_evidence_kind` and a census row. Work in a worktree while the persona-routing benchmark runs; merge after it ends, then run amb1 at 8 reps.
check: `python3 -m pytest -q benchmark/tests/test_second_kind.py` + `cd add-method && python3 -m pytest -q tests/test_evidence_inline.py` + the census of `benchmark/runs-evidence`
regression: the full suites — `cd add-method && python3 -m pytest -q` and `python3 -m pytest -q benchmark/tests`

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_evidence_inline.py::test_direction_maps_risks_to_a_second_kind · falsifier: the one-line pointer to evidence.md kept, or the map put only in the reference
- C2 covers: M2 · acceptance · add-method/tests/test_evidence_inline.py::test_one_kind_only_is_an_assumption · falsifier: the map without a fallback
- C3 covers: M3, R:HOLLOW · acceptance · benchmark/tests/test_second_kind.py · falsifier: any kind slot that differs from the literal "acceptance" counted, so "acceptance (risks: authorization)" passes
- C4 covers: R:GROW · regression · add-method/tests/test_ste100.py + test_skill_only.py + test_blind_spots.py + the full add-method suite · falsifier: the map added without trimming, or a pinned phrase trimmed away
- C5 covers: M4 · acceptance (behavior) · 8 amb1 runs in `benchmark/runs-evidence`, then `second_evidence_kind` over their risk tasks: ≥ 50% True · falsifier: a map the model ignores

## EVIDENCE
<written once, at verify>
