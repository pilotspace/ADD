# Risk → second-evidence map in SKILL.md — 8 amb1 runs

Task: `.add/tasks/evidence-inline.md` (freeze `3d98ff3`). Date: 2026-12-07.

**Bottom line: with the map in SKILL.md, 6 of 8 risk-declaring tasks named a second evidence kind,
against 0 of 9 under the shipped skill. That passes the ≥ 50% threshold (C5).**

## Setup

- Workload `amb1`, arm `add-4`, `claude-sonnet-5` at medium effort, 8 reps, `--retries 3`, in
  `benchmark/runs-evidence`. All 8 runs completed. Cost $11.89 ($1.49 mean per run; the
  baseline was $1.48).
- Measure: `cut_census.second_evidence_kind` over each run's `.add/tasks/*.md`. The census row is
  `risk-second-kind`.

## Results

| run set | risk tasks naming a second kind |
|---|---|
| `runs-8rep` base (4.1.0 skill) | 2/10 |
| `runs-8rep` ste (shipped skill) | 0/9 |
| `runs-routing` (before the map) | 0/9 |
| `runs-evidence` (this task) | **6/8** |

The kinds that counted: stress probe (reps 0, 2, 4, 6), bypass probe (reps 1, 2, 4), data
round-trip probe (rep 6), and `acceptance+concurrency-risk` (rep 7). The rep 7 slot names the risk,
not a mode. The detector counts it because "concurrency" and "risk" are not same-kind words.
Without it the rate is 5/8 (62.5%), which still passes. Reps 3 and 5 named no second kind and
gave no one-kind ASSUMPTION.

`evidence.md` was read in 1/8 runs (2/21 before). The map in SKILL.md now does the work.
