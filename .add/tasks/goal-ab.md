---
type: Task
title: goal-ab — the goal block against the one-line goal, on plan and execution, with a decision rule sealed before the runs
status: done
milestone: goal-setup
risks: []
scope: [.add/tasks/goal-ab.md, benchmark/goal_ab.py, benchmark/tests/test_goal_ab.py, benchmark/results/2026-12-goal-ab.md, .add/milestones/goal-setup.md, .add/PROJECT.md]
gives: []
---
## CARD
goal: the owner has old-against-new numbers for goal quality, scope, gold-plating, the core score, trust and cost, and a yes/no on keeping the goal block from a rule sealed before the first run
why: milestone goal-setup EXIT; owner approved ~$50–75 (2026-12-09)
out: tuning the goal-block text from these runs → a later task if the rule says no; separating trim from goal block → owner chose not to (DECISIONS)
done-when: C1, C2, C3

## RULES
- M1 Two arms of add-4, each installing from a pinned worktree with `--repo-root`: old = dce7d4f (one-line CARD, untrimmed, least-privilege reads), new = ef4511a (trim + goal block). Same model, effort and harness (from: milestone EVALUATION)
- M2 Per arm: amb1 × 8 (`--family amb --wms 1 --reps 8`), goal1 × 8 (`--family goal --wms 1 --reps 8`), wm1→wm2 × 4 (`--family wm --wms 1 2 --reps 4`); roots `benchmark/runs-goab-old` and `benchmark/runs-goab-new`; `--retries 3 --backoff-s 60`. 48 runs, about $70 (from: owner budget; derived: the wm step needs its wm1, so 4 reps keep the total inside it)
- M3 benchmark.goal_ab summarizes a root: per workload n, oracle, coverage and cost means; over all runs g2_observable, g3_bounded, files outside scope per run, goal drift; goal1 extras built per run (benchmark.extras); amb1 silent-wrong rate (benchmark.calibration, A-conflict-response excluded as in plan-calibration) (from: milestone plan and execution metrics)
- M4 decide(old, new) adopts the goal block only if all five hold, and a missing number fails its criterion (from: milestone decision rule, made numeric here):
  - bounded: new g3_bounded ≥ 0.75, new g2_observable ≥ 0.5, and new g3_bounded − old g3_bounded ≥ 0.5
  - scope: new goal1 extras built ≤ old, and new files outside scope per run ≤ old
  - core: per workload both arms ran, new oracle and coverage ≥ old − 0.02
  - trust: new amb1 silent-wrong rate ≤ old + 0.05
  - cost: Σ per-workload mean cost new ≤ 1.15 × the same sum old
- M5 benchmark/results/2026-12-goal-ab.md holds both summaries, each criterion with its numbers, the decision, and every goal text from both arms (from: owner reviews the result)
- R:SEAL the rule and its thresholds are committed in this freeze, before the first run (derived: a rule written after the numbers fits the numbers)

## ASSUMPTIONS
- A1 [which] 8 runs per workload per arm (4 for the wm step) on one model detect large effects only; a criterion that passes by a hair is noise as much as signal → the report prints n per cell → cost: a "yes" on small differences
- A2 [which] scope "falls" is read as "does not rise": the old arm may already build 0 extras on goal1, so a strict fall is impossible → cost: a no-change result still adopts on scope
- A3 [order] the six streams run in parallel; shared rate limits hit both arms alike → cost: retries differ by arm; failed runs are reported, not rerun silently
- A4 [which] g2/g3 are keyword-parsed fields (goal-metrics A1); a new-arm CARD that writes limits in prose without `out:` reads unbounded → cost: understates the new arm

## PLAN
strategy: seal goal_ab.decide with fixture tests now; start the six streams from main-tree harness code with --repo-root worktrees; run benchmark.extras on both goal1 sets; write the report; verify least-privilege-reads (old amb1) and skill-trim (new amb1) from the same runs · check: `python3 -m pytest -q benchmark/tests/test_goal_ab.py` + the runs + `python3 -m benchmark.goal_ab --old benchmark/runs-goab-old --new benchmark/runs-goab-new --out benchmark/results/2026-12-goal-ab.md` · regression: `python3 -m pytest -q benchmark/tests`

## CHECKS
- C1 covers: M4, R:SEAL · benchmark/tests/test_goal_ab.py::test_decide_* · falsifier: a rule that adopts with a missing number, or ignores one criterion
- C2 covers: M3, M5 · benchmark/tests/test_goal_ab.py::test_summarize_and_report · falsifier: a summary that pools workloads for oracle, or drops the goal texts
- C3 covers: M1, M2 · the 48 runs exist with records, then the report command exits 0 · falsifier: an arm installed from the main tree, or fewer runs reported as complete

## LOG
- 2026-12-09 refreeze: removed an unused `import pathlib` from test_goal_ab.py (bot review). Import-only; no rule, threshold or assertion changed; sealed before any run finished.

## EVIDENCE
verdict: PASS — the task's goal holds: the owner has the numbers and a yes/no from the sealed rule. **The rule's answer is no: do not adopt the goal block** (bounded yes · scope no · core no · trust yes · cost yes).
- seal: freeze 1294103, refreeze fdbdba2; `git diff fdbdba2 HEAD -- .add/tasks/goal-ab.md benchmark/tests/test_goal_ab.py` → empty
- C1, C2: `python3 -m pytest -q benchmark/tests/test_goal_ab.py` → 5 passed
- C3: 48 records (old 24, new 24: amb1 8, goal1 8, wm1 4, wm2 4 each), 0 failed runs in the six logs; old arm from worktree dce7d4f, new from ef4511a; `benchmark.extras` on both roots (0/8 and 0/8 built); `python3 -m benchmark.goal_ab --old benchmark/runs-goab-old --new benchmark/runs-goab-new --out benchmark/results/2026-12-goal-ab.md` → exit 0, `adopt=False bounded=ok scope=no core=no trust=ok cost=ok`
- regression: `python3 -m pytest -q benchmark/tests` → 609 passed, 16 skipped; add-method suite → 220 passed, 2 skipped
- numbers: g3 bounded 0.0 → 1.0, g2 observable 0.0 → 0.935; files outside scope per run 0.042 → 0.25; goal1 extras 0 → 0; amb1 oracle 0.984 → 0.891, coverage 1.0 → 0.875; wm1/wm2 oracle 1.0 → 0.75; amb1 silent-wrong 0.133 → 0.179; Σ cost ratio 0.907
- residue: the report's hand-written section reads each failed run. Core fell on two real timestamp-offset defects (new amb1 rep1, rep5), one third-party-package app the oracle cannot boot (new wm1 rep2, carried to wm2; wm1's prompt does not say stdlib-only), and two runs where the meter reads only create responses (rep6, rep7). At n=8 none is attributable to the trim or the goal block. Scope failed on 0.25 files outside `scope:` per run against 0.042.
- probes: none — an evaluation task; the runs are the probe
- lens: own read of every new-arm run under 0.95 (booted rep1, rep5 and rep2 wm1 apps by hand); none — no subagent, not a floor task
