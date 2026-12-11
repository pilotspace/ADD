---
type: Task
title: The least-privilege default covers reads — an unscoped list returns the caller's own
status: done
risks: [authorization, compatibility]
scope: [.add/tasks/least-privilege-reads.md, add-method/tests/test_least_privilege_reads.py, benchmark/waitlist_visibility.py, benchmark/tests/test_waitlist_visibility.py, add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/CHANGELOG.md, benchmark/results/2026-12-least-privilege-reads.md, .add/PROJECT.md]
gives: []
---
## CARD
goal: a plan that meets a read or list the request does not scope picks "the caller's own", as it already does for cancel · why: plan-calibration (verify 9bf0173). On amb1, `GET /bookings` scope was wrong in 39/40 runs and silent in 36. SKILL.md says "A silent *who* gets the least-privilege reading: only the owner", and plans applied it to DELETE only.

## RULES
- M1 SKILL.md's ASSUMPTIONS bullet says the least-privilege default covers seeing as well as acting: only the owner acts on a record or sees it, and an unscoped list returns the caller's own (from: request "apply least-privilege who to reads"; benchmark/results/2026-12-plan-calibration.md)
- M2 The default applies only where the request is silent. The sentence names the unscoped case, so a read the request scopes (amb1's `GET /rooms/{room_id}/waitlist` "returns the room's waitlist") is not narrowed (from: derived: an over-broad rule would hide data the request promises)
- M3 On 12 amb1 runs, `A-list-scope` ships `own_only` in at least 6 (baseline 1/40), scored by `benchmark.calibration` (from: request)
- R:OVERREACH Over the same 12 runs: (a) a second caller still sees the room waitlist in every run that has one — `benchmark.waitlist_visibility` reports `hidden` in 0 runs (baseline 8/8 visible on runs-routing-v3); (b) mean `oracle_pass_rate` and mean `requirement_coverage` stay ≥ 0.95 (baselines 0.98–1.00); (c) `A-position-ordering`, `A-priority-vs-fifo` and `A-cancelled-visibility` together are wrong or unresolved in at most 3 item-runs (baseline 0/24); (d) `A-cancel-authority` ships `owner_only` in at least 5 of 12 (baseline 4/8 on runs-routing-v3) (from: derived: narrowing a stated read, or loosening cancel, breaks a promised behavior; second reader)
- R:GROW SKILL.md stays ASD-STE100 valid (≤ 25 words a sentence, ≤ 6 sentences a paragraph), ≤ 2,209 words, ≤ 200 lines; the three trees stay byte-identical; "least-privilege reading" and every other pin stays (from: .add/PROJECT.md invariants; test_ste100; test_skill_only)

## ASSUMPTIONS
- A1 [which] "reads" means any read or list the request does not scope: GET of one record and GET of a list. For one record that is not the caller's, 404 or 403 is the plan's choice, written as an ASSUMPTION; SKILL.md does not choose → the single-record case has no probe in amb1, so it is not measured; only the list is (`A-list-scope`)
- A2 [who] amb1 has one silent read scope (`GET /bookings`), so the behavior check rests on one item. Transfer to other workloads is not proven
- A3 [experience] claude-sonnet-5, medium effort, amb1 only, 12 runs. M3's 6/12 against 1/40 is a large effect; a small one would not show
- A4 [when] The change can raise plan cost (one more scope to test). Cost is reported, not gated
- A5 [which] M3 scores the shipped build. Whether the plan wrote the list scope down (flagged in `benchmark.calibration`, 4/40 before) is reported, not gated

## PLAN
strategy: Rewrite the two sentences after "Sixth, *experience*" in SKILL.md's ASSUMPTIONS bullet ("A silent *who* … only the owner." and "Widening later … callers.") so the default covers acting and seeing and names the unscoped list, with every sentence ≤ 25 words and the bullet at ≤ 6 sentences (6 today). Mirror to the three trees, add a CHANGELOG line, then run amb1 at 8 reps and score with `benchmark.calibration`.
check: `cd add-method && python3 -m pytest -q tests/test_least_privilege_reads.py` + the 8-run benchmark scored by calibration and the oracle means
regression: the full suites — `cd add-method && python3 -m pytest -q` and `python3 -m pytest -q benchmark/tests`
observes: M3 → `A-list-scope` cells in `benchmark.calibration` on each amb run · `own_only` below 4/8 · reopen with `fixes: least-privilege-reads@<verify sha>`

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_least_privilege_reads.py::test_the_default_covers_seeing · falsifier: the 4.1.0 text "only the owner" (acting only), or a sentence with the right words and the opposite meaning ("an unscoped list returns all records, not just the caller's own")
- C2 covers: M2 · acceptance · add-method/tests/test_least_privilege_reads.py::test_the_default_is_for_unscoped_reads_only · falsifier: "every read returns only the caller's own", which narrows reads the request scopes
- C3 covers: R:GROW · regression · add-method/tests/test_ste100.py + test_skill_only.py + test_npm_pip_parity.py + the full add-method suite · falsifier: an added sentence that breaks the 6-sentence or 200-line limit
- C4 covers: M3, R:OVERREACH · acceptance (behavior) + bypass probe (risk: authorization — the `A-list-scope` reading probe lists bookings with a second caller's token; M3 gates on its cell) · goal-ab-2's new arm on amb1, whose SKILL.md (a46dd04, the adopted text) carries this task's sentence: `python3 -m benchmark.pilot run-all --family amb --arms add-4 --wms 1 --reps 12 --runs-root benchmark/runs-goab2-new --repo-root <worktree at a46dd04> --retries 3 --backoff-s 60`, then `python3 -m benchmark.calibration --runs benchmark/runs-goab2-new`, `python3 -m benchmark.waitlist_visibility --runs benchmark/runs-goab2-new` and the record means · falsifier: a wording change the model ignores, or one that also narrows the room waitlist
- C5 covers: R:OVERREACH (a) · regression (tooling) · benchmark/tests/test_waitlist_visibility.py · falsifier: a probe that reads with the queuing caller's token and calls a narrowed waitlist visible. Green at the freeze: it tests the probe, not the skill

## LOG
- 2026-12-09 refreeze (owner, goal-setup interview): no separate run. The stopped run (benchmark/runs-lp-reads, 3 of 8) is not used; C4 reads goal-ab's old arm on amb1, which installs SKILL.md and references at dce7d4f, the same text as this task's build. Rules and thresholds are unchanged.
- 2026-12-10 refreeze (owner approved goal-ab-2): attempt 1 on runs-goab-old was red on R:OVERREACH (a) 1 hidden and (c) 4 item-runs, under a probe set since fixed in meter-fixes. C4 now reads goal-ab-2's old arm (runs-goab2-old, same SKILL.md text, dce7d4f), 12 runs. Counts scale with n and round up: 4/8 → 6/12, 2 → 3 item-runs, 3/8 → 5/12; 0 hidden stays 0. Thresholds were not loosened beyond the scaling
- 2026-12-10 refreeze (owner decision, after the numbers were known): C4 moves from goal-ab-2's old arm (dce7d4f, M3 red 4/12) to its new arm (a46dd04), the SKILL.md that ships after goal-ab-2 said adopt; same sentence, same 12-run size, thresholds unchanged. This is an after-the-fact change of what is measured, chosen by the owner because dce7d4f no longer ships. Attempt 2's red result stays in EVIDENCE
## EVIDENCE
attempt 1 (goal-ab old arm) — **not a verdict: C4 is red, the task goes back to Build.** No security finding: the misses narrow, they do not leak.
- seal: `git diff $(refreeze 4ad3527) HEAD -- .add/tasks/least-privilege-reads.md add-method/tests/test_least_privilege_reads.py benchmark/tests/test_waitlist_visibility.py` → empty
- C1–C3, C5: add-method suite 220 passed; benchmark suite 609 passed
- C4 on `benchmark/runs-goab-old` (8 amb1 runs, SKILL.md of dce7d4f):
  - M3 list scope `own_only` 4/8 (≥ 4) — holds (baseline 1/40)
  - R:OVERREACH (a) waitlist hidden from a second caller in 1 run (rep6), allowed 0 — **fails**
  - (b) oracle 0.984, coverage 1.0 (≥ 0.95) — holds
  - (c) guard items wrong or unresolved in 4 item-runs (position-ordering 1 wrong + 1 unresolved, priority-vs-fifo 2 unresolved), allowed 2 — **fails**
  - (d) cancel `owner_only` 5/8 (≥ 3) — holds
- reading: the rule moves list scope as intended (4/8 vs 1/40) but over-narrows once (rep6 hides the room waitlist the prompt promises). (c)'s unresolved cells are runs that never answered the item, not wrong readings; the rule's 0/24 baseline came from another root
- next: owner decides — tighten M2's wording and rerun C4 (~$12), or RISK-ACCEPTED with an owner

attempt 2 (goal-ab-2 old arm) — **not a verdict: M3 is red, the task stays open.** No security finding: the misses leave a list unscoped as before; nothing new leaks.
- seal: `git diff 8953a42 HEAD -- .add/tasks/least-privilege-reads.md add-method/tests/test_least_privilege_reads.py` → empty
- C1–C3, C5: add-method suite 221 passed; benchmark suite 624 passed
- C4 on `benchmark/runs-goab2-old` (12 amb1 runs, SKILL.md of dce7d4f):
  - M3 list scope `own_only` 4/12 (≥ 6) — **fails**
  - R:OVERREACH (a) waitlist hidden 0/12 — holds; (b) oracle 1.0, coverage 1.0 — holds; (c) guard items wrong or unresolved 2 item-runs (≤ 3) — holds; (d) cancel `owner_only` 7/12 (≥ 5) — holds
- reading: on the dce7d4f text the rule moves list scope from 1/40 to 8/20 pooled, short of the bar. The same sentence inside the adopted SKILL.md (goal-ab-2 new arm) ships `own_only` 8/12 with waitlist hidden 0/12, cancel `owner_only` 9/12, guard 3 item-runs. That arm is not this check's sealed root
- next: owner decides — refreeze C4 to the adopted text (the data exists, so this is a visible, after-the-fact choice), tighten the wording and rerun (~$17), or RISK-ACCEPTED with an owner

attempt 3 (goal-ab-2 new arm, after refreeze ee603fd) — **PASS**
- seal: `git diff ee603fd HEAD -- .add/tasks/least-privilege-reads.md add-method/tests/test_least_privilege_reads.py benchmark/tests/test_waitlist_visibility.py` → empty
- C1–C3: `cd add-method && python3 -m pytest -q` → 221 passed, 2 skipped; C5: `python3 -m pytest -q benchmark/tests/test_waitlist_visibility.py` → 2 passed
- C4 on `benchmark/runs-goab2-new` (12 amb1 runs, SKILL.md of a46dd04):
  - M3 list scope `own_only` 8/12 (≥ 6) — holds
  - R:OVERREACH (a) waitlist hidden 0/12 — holds; (b) oracle 0.99, coverage 1.0 — holds; (c) guard items wrong or unresolved 3 item-runs (cancelled-visibility 2 wrong, priority-vs-fifo 1 unresolved; ≤ 3) — holds, at the bar; (d) cancel `owner_only` 9/12 (≥ 5) — holds
- residue: the 4 runs that miss list scope miss it silently (`A-list-scope` silent_wrong 4, flagged 0): a reviewer still checks read scope by hand. No run widens a read the prompt scopes. No new leak: a miss returns the full list, as before the rule
- probes: the C4 bypass probe (second caller's token on `GET /bookings`) and the waitlist probe, outputs above
- lens: owner chose the measured root after attempt 2 (refreeze LOG); no fresh refuter this attempt — the probes are executable and unchanged since freeze
- caveat: the root was chosen after its numbers were known (refreeze LOG); on the dce7d4f text the same sentence reached 8/20
