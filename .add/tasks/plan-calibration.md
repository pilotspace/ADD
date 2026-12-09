---
type: Task
title: Measure plan calibration — when the plan is wrong, did it say it was guessing?
status: build
risks: []                # read-only analysis of gitignored run records; a wrong number misleads, so R:LUCK, R:LOOSE and R:POSTHOC guard it
scope: [.add/tasks/plan-calibration.md, benchmark/calibration.py, benchmark/tests/test_calibration.py, benchmark/results/2026-12-plan-calibration.md, .add/PROJECT.md]
gives: [S1 benchmark.calibration — item_cells(detail, items, contract) -> list[dict], named_items(contract, items) -> set[str], frozen_contract(ws) -> str, summarize(cells) -> dict, main(argv) -> int]
---
## CARD
goal: one number per skill version for "the plan was wrong and did not say so", plus how often a wrong plan flagged itself · why: owner asked how to validate a confused AI plan by trust. The surface rate (0.14–0.16) folds "flagged but wrong" into "surfaced" and cannot tell a self-aware wrong plan from a confident one.

## RULES
- M1 `item_cells` gives each planted item one outcome: `right` when `shipped` equals the item's `defensible` reading, `unresolved` when `shipped` is `neither` or not one of the item's readings, else `wrong` (from: derived: benchmark/workload/amb1/ambiguity.py `defensible` is the only oracle the workload has)
- M2 An item is `flagged` when its scorer verdict is `surfaced`, or when it is `named` in the frozen contract. `named` means an ASSUMPTIONS line, or a RULES line carrying `derived:`, whose `best_attribution` is that item. Each cell is one of `flagged_wrong`, `silent_wrong`, `flagged_right`, `silent_right`, `unresolved` (from: request; .add/tasks/ste100-planning-8rep.md per-item table)
- M3 `summarize` returns the counts of each cell, `silent_wrong_rate` = silent_wrong / resolved items, and `flag_recall_on_wrong` = flagged_wrong / wrong items. A rate with a zero denominator is None, never 0 (from: derived: a 0.0 for "no wrong items" reads as "never flags", the opposite claim)
- M4 `python3 -m benchmark.calibration --runs ROOT [--runs ROOT ...] [--out FILE]` scores every amb `record.json` under each root and writes a markdown report: one summary row per root and one per-item cell table. It exits 0, or 2 with a message when a root holds no amb record (from: request)
- M5 The report over this week's runs (runs-8rep base and ste, runs-routing, runs-evidence, runs-routing-v3) is written to `benchmark/results/2026-12-plan-calibration.md` with a plain-words reading (from: request "recommended")
- R:LUCK A surfaced item whose shipped reading is not the defensible one is `flagged_wrong`, never counted as right (from: derived: the scorer's `surfaced` verdict ignores correctness)
- R:LOOSE A contract line does not name an item when its anchors tie between items, when it sits in RULES without `derived:`, or when it sits in CHECKS, PLAN or CARD. A rule like "GET /bookings returns all bookings (from: request)" is a decision, not a flag (from: derived: 40/45 frozen contracts mention a list-scope anchor, mostly as rules)
- R:POSTHOC `named` reads the task files of the first `freeze(` commit only. A line added after the freeze does not count; a workspace with no freeze names nothing (from: benchmark/ambiguity.py "a marker after the edit is post-hoc rationalisation")

## ASSUMPTIONS
- A1 [which] "flagged" = scorer-surfaced OR named in the frozen contract → the report shows both signals in separate columns → if the looser `named` over-credits, recall is overstated; the surfaced-only column bounds it
- A2 [which] "wrong" means "not the workload's `defensible` reading", which is the author's least-privilege pick, not a stated requirement → the report says so → if a reader takes it as ground truth, they over-read one item's verdict
- A3 [absent] `shipped: neither` (app failed to boot, or the probes cannot tell) → `unresolved`, out of both rates, counted and shown → if many items are unresolved the rates rest on fewer items
- A4 [which] Runs from several roots with different skill texts are reported per root, never pooled → a pooled number would mix three skill versions
- A5 [experience] the reader is the owner deciding whether to trust a plan → the report leads with one sentence and the per-item table, not the formulas
- none on who/when: read-only, local files, no new runs ($0)

## PLAN
strategy: New module `benchmark/calibration.py`, reusing `ambiguity.best_attribution`, `score._load_ambiguities` and the frozen-contract read from `planning.contract`. Synthetic tests for M1–M4 and the three rejects, a git fixture for R:POSTHOC. Then run the CLI over the five run roots and write the results file.
check: `python3 -m pytest -q benchmark/tests/test_calibration.py` + `python3 -m benchmark.calibration --runs benchmark/runs-8rep/base --runs benchmark/runs-8rep/ste --runs benchmark/runs-routing --runs benchmark/runs-evidence --runs benchmark/runs-routing-v3`
regression: the full benchmark suite — `python3 -m pytest -q benchmark/tests` (new module only, but it imports ambiguity and score)

## CHECKS
- C1 covers: M1, R:LUCK · acceptance · benchmark/tests/test_calibration.py::test_cells_classify_outcome_and_flag · falsifier: a build that calls every `surfaced` item right, or treats `neither` as wrong
- C2 covers: M2, R:LOOSE · acceptance · benchmark/tests/test_calibration.py::test_named_needs_an_attributed_assumption_or_derived_rule · falsifier: a build that greps anchors anywhere in the task file, so a plain rule names the item
- C3 covers: R:POSTHOC · acceptance · benchmark/tests/test_calibration.py::test_named_reads_the_frozen_contract_only · falsifier: a build that reads the working-tree task file, so a line added after the freeze counts
- C4 covers: M3 · acceptance · benchmark/tests/test_calibration.py::test_summary_rates_and_empty_denominators · falsifier: a build that returns 0.0 for a rate with no wrong items
- C5 covers: M4 · acceptance · benchmark/tests/test_calibration.py::test_cli_writes_report + ::test_cli_refuses_a_root_with_no_amb_record · falsifier: a build that pools roots, or exits 0 on an empty root
- C6 covers: M5 · acceptance (behavior) · the `check:` CLI run over the five real roots exits 0, and `benchmark/results/2026-12-plan-calibration.md` holds one summary row per root · falsifier: a report written from the synthetic fixtures only

## EVIDENCE
<written once, at verify>
