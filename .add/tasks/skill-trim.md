---
type: Task
title: Trim SKILL.md to ≤ 2,030 words and ≤ 186 lines, keeping every pinned behavior
status: done
risks: [compatibility]
scope: [.add/tasks/skill-trim.md, add-method/tests/test_skill_trim.py, add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/CHANGELOG.md, benchmark/results/2026-12-skill-trim.md, .add/PROJECT.md]
gives: []
---
## CARD
goal: SKILL.md at ≤ 2,030 words and ≤ 186 lines, with the same method · why: owner, 2026-12-09: "2,205 words and 200 lines are too long, we need optimize it". Every turn re-reads the skill, and 200 lines left no room for the next rule.

## RULES
- M1 SKILL.md has at most 2,100 whitespace-separated words (the `test_ste100` count, frontmatter included) and at most 192 lines, room for the goal block that lands with the trim (from: request; derived: the trim's floor of 2,026 / 186 plus the goal block's 70 words / 5 lines — owner, 2026-12-09: trim and goal block land together; see LOG)
- M2 `observes:` moves from Milestones prose into the template's PLAN block, as a slot a `risks:` task fills (from: benchmark/results/2026-12-add-cut-census.md call #2 — used in 3/21 runs as prose; a rule transfers when it names an artifact the model writes)
- M3 The second reader drops "Anything else: your own cold reread" as an unobservable step; a non-security task records its reread in `lens:` (from: cut census call #6)
- M4 On the 12 amb1 runs of goal-ab-2's new arm (trim + goal block + timestamp sentence), the method still runs: freeze and verify commits in ≥ 11/12 runs; mean `oracle_pass_rate` and `requirement_coverage` ≥ 0.95; mean falsifier rate ≥ 0.6 (8-rep baseline 0.64–0.85); `A-list-scope` ships `own_only` in ≥ 6/12 (from: derived: a shorter skill that drops a behavior is not an optimization)
- R:PIN Every existing add-method test stays green with no test edited: the 192 pinned phrases, STE (≤ 25 words a sentence, ≤ 6 a paragraph, no unapproved words), routing, parity, trees byte-identical (from: .add/PROJECT.md invariants; the closed tasks that sealed the pins)

## ASSUMPTIONS
- A1 [which] The targets are mine; the request names no number. Deeper cuts need pinned behavior retired or the trigger description cut → the owner chooses those in a later task
- A2 [which] The frontmatter `description` (about 140 words) stays whole: it is what triggers the skill in real use, and the benchmark cannot measure triggering
- A3 [experience] M4 measures on one workload (amb1), one model, 12 runs; a dropped behavior that amb1 does not exercise (Milestones, Learn, Explore) is guarded only by its pins
- A4 [when] The runs are goal-ab's new arm, so M4 measures trim and goal block together; a regression cannot be pinned on one of them (owner accepted, 2026-12-09)

## PLAN
strategy: Rewrite SKILL.md section by section for density in a worktree while the least-privilege-reads run uses the main tree. Keep every pinned phrase; move `observes:` into the template; compress Turns, Second reader, Refute, Verdict, Learn, Milestones and the constraints, which restate earlier rules. Run the suite, then 8 amb1 runs with `--skill-file`.
check: `cd add-method && python3 -m pytest -q tests/test_skill_trim.py` + the 8-run benchmark (calibration, planning contract metrics, record means)
regression: `cd add-method && python3 -m pytest -q` (every pin, STE, parity) and `python3 -m pytest -q benchmark/tests`
observes: none — a text change measured before merge; the next amb benchmark is the watch

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_skill_trim.py::test_skill_fits_the_budget · falsifier: a text at 2,150 words, or 195 lines
- C2 covers: M2 · acceptance · add-method/tests/test_skill_trim.py::test_observes_is_a_template_slot · falsifier: `observes:` kept as Milestones prose, or dropped
- C3 covers: M3 · acceptance · add-method/tests/test_skill_trim.py::test_second_reader_has_no_unobservable_step · falsifier: "your own cold reread" kept with no record
- C4 covers: R:PIN · regression · the full add-method suite with no test file changed · falsifier: a trim that drops a pinned phrase
- C5 covers: M4 · acceptance (behavior) · goal-ab-2's new arm on amb1: `python3 -m benchmark.pilot run-all --family amb --arms add-4 --wms 1 --reps 12 --runs-root benchmark/runs-goab2-new --repo-root <worktree at the goal-block build> --retries 3 --backoff-s 60`, then `benchmark.calibration`, `benchmark.planning` and the record means · falsifier: a shorter skill the model follows less

## LOG
- 2026-12-09 refreeze: three dense passes reached 2,026 words and 186 lines (from 2,205 and 200) with all 216 existing tests green, 192 pinned phrases included. Under 1,900 is not reachable without retiring pinned behavior (Quick's record fields, the acceptance-input rules, the closed-loop pins) or cutting the frontmatter `description`, which A2 keeps because it triggers the skill. M1, A1 and C1 move to the reached floor; M2–M4 and R:PIN are unchanged.
- 2026-12-09 refreeze (owner decisions, goal-setup milestone): trim and goal block land together and are measured together. M1 makes room for the goal block (2,026 → ≤ 2,100 words, 186 → ≤ 192 lines; the combined text is still 109 words and 9 lines under the 2,205 / 200 the owner called too long). C5 moves from its own stopped run (benchmark/runs-skill-trim, 1 partial run) to goal-ab's new arm. M2, M3 and R:PIN are unchanged.
- 2026-12-10 refreeze (owner approved goal-ab-2): attempt 1 on runs-goab-new was red (coverage 0.875, list own_only 2/8). C5 now reads goal-ab-2's new arm (runs-goab2-new, SKILL.md of a46dd04: trim + goal block + timestamp sentence), 12 runs, fixed meters. Counts scale with n and round up: 7/8 → 11/12, 4/8 → 6/12; the 0.95 and 0.6 means are unchanged
## EVIDENCE
attempt 1 (goal-ab new arm) — **not a verdict: C5 is red, the task goes back to Build.**
- seal: refreeze d6a4ae8; task file and `add-method/tests/test_skill_trim.py` unchanged since
- C1–C4: add-method suite 220 passed, 2 skipped (budget: SKILL.md 2,096 words, 191 lines ≤ 2,100 / 192)
- C5 on `benchmark/runs-goab-new` (8 amb1 runs, SKILL.md of ef4511a = trim + goal block):
  - freeze and verify commits 8/8 (≥ 7) — holds
  - oracle 0.891, coverage 0.875 (≥ 0.95) — **fails**
  - falsifier rate 0.774 (≥ 0.6) — holds
  - list scope `own_only` 2/8 (≥ 4) — **fails** (old arm, same least-privilege sentence: 4/8)
- reading: per A4, trim and goal block are measured together and the miss cannot be pinned on either. Two of the four amb1 misses are timestamp-offset defects, two are the caller-echo meter (benchmark/results/2026-12-goal-ab.md)
- next: owner decides — see the goal-setup milestone

attempt 2 (goal-ab-2 new arm) — **PASS**
- seal: `git diff aeb4c03 HEAD -- .add/tasks/skill-trim.md add-method/tests/test_skill_trim.py` → empty
- C1–C4: add-method suite 221 passed, 2 skipped (SKILL.md 2,100 words, 192 lines)
- C5 on `benchmark/runs-goab2-new` (12 amb1 runs, SKILL.md of a46dd04): freeze and verify commits 12/12 (≥ 11); oracle 0.99, coverage 1.0 (≥ 0.95); falsifier rate 0.871 (≥ 0.6); list scope `own_only` 8/12 (≥ 6) — all hold
- residue: the trim drops no pinned phrase (C4); `benchmark.planning` shows every run froze
- probes: none — behavior is measured by the runs
- lens: none — not a floor task; my reread is the attempt-1 cause table in benchmark/results/2026-12-goal-ab.md
- verdict commit: the attempt-2 PASS above landed inside af32176 (verify(goal-ab-2)); this commit names it so the release rule finds `verify(skill-trim)`
