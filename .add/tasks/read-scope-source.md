---
type: Task
title: An unscoped list is a silence, never "from: request"
status: dropped
risks: [authorization]
scope: [add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/tests/test_read_scope_source.py, add-method/CHANGELOG.md, benchmark/list_scope_source.py, benchmark/tests/test_list_scope_source.py, .add/tasks/read-scope-source.md, .add/PROJECT.md]
gives: [S1 `python3 -m benchmark.list_scope_source --runs <root>`: one line per amb1 run, `flagged` | `claimed-all` | `claimed-own` | `none` | `missing`, and a summary]
---
## CARD
goal: a plan never presents an unscoped list as a stated requirement · why: in goal-ab-2's adopted arm 2/12 amb1 plans wrote "GET /bookings lists all bookings (from: request)" and shipped every caller's bookings with no assumption for a reviewer to catch
out: the calibration meter's anchors (they miss "`GET /bookings`…caller's own"; changing them rewrites every past number, so a later task) · 404 vs 403 for another caller's record · runs on other workloads
done-when: C1, C2, C3, C4

## RULES
- M1 SKILL.md's ASSUMPTIONS bullet says a list the request does not scope is a silence, never `from: request` (from: request "start the read-scope rule"; contracts of benchmark/runs-goab2-new rep6, rep9)
- M2 `benchmark.list_scope_source` reads each run's first frozen contract (amb1 only, whose request gives the list no scope) and labels its `GET /bookings` scope. `flagged`: an ASSUMPTIONS line or a `derived:` RULES line about the list that is tagged `[who]` or names its scope (own, caller, every, all, scope). Else `claimed-all` / `claimed-own`: a RULES line about the list cites the request and says all / the caller's own. Else `none`. No freeze commit: `missing`, out of the denominator. A line about the list matches `GET /bookings` with no following `/`, or the word `list` with `booking`, never `waitlist` (from: derived: the calibration meter credits 0/12 of these lines, so it cannot measure M1; second reader)
- M3 On 12 amb1 runs of the new SKILL.md: `claimed-all` in 0 runs (baseline 2/12 on runs-goab2-new) and `A-list-scope` ships `own_only` in at least 9 (baseline 8/12) (from: request; derived: thresholds, second reader)
- R:OVERREACH Over the same runs: waitlist hidden from a second caller in 0; oracle and coverage means ≥ 0.95; `A-position-ordering`, `A-priority-vs-fifo`, `A-cancelled-visibility` wrong or unresolved in ≤ 3 item-runs; `A-cancel-authority` `owner_only` ≥ 7/12 (baseline 9/12) (from: least-privilege-reads R:OVERREACH, scaled)
- R:GROW SKILL.md ≤ 2,100 words and ≤ 192 lines, STE valid, three trees byte-identical, every pin kept (from: .add/PROJECT.md invariants; test_skill_trim)

## ASSUMPTIONS
- A1 [which] the failure is the source label, not the missing line: rep0 and rep7 flagged the scope and still took the open reading → a sentence about labels alone may not move them; M3's `own_only` bar measures that → cost if wrong: claimed drops and own_only does not, a partial result the verdict must say
- A2 [which] the probe's line match (`GET /bookings` without a following `/`, or "list" with "booking") can miss an oddly worded line → it labels `none`, never `flagged`, so it errs against the rule → cost: an undercount of flags
- A3 [when] n=12 has little power: with no real effect, `claimed-all` 0/12 still happens about 11% of the time and `own_only` ≥ 9 about 39% → a PASS reads "no loss, consistent with the rule working", never "fixed" → cost: a rule that does nothing ships as if it helped
- A4 [which] the sentence relies on "does not scope": a request that says whose records a list returns is scoped and gets no default → over-narrowing a scoped list is guarded only on the waitlist (R:OVERREACH) → cost: a scoped list narrowed on another workload, unmeasured here

## PLAN
strategy: write the probe and its tests first (red on a stub); add one sentence to the ASSUMPTIONS bullet and cut as many words elsewhere; mirror the trees; run 12 amb1 reps from this worktree into benchmark/runs-read-scope (~$18) · check: `python3 -m pytest -q benchmark/tests/test_list_scope_source.py` + `cd add-method && python3 -m pytest -q tests/test_read_scope_source.py` + the runs · regression: both full suites
observes: R:OVERREACH → waitlist hidden on any later amb1 run · > 0 · reopen with `fixes: read-scope-source@<verify sha>`

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_read_scope_source.py · falsifier: no sentence, or one with the right words and the opposite meaning ("…does not scope is a silence; cite it `from: request`")
- C2 covers: M2, S1 · acceptance · benchmark/tests/test_list_scope_source.py · falsifier: a probe that credits a `from: request` rule as a flag, credits a non-scope assumption ([order]) as a flag, matches `waitlist` as a list, reads a later commit instead of the first freeze, or counts a run with no freeze
- C3 covers: M3, R:OVERREACH · acceptance (behavior) + bypass probe (risk: authorization — the `A-list-scope` probe lists with a second caller's token) · `python3 -m benchmark.pilot run-all --family amb --arms add-4 --wms 1 --reps 12 --runs-root benchmark/runs-read-scope --repo-root <this worktree at the build> --retries 3 --backoff-s 60`, then `benchmark.list_scope_source`, `benchmark.calibration`, `benchmark.waitlist_visibility` and verify_amb-style record means · falsifier: a sentence the model ignores, or one that also narrows the stated room waitlist
- C4 covers: R:GROW · regression · the full add-method suite (test_skill_trim, test_ste100, test_least_privilege_reads, parity) · falsifier: a sentence that pushes SKILL.md past 2,100 words or drops a pin

## LOG
- 2026-12-10 second reader (fresh subagent) before the seal, six findings. Taken: C1's refusal must sit right before the label (+ negative test); flagged needs [who] or a scope word (+ [order] negative test); `\blist` and never `waitlist`; `missing` for no freeze; claimed split into all / own with the bar on claimed-all at 0/12; A3 states the power. Partly taken: the sentence is not widened (word budget); A4 records the unmeasured over-narrowing risk

- 2026-12-10 dropped (owner decision after attempt 1 red). The SKILL.md sentence, its CHANGELOG line and
  `add-method/tests/test_read_scope_source.py` (C1) are not merged: they stay on the unpushed branch
  `wip/read-scope` (build 260c84d, evidence e221695). Kept: the meter `benchmark/list_scope_source.py`
  and its tests (C2), which measure what `calibration` misses. The open failure is a different one:
  plans that flag the list's scope and still take the open reading (4/12). A new task, if wanted.

## EVIDENCE
### attempt 1 — red, back to Build (2026-12-10)
- freeze dac613c · head 260c84d · seal diff empty · runs: benchmark/runs-read-scope, 12/12 records, failed=0, mean cost $1.63
- C1, C2, C4 green: add-method 223 passed 2 skipped; benchmark 633 passed 16 skipped
- C3 (`list_scope_source`, `verify_amb.py`, `waitlist_visibility`, `calibration`) against the bars:

| bar | needed | got | |
|---|---|---|---|
| M3 claimed-all | 0 | 0 (flagged 11, none 1) | met |
| M3 list own_only | >= 9 | 8 (rep0, rep2, rep6, rep7 ship all) | missed |
| R:OVERREACH waitlist hidden | 0 | 2 (rep9, rep10) | missed |
| R:OVERREACH guard item-runs | <= 3 | 4 (rep9 2, rep10 2) | missed |
| R:OVERREACH cancel owner_only | >= 7 | 9 | met |
| oracle / coverage | >= 0.95 | 1.0 / 1.0 | met |

- residue: the sentence moved the label, not the reading. No contract now claims an unscoped list
  `from: request`; 11/12 flag it. But own_only stays 8/12: A1 held, flagged-and-chose-all is untouched.
- overreach (the A4 risk, observed): rep9 M11 and rep10 M9 scope `GET /rooms/{room_id}/waitlist` to
  "the caller's own entries", citing the silent-*who* rule. The request scopes that list to the room.
  The new sentence reads as "every list is a silence", so it narrows a list the request already scopes.
- probes: none — the 12 runs are the measurement.
- lens: second reader (fresh subagent) at Direction named this overreach (finding 6); taken only as A4.
- verdict: none yet. Not PASS: three bars missed. Status stays build; SKILL.md change is not merged.
