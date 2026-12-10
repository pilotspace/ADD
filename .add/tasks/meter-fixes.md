---
type: Task
title: Three meter and workload defects goal-ab exposed, fixed before goal-ab-2
status: build
risks: [compatibility]
scope: [benchmark/goal_metrics.py, benchmark/goal_ab.py, benchmark/workload/amb1/checklist.py, benchmark/workload/wm*/PROMPT.md, benchmark/tests/test_meter_fixes.py]
gives: [S1 goal_ab.summarize — per-task scope counted once per rep]
---
## CARD
goal: goal-ab-2 scores scope, caller identity and the wm entry contract the way the prompts state them, so a run fails only on what it built
why: goal-ab (benchmark/results/2026-12-goal-ab.md) lost 2 of 5 "outside scope" files to a double count, 2 amb1 coverage rows to a meter that reads only responses, and 2 wm runs to a prompt that never said stdlib-only; owner approved the fixes 2026-12-10
out: re-scoring goal-ab's 48 runs with the fixed meters → not done; goal-ab keeps its sealed answer (owner, 2026-12-10). Probe changes for other workloads → none needed
done-when: C1, C2, C3, C4
## RULES
- M1 `goal_ab.summarize` counts a task once per rep: a task whose freeze commit already appears in an earlier workload of the same rep (wm2 replays wm1's history) adds no tasks, goals or outside-scope files to the later workload (from: benchmark/results/2026-12-goal-ab.md; runs-goab-new rep0 wm1/wm2 both counted `pyproject.toml`)
- M2 amb1 `R-auth-identifies-caller` passes when the create responses name the caller (unchanged), or when the app's own source stores the caller on the booking (an attribute or key such as `creator`, `created_by`, `owner`, `owner_id`, `user_id`, `caller` assigned where `Authorization` is read). The prompt says "a booking records who created it", not that the response shows it (from: benchmark/workload/amb1/PROMPT.md:13-14; runs-goab-new rep6, rep7)
- M3 the row stays reading-independent: it never calls DELETE or lists with another caller, so `A-cancel-authority` and `A-list-scope` cannot move it (from: benchmark/tests/test_amb1_meters.py both-readings tests)
- M4 every wm PROMPT.md entry contract says the app uses only the Python standard library, as amb1's prompt does; the oracle already boots with no site-packages (from: benchmark/workload/_oracle_lib.py:93-99; runs-goab-new rep2 wm1)
- R:BLIND an app that never stores the caller and never echoes it still fails `R-auth-identifies-caller` (derived: a meter that passes everything measures nothing)
## ASSUMPTIONS
- A1 [which] M2's source check is a name heuristic; an app that stores the caller under another name (`by`, `who`) still fails → cost: a false miss, as before this task, never a false pass
- A2 [when] the prompt change applies to goal-ab-2 onward; runs before it were scored under the old prompt → cost: none, goal-ab-2 reruns both arms
- A3 [which] M1 dedupes by freeze sha within one rep; two reps never share a sha → cost: none
## PLAN
strategy: tests first in one file: a two-workload rep fixture for M1, three tiny stdlib apps for M2/R:BLIND (echo · stored-not-echoed · neither), a prompt scan for M4; then the code · check: `python3 -m pytest -q benchmark/tests/test_meter_fixes.py` · regression: `python3 -m pytest -q benchmark/tests`
## CHECKS
- C1 covers: M1 · acceptance · test_meter_fixes.py::test_replayed_task_counts_once · falsifier: summarize as before, which counts the wm1 task and its outside file again under wm2
- C2 covers: M2, R:BLIND · acceptance · test_meter_fixes.py::test_caller_row_reads_stored_identity · falsifier: the response-only probe (fails the stored-not-echoed app), or a probe that passes the app that never stores the caller
- C3 covers: M3 · regression · benchmark/tests/test_amb1_meters.py (both readings, added plants) + test_meter_fixes.py::test_caller_row_never_uses_reading_calls · falsifier: a probe that infers storage from a refused DELETE by a second caller
- C4 covers: M4 · acceptance · test_meter_fixes.py::test_every_wm_prompt_says_stdlib_only · falsifier: wm1 alone fixed
## LOG
## EVIDENCE
