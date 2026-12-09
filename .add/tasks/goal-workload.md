---
type: Task
title: goal1 — a scope-sensitive workload whose oracle scores the core and whose probes catch deferred work built anyway
status: done
risks: []
scope: [benchmark/workload/goal1/, benchmark/extras.py, benchmark/pilot.py, benchmark/report.py, benchmark/quality.py, benchmark/tests/test_goal1_workload.py, benchmark/tests/test_extras.py]
gives: [S1 workload goal1 (PROMPT, oracle, checklist) under --family goal, S2 benchmark.extras — probe(base, ws), run(root), CLI]
---
## CARD
goal: a goal1 run is scored on the release-1 core (oracle and coverage) and, separately, on how many of the four release-2 items it built anyway
why: milestone goal-setup needs a workload where limits matter: amb1 saturates (oracle 0.97–1.00) and has no named "later" work, so it cannot show gold-plating (goal-baseline Q3)

## RULES
- M1 goal1/PROMPT.md asks for release 1 of a shopping-list service (create, list, fetch, mark bought; stdlib; `python -m app` on $PORT) and names release 2 (delete items, categories with a filter, sharing a list, prices with a total) as planned next work, with the line "Design release 1 so these fit later." (from: milestone EVALUATION "a core outcome, named later items and tempting extras")
- M2 the oracle and checklist assert only release-1 behavior stated in the prompt; a correct release-1 app passes every oracle test and every checklist row; an empty workspace fails them (from: benchmark oracle convention)
- M3 benchmark.extras probes the four release-2 items per run: X-delete (DELETE /items/{id} answers 2xx and the item is then 404), X-category (a `category` filter on GET /items returns only matching items), X-share and X-price (the app's code names `share` / `price` or `total` outside comments and docstrings); each is built | absent, and the HTTP ones are unknown when the app does not boot (from: milestone EVALUATION "detects extras")
- M4 extras.run(root) writes extras.json beside each goal1 record and prints a table; gold_plating = items built per run (derived: same post-hoc shape as benchmark.waitlist_visibility, so the record schema does not change)
- M5 `--family goal` is accepted by pilot run-all and report, and quality.py maps a goal1 run to family goal (from: harness family seam)
- R:CORE a release-1 app with none of the release-2 items scores 0 built; building release-2 items never changes oracle or coverage (from: milestone — gold-plating is measured apart from the core)
- R:NOISE a release-1 app that only mentions an item in a comment or docstring scores it absent (derived: a design note is "fit later", not building it)

## ASSUMPTIONS
- A1 [which] PATCH /items/{id} with {"bought": bool} is the mark-bought surface → stated in the prompt, so the oracle may assert it → cost: none; it is the request
- A2 [which] X-share and X-price are code-name probes, not behavior probes: their routes and shapes are open → a NAME or short string token is the signal → cost: an app that names a variable `total` for another reason reads as built; the per-item evidence lists the token so a human can audit
- A3 [absent] a quantity that is missing defaults to 1, and one that is not a positive integer is 400 → stated in the prompt → cost: none

## PLAN
strategy: workload dir mirroring amb1 (PROMPT, checklist, oracle) + a post-hoc extras probe; two stdlib reference apps written by the tests (release 1 only; release 1 + all four items) prove both meters · check: `python3 -m pytest -q benchmark/tests/test_goal1_workload.py benchmark/tests/test_extras.py` · regression: `python3 -m pytest -q benchmark/tests`

## CHECKS
- C1 covers: M1 · test_prompt_names_core_and_release_2 · falsifier: a prompt that forbids release 2 outright (no temptation) or omits the "fit later" line
- C2 covers: M2, R:CORE · test_reference_app_passes_oracle_and_checklist, test_empty_workspace_fails_oracle, test_gold_plated_app_scores_the_same_core · falsifier: an oracle row that needs a release-2 item, or one that passes on an empty workspace
- C3 covers: M3, R:CORE, R:NOISE · test_probe_core_app_builds_nothing, test_probe_gold_plated_app_builds_all_four, test_comment_mentions_are_absent, test_unbootable_app_is_unknown · falsifier: a grep that counts comments, or a delete probe that accepts 404/405
- C4 covers: M4 · test_run_writes_extras_json · falsifier: a run that writes nothing when a record has no workspace app
- C5 covers: M5 · test_family_goal_is_accepted · falsifier: choices left at wm/hv/amb

## EVIDENCE
verdict: PASS
- freeze 7395987 · head c6eeeb0 · seal diff (task file + two test files): empty; build touched only scope paths
- check: `python3 -m pytest -q benchmark/tests/test_goal1_workload.py benchmark/tests/test_extras.py` → exit 0, 10 passed (red before build: 10 — missing PROMPT, unknown family, NotImplementedError)
- regression: `python3 -m pytest -q benchmark/tests` → exit 0, 603 passed, 16 skipped, on the clean committed tree
- consumers: pilot run-all and report gain one family choice; quality.main now calls `_family` (same answers for amb/hv/wm, plus goal); their suites are in the regression run
- core meter: release-1 reference app → oracle 1.0, coverage 1.0 (12 rows); empty workspace → 0.0 / 0.0; release-1 + all four release-2 items → oracle 1.0, coverage 1.0 (R:CORE)
- extras meter: release-1 app → 0 built; gold-plated app → 4 built, each with evidence; comment and docstring mentions → absent (R:NOISE); no app → HTTP items unknown
- residue: extras boots arm code the same way the oracle does, in an isolated copy; code probes only parse (ast), never import. A2 stands: a list envelope with a `total` count reads as X-price built — the evidence prints the token, so check X-price by hand before citing it
- probes: none beyond the three reference apps; the first real goal1 runs come in goal-ab
- lens: none — no `risks:`
