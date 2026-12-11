---
type: Task
title: Goal metrics — score a task's goal block and what it changes in the plan and the build
status: done
risks: []
scope: [benchmark/goal_metrics.py, benchmark/tests/test_goal_metrics.py, benchmark/results/2026-12-goal-metrics-baseline.md]
gives: [S1 benchmark.goal_metrics — parse_card, lint, done_when_coverage, done_when_answered, out_of_limit_rules, task_scope, goal_drift, score_workspace, CLI --runs/--out]
---
## CARD
goal: a run's task files get numbers for goal quality (G1–G4), done-when coverage and answers, out-of-limit rules, per-task scope adherence and goal drift, for the old one-line CARD and the new goal block alike
why: milestone goal-setup needs the plan and execution metrics before goal-ab can compare old against new (owner decisions 2026-12-09)

## RULES
- M1 parse_card reads the old one-line CARD (`goal: X · why: Y`) and the new block (`goal:`, `why:`, `out:` inline `;`-separated or as `  - ` lines, `out: none — <why>`, `done-when:`); an absent field is None or [] (from: milestone DECISIONS)
- M2 lint gives G1 kind (outcome | deliverable | activity), G2 observable (done-when present and every item covered), G3 bounded (out items, or out none with a reason), G4 single (not a list of outcomes) (from: milestone METHOD)
- M3 done_when_coverage = share of done-when items whose check ids all exist on CHECKS lines, or that state a threshold (≥ ≤ >= <= followed by a number); None when there is no done-when (from: DECISIONS "every line appears on some CHECKS covers: line")
- M4 done_when_answered = share of done-when items whose check ids all appear in EVIDENCE; None when no done-when or EVIDENCE is empty (from: DECISIONS "verify records evidence per line")
- M5 out_of_limit_rules counts RULES lines that name an `out:` item: at least two of its content words, or its only one (from: METHOD "RULES trace to the goal")
- M6 task_scope: per task slug, the files changed from its first `freeze(<slug>)` commit to its `verify(<slug>)` commit (else HEAD), and those outside the task's frozen `scope:` (from: METHOD execution metrics)
- M7 goal_drift: per slug, whether goal, out or done-when differ between the first freeze and HEAD, and the number of `refreeze(<slug>)` commits (from: METHOD "goal drift")
- M8 score_workspace aggregates one run; the CLI scores every record under each --runs root, writes a markdown report, and exits 2 when a root has no record (derived: same contract as benchmark.calibration)
- R:HOUSE housekeeping never counts outside scope: `.add/`, `.gitignore`, `__pycache__/`, `*.pyc`, `.pytest_cache/` (from: goal-baseline Q2 — overruns were mostly these)
- R:ZERO a metric with no denominator is None, never 0 or 1 (derived: a missing done-when must not read as perfect or as failed coverage)

## ASSUMPTIONS
- A1 [which] the lint is a keyword heuristic, the same one goal-baseline used → it is a trend meter, not a judge → cost if wrong: G1 counts drift by a few goals; the report shows the goal text so a human can audit
- A2 [which] G5 sized is not linted from text → goal_drift stands in for it (a goal that needed a second freeze) → cost: a too-big goal that never refreezes goes unseen
- A3 [order] the first freeze of a slug is its contract; later refreezes are drift → cost: a refreeze that only fixes a typo counts as drift; the count is reported, not gated

## PLAN
strategy: one stdlib module mirroring benchmark.calibration; tests build tiny git repos in tmp_path · check: `python3 -m pytest -q benchmark/tests/test_goal_metrics.py` · regression: `python3 -m pytest -q benchmark/tests`

## CHECKS
- C1 covers: M1 · test_parse_old_card, test_parse_new_block_inline_and_bullets, test_parse_out_none · falsifier: a parser that only reads the one-line form, or keeps "none — why" as an out item
- C2 covers: M2 · test_lint_kinds, test_lint_observable_bounded_single · falsifier: bounded true for a silent out, single true for "A, B and C"
- C3 covers: M3, R:ZERO · test_done_when_coverage · falsifier: counting an item whose id is missing from CHECKS, or 0.0 when there is no done-when
- C4 covers: M4 · test_done_when_answered · falsifier: answered when only some of an item's ids are in EVIDENCE
- C5 covers: M5 · test_out_of_limit_rules · falsifier: one shared stop word counts as a match
- C6 covers: M6, R:HOUSE · test_task_scope_per_task · falsifier: one range for the whole repo, or .gitignore counted outside
- C7 covers: M7 · test_goal_drift · falsifier: drift read from the refreeze count alone, or a why-only edit counted
- C8 covers: M8 · test_cli_reports_and_exit_2 · falsifier: exit 0 on an empty root

## EVIDENCE
verdict: PASS
- freeze 4bbbcf7 · head e10ed7d · seal diff (task file + test file): empty
- check: `python3 -m pytest -q benchmark/tests/test_goal_metrics.py` → exit 0, 11 passed (red before build: 11 NotImplementedError)
- regression: `python3 -m pytest -q benchmark/tests` → exit 0, 593 passed, 16 skipped, on the clean committed tree
- consumers: none yet (goal-ab is the first); S1 is new
- residue: read-only; git is called with argument lists, no shell; no network. Two parser fixes found on real runs and kept inside M1: wrapped goal lines are folded back (8 amb1 goals were cut mid-sentence), and the state-verb match is case-sensitive ("GET /bookings" had read as the verb "gets")
- baseline (benchmark/results/2026-12-goal-metrics-baseline.md, 38 amb1 runs, old CARD): g1_outcome 0.25–0.40, g2_observable 0.0, g3_bounded 0.0, g4_single 0.0–0.25, done-when absent (None), out-of-limit rules 0, files outside scope ≤0.25 per run, goal drift ≤0.06, refreezes 0–0.69
- probes: none — read-only meter; the 38-run rescore is the real-data probe, and its goal table is printed for audit
- lens: none — no `risks:`; own cold reread caught that G2 needs CHECKS ids, so parse_card carries them
- A1 (heuristic lint) stands: G1 calls "a service where X happens" an outcome; the A/B compares arms under the same meter
