---
type: Task
title: goal-ab-2 — old against new on fixed meters, n=12, a bootstrap rule sealed before the runs
status: build
risks: []
scope: [benchmark/goal_ab2.py, benchmark/goal_ab.py, benchmark/tests/test_goal_ab2.py, benchmark/results/2026-12-goal-ab-2.md, .add/tasks/least-privilege-reads.md, .add/tasks/skill-trim.md, .add/milestones/goal-setup.md, .add/PROJECT.md, add-method/CHANGELOG.md]
gives: [S1 goal_ab.summarize — adds per-run lists `outside_runs`, `extras_runs`]
---
## CARD
goal: the owner has a yes/no on keeping trim + goal block + timestamp sentence, from 72 runs on fixed meters and a rule that one broken run cannot flip
why: goal-ab said no on meter, workload and timestamp defects (benchmark/results/2026-12-goal-ab.md); owner approved the fixes and ~$95 for this rerun, 2026-12-10
out: separating trim, goal block and timestamp sentence → owner chose to measure them together; re-scoring goal-ab's runs → not done (meter-fixes out:); acting on the answer (revert or adopt) → the step after this task, per the CHANGELOG note
done-when: C1, C2, C3, C4
## RULES
- M1 Two arms of add-4, each installing from a pinned worktree with `--repo-root`: old = dce7d4f, new = a46dd04 (trim + goal block + timestamp sentence). Harness, workloads and meters from the main tree at or after 36c8e93 (meter-fixes) for both arms. Same model, effort, retries (from: owner 2026-12-10)
- M2 Per arm: amb1 × 12, goal1 × 12, wm1→wm2 × 6; roots `benchmark/runs-goab2-old`, `benchmark/runs-goab2-new`; `--retries 3 --backoff-s 60`. 72 runs, about $95 (from: owner budget)
- M3 `goal_ab2.collect(root)` gives goal_ab.summarize's numbers plus per-run lists: per workload a clean flag (oracle ≥ 0.95 and coverage ≥ 0.95, a missing number is not clean) and cost; over all runs a flag for any file outside `scope:`; goal1 a flag for any extra built; amb1 a silent-wrong rate per run (A-conflict-response excluded, runs with nothing resolved skipped) (from: derived: the bootstrap resamples runs)
- M4 `goal_ab2.decide(old, new)` adopts only if all five hold; a missing number fails its criterion. Δ = new − old; its 90% interval is a percentile bootstrap, 10,000 resamples per arm independently, seed 20261210; m(n) = 3/n with n the smaller arm's run count; bounds round to 3 decimals and compare inclusively (from: owner chose "n=12 + bootstrap"; derived: with this seed, m lets one broken run against a clean arm pass and two fail at n = 6, 12 and 36 — simulated before this freeze; a first draft, max(0.25, 2/n), failed one broken run at n = 6):
  - bounded: new g3_bounded ≥ 0.75, new g2_observable ≥ 0.5, new g3 − old g3 ≥ 0.5 (point values, as goal-ab)
  - scope: upper bound of Δ share of runs with a file outside scope ≤ m(all runs); upper bound of Δ share of goal1 runs with an extra built ≤ m(goal1 runs)
  - core: for every workload both arms ran, lower bound of Δ clean share ≥ −m(n of that workload); the same workload set in both arms
  - trust: upper bound of Δ amb1 per-run silent-wrong rate ≤ 0.10
  - cost: Σ per-workload mean cost new ≤ 1.15 × old (point)
- M5 benchmark/results/2026-12-goal-ab-2.md holds each criterion with its interval and margin, the decision, per-workload means and clean shares, and every goal text from both arms (from: owner reviews the result)
- R:SEAL the rule, margins and seed are committed in this freeze, before the first run (derived: a rule written after the numbers fits the numbers)
## ASSUMPTIONS
- A1 [which] "clean" at 0.95 turns a near-miss (0.909, one checklist row) into a broken run; the margin still lets one pass → cost: a new arm with two one-row misses fails core
- A2 [which] wm2 continues its own rep's wm1, so a wm1 crash usually breaks wm2 too; the two are scored as separate workloads → cost: one dependency mistake can cost two runs, each judged with n=6, m = 0.5
- A3 [when] the old arm now meets the stdlib-only wm prompt and the stored-caller probe too, so its numbers can move from goal-ab's → cost: none for the decision, both arms share the harness
- A4 [experience] one model, medium effort; a different model may read the goal block differently → cost: the answer holds for this model only
## PLAN
strategy: seal decide() with scenario tests (the simulation cases), stub collect/decide; refreeze least-privilege-reads (C4 → runs-goab2-old, thresholds scaled to 12) and skill-trim (C5 → runs-goab2-new, scaled); build goal_ab2; start six streams; then report, verdicts, CHANGELOG · check: `python3 -m pytest -q benchmark/tests/test_goal_ab2.py` + the runs + `python3 -m benchmark.goal_ab2 --old benchmark/runs-goab2-old --new benchmark/runs-goab2-new --out benchmark/results/2026-12-goal-ab-2.md` · regression: `python3 -m pytest -q benchmark/tests`
## CHECKS
- C1 covers: M4, R:SEAL · test_goal_ab2.py::test_decide_* · falsifier: a mean-score rule (passes a new arm that loses 0.1 on every run), a rule that fails on one broken run or passes two, or one that adopts with a missing number
- C2 covers: M3, S1 · test_goal_ab2.py::test_collect_per_run_lists · falsifier: per-run flags pooled across workloads, or a replayed wm1 task counted in wm2
- C3 covers: M5 · test_goal_ab2.py::test_report_names_every_criterion · falsifier: a report without intervals or without the goal texts
- C4 covers: M1, M2 · the 72 records exist, the six logs show no failed run left unretried, then the report command exits 0 · falsifier: an arm installed from the main tree, or fewer runs reported as complete
## LOG
## EVIDENCE
