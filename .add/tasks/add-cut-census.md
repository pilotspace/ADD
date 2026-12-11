---
type: Task
title: which ADD controls does the model actually use — a census, and a ranked cut list
status: done
kind: explore
risks: [method-drift]
scope: [.add/tasks/add-cut-census.md, benchmark/cut_census.py, benchmark/tests/test_cut_census.py, benchmark/results/2026-12-add-cut-census.md, .add/milestones/bench-harness-and-cut.md]
gives: []
---
## CARD
goal: name each SKILL.md control the model does not use, or uses at a cost it does not repay, so the owner can cut or fix it · why: owner request 2026-12-07 "define what we can cut off unused in ADD"; SKILL.md § Learn: a control whose yield stays at zero is cut or fixed

## QUESTIONS
- Q1 For each SKILL.md control, in what share of benchmark runs does the model produce its artifact (amb1 runs: runs-8rep, runs-ste100)? → feeds: cut / keep
- Q2 For each control, in what share of this repo's own closed tasks (.add/tasks, maintainer dogfooding) does it appear? → feeds: cut / keep — a control unused by the agent but used by the maintainer is not dead
- Q3 What do the optional reads cost (references/*.md, personas, personas-index): carried tokens per run? → feeds: cut / move
- Q4 Which zero-use controls are zero because the workload cannot exercise them (milestones, Explore, escaped defects on a one-task greenfield run)? → feeds: keep with a reason, not cut

## METHOD
- benchmark/cut_census.py, stdlib, reads transcripts, workspaces and a bundle; a hermetic test pins each detector on a synthetic run
- a control is "used" only when its artifact exists (a field filled, a line written, a file read, a commit made), never from prose mentioning it
- call: KEEP (used ≥ 50% where exercisable, or load-bearing per a sealed guard) · FIX (exercised but rarely produced: < 50%) · CUT (0% in both sources, and the workload can exercise it) · UNTESTED (the workload cannot exercise it)

## BUDGET
≤ 1 script + 1 test · no live runs beyond ste100-planning-8rep · the call is advice: cutting is a later owner-approved Task per item

## FINDINGS
- Q1 21 runs. Used ≥ 90%: risks/scope/gives, R: and derived: rules, the ASSUMPTIONS dim sweep, PLAN regression:, stubs (18/21), red before the seal, the freeze/verify commits, the seal diff, EVIDENCE verdict/consumers/residue/probes/lens, orient, the PROJECT CARD update. Rarely produced although exercised: observes: 3/21, a falsifier on every check 12/21, a second reader with an artifact 8/21 · confidence: medium (one workload) · evidence: `python3 -m benchmark.cut_census --runs benchmark/runs-8rep benchmark/runs-ste100 --bundle .` → benchmark/results/2026-12-add-cut-census.md
- Q2 The bundle (22 closed tasks) mirrors the runs. The maintainer uses Explore (3 tasks), Learn deltas (4 in .add/specs/method.md) and refreeze (4); observes: appears in 4/22 · confidence: high · evidence: same command; `grep -c '^- 20' .add/specs/*.md`
- Q3 personas-index/use-when.md (6,974 words) was read in 11/21 runs although all 21 workspaces had 9 starter personas at baseline: 78k carried tokens per run, 2.2% of cache reads on average, 17.3% max. references/format.md 7/21, 31k; evidence.md 2/21; personas.md and explore.md 0/21 · confidence: high · evidence: census carried-token column; `git ls-tree` of each workspace's baseline
- Q4 Untested by amb1: Explore and explore.md, fixes:, Learn deltas, multi-task milestones. Keep them with that reason · confidence: high · evidence: the workload is one greenfield task (benchmark/workload/amb1/PROMPT.md)
- cut list (advice; each item a later owner-approved Task): FIX persona routing (grep covers-risks:, read the index only with no personas) · CUT observes: (or move it into the template) · FIX evidence.md (inline the per-risk evidence paragraph, shrink the file) · CUT references/personas.md (merge into the routing fix) · FIX falsifier as a mandatory template slot · FIX the second reader (an observable artifact, or drop the cold-reread step)

## EVIDENCE
freeze: 8f911ba · head: this verify commit
seal: git diff 8f911ba HEAD -- .add/tasks/add-cut-census.md → empty before this commit
tool check: `python3 -m pytest -q benchmark/tests/test_cut_census.py` → 2 passed (detectors fire on artifacts, not prose; carried tokens exact on a synthetic run)
claims checked against data: 9 personas at baseline in 21/21 workspaces (git ls-tree); the "index only with no personas" rule quoted from SKILL.md § Personas; the falsifier gain quoted from .add/specs/method.md Deltas
budget: 1 script + 1 test, no extra live runs
lens: method-steward (zero-yield controls are cut or fixed, SKILL.md § Learn) · second reader: own cold reread
verdict: PASS — every question is answered with evidence; the cut calls are advice, scoped to one workload, and say so
