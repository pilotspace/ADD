---
type: Task
title: Put the risk → second-evidence map where the model reads it
status: done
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
verdict: PASS
freeze: 3d98ff3 · head: d1c1071 (build) · verified on the committed tree
- seal: `git diff 3d98ff3 HEAD -- .add/tasks/evidence-inline.md add-method/tests/test_evidence_inline.py benchmark/tests/test_second_kind.py` → empty. `benchmark/cut_census.py` was a stub in the freeze and is the build's code (in scope).
- check C1–C3: `cd add-method && python3 -m pytest -q` → 210 passed, 2 skipped, exit 0 (includes test_evidence_inline.py); `python3 -m pytest -q benchmark/tests` → 569 passed, 16 skipped, exit 0 (includes test_second_kind.py)
- regression C4: the same two runs; test_ste100, test_skill_only, test_blind_spots green. SKILL.md 2,209 words, 199 lines.
- behavior C5: `run-all --family amb --arms add-4 --wms 1 --reps 8 --runs-root benchmark/runs-evidence --retries 3` → 8/8 done, $11.89. `second_evidence_kind` over the runs' risk tasks → 6/8 True (75%) against 0/9 baseline. Threshold ≥ 50%: held. Details: benchmark/results/2026-12-evidence-inline.md
- consumers (S1): `git grep second_evidence_kind` → cut_census.py (the risk-second-kind row) and benchmark/tests/test_second_kind.py only; both green.
- residue: security — none (regex over local text, no input from outside). compatibility — the evidence.md header and §3 change; the reference stays routed and named by the invariant. cost — mean run $1.49 against $1.48 baseline; within noise. Detector: rep 7's slot `acceptance+concurrency-risk` names the risk, not a mode, and still counts. Without it 5/8 (62.5%) still passes. A stricter detector is a later Task, not a defect here.
- probes: the rep 7 relabel above (a decorated acceptance outside parentheses). It counts, and the threshold holds without it.
- observes: M4 → `risk-second-kind` in each benchmark census · below 50% of risk tasks on the next amb run · reopen with `fixes: evidence-inline@<verify sha>`
- lens: own cold reread of the task file and of 4 runs' CHECKS lines; caught the rep 7 relabel.
