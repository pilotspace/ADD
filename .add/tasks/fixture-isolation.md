---
type: Task
title: Each acceptance check makes its own data, so a later rule never breaks an earlier check's fixture
status: done
risks: []
scope: [add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/tests/test_fixture_isolation.py, add-method/CHANGELOG.md, benchmark/fixture_churn.py, benchmark/tests/test_fixture_churn.py, .add/tasks/fixture-isolation.md, .add/PROJECT.md]
gives: []
---
## CARD
goal: on wm2, plans stop refreezing to repair their own colliding test fixtures
why: in goal-ab-2 wm2 cost +14% (2.265 vs 1.994 $/run); 4 of 6 new-arm wm2 runs refroze to fix fixture collisions or test isolation, and Build turns rose 50 → 76
out: other workloads' cost; a cost cap; refreezes for any reason other than fixtures; changing the goal block or the timestamp sentence
done-when: C1, C2, C3 green; C3's bars below

## RULES
- M1 SKILL.md's acceptance-check bullet says each check creates its own data, so a later rule cannot break an earlier check's fixture (derived: goal-ab-2 wm2 refreeze subjects — "fixture collided with the new no-overlap rule", "test-isolation bugs", "isolate each test")
- M2 `benchmark.fixture_churn` reports, per wm2 run, the refreezes made in the wm2 step only (commits absent from the same rep's wm1 workspace), split into fixture-related and other; and the run's turns, test-suite runs and cost (derived: the meter must not count wm1 history that wm2 carries)
- M3 measured on wm1→wm2 × 6 at the build commit (`benchmark/runs-fixture`), against `benchmark/runs-goab2-new` wm2 by the same meter: wm2 runs with ≥ 1 fixture refreeze ≤ 1 of 6 (derived: by hand at freeze, runs-goab2-new wm2 has 4 of 6 such runs — rep0, rep2, rep3, rep5; the meter recounts both roots at verify, and if it reads the baseline differently the bar stays 1 of 6)
- R:OVERREACH wm1 and wm2 oracle and coverage ≥ 0.95 in every run; freeze and verify commits in 6/6 wm2 runs (from: goal-ab-2 guards)
- R:GROW SKILL.md stays ≤ 2,100 words and ≤ 192 lines; the three trees stay identical; every pinned phrase holds (from: PROJECT.md invariants)

## ASSUMPTIONS
- A1 [which] the regex that marks a refreeze "fixture-related" (fixture · isolat · collid/collision · clash · stale · test data · overlap) reads commit subjects written by the model → cost if wrong: a fixture repair with other words is missed, or an overlap rule change is counted; C2's per-run subjects are printed so a human can recount
- A2 [when] cost is reported, not barred: wm2 cost sd ≈ $0.49 at n = 6, so a real 10% drop cannot be told from noise → cost if wrong: a PASS here says nothing firm about price; it says the named failure moved
- A3 [which] the baseline is runs-goab2-new wm2 (same harness, model and SKILL.md minus this sentence), not a fresh control run → cost if wrong: day-to-day drift in the model is read as the sentence's effect
- A4 [which] the sentence may push plans toward per-test servers and data files, adding setup code → cost if wrong: fewer refreezes but no fewer turns; C3 reports turns and test runs to show it

## PLAN
strategy: one sentence in the acceptance bullet, paid for with unpinned words; a meter over wm2-only commits; 6 wm1→wm2 reps on the worktree build · check: add-method/tests/test_fixture_isolation.py, benchmark/tests/test_fixture_churn.py · regression: both full suites
observes: none — a benchmark-only text change; the next A/B on wm reads `fixture_churn` again

## CHECKS
- C1 covers: M1, R:GROW · acceptance · add-method/tests/test_fixture_isolation.py + the full add-method suite · falsifier: a sentence that says checks share one fixture, or a cut that breaks a pinned phrase or the budget
- C2 covers: M2 · acceptance · benchmark/tests/test_fixture_churn.py · falsifier: a meter that counts wm1's refreezes again in wm2, or files an "overlap fixture" refreeze under other
- C3 covers: M3, R:OVERREACH · benchmark · `python3 -m benchmark.pilot run-all --family wm --wms 1 2 --arms add-4 --reps 6 --runs-root benchmark/runs-fixture --repo-root <worktree> --retries 3 --backoff-s 60`, then `python3 -m benchmark.fixture_churn --runs` on both roots and the record means · falsifier: a sentence plans ignore (fixture refreezes stay ≥ 2/6)

## LOG
- 2026-12-10 Direction. Not a floor task (no risks); second reader = my own cold reread of request + task file. It moved two things: the cost bar became a report (A2, n = 6 cannot see 10%), and A4 was added (isolation may add setup turns).

## EVIDENCE
verdict: PASS
freeze: 722dd62 · head: 80fa4b3 · seal diff (task file + both check files): empty
C1: `cd add-method && python3 -m pytest -q` → 223 passed, 2 skipped (exit 0); the 3 skill trees identical; SKILL.md 2,100 words, 192 lines
C2: `python3 -m pytest -q benchmark/tests` → 637 passed, 16 skipped (exit 0)
C3: `python3 -m benchmark.pilot run-all --family wm --wms 1 2 --arms add-4 --reps 6 --runs-root benchmark/runs-fixture --repo-root <wt at 80fa4b3>` → 12 records, failed=0
- M3: `python3 -m benchmark.fixture_churn --runs benchmark/runs-fixture` → runs_with_fixture_refreeze=1/6 (bar ≤ 1/6; baseline runs-goab2-new 4/6, 5 refreezes). The one: rep2 "fix overlapping fixture in cancel-window boundary test". other_refreezes=0.
- R:OVERREACH: oracle 1.0 and coverage 1.0 in all 12 records (bar ≥ 0.95); freeze( and verify( commits in 6/6 wm2 workspaces.
- Reported, not barred (A2, A4) — wm2 means, baseline → this run: turns 119.2 → 93.7 · test runs 8.2 → 5.5 · cost $2.265 → $1.785 (−21%). Old text (runs-goab2-old): $1.994, 100.5 turns. wm1 cost $1.144 → $1.125. n=6, sd ≈ $0.49: the cost drop is consistent with the mechanism but not proven by itself.
consumers: none — no `gives:` surface; SKILL.md text only.
residue: security none (prose + offline meter reading local git logs) · concurrency none · architecture none. The 13 cut words removed no pinned phrase (suite green) and no rule.
probes: none — the run itself is the probe; A3 noted: baseline is an earlier run, not a same-day control.
lens: own cold reread at Direction (made the cost bar a report; added A4). No persona fit beyond that.
