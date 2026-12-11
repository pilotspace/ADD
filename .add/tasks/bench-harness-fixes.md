---
type: Task
title: fix the benchmark harness defects that bias or hide results
status: done
kind: code
risks: [data-integrity, compatibility]
scope: [benchmark/pilot.py, benchmark/report.py, benchmark/campaign.py, benchmark/anatomy.py, benchmark/planning.py, benchmark/score.py, benchmark/runner/core.py, benchmark/tests/test_harness_fixes.py, benchmark/tests/, .add/tasks/bench-harness-fixes.md, .add/milestones/bench-harness-and-cut.md]
gives: [S1 record.json artifacts gain skill_sha256 and failed_attempts_cost_usd · S2 aggregate_reps entries gain n_failed · S3 pilot run-all gains --skill-file and --backoff-s]
---
## CARD
goal: results the harness reports are computed only from completed runs, from the right tokens, with known provenance · why: harness review 2026-12-07 (milestone bench-harness-and-cut) confirmed nine defects against real runs in benchmark/runs-ste100

## RULES
- M1 aggregate_reps computes metric stats over `done` records only and reports `n_failed` per group (from: review #2 — base.log printed fidelity min=0.000 from an infrastructure failure)
- M2 report._render_cell shows a non-done record's status, never `0.00` (from: review #2)
- M3 before a retry, the workspace is reset to its baseline commit; a failed attempt's output goes to `transcript.attempt<N>.jsonl` and `transcript.jsonl` keeps setup lines plus the final attempt only (from: review #3 — base/rep1 attempt 2 ran in attempt 1's dirty workspace)
- M4 each attempt log entry records the exit code and whether a `result` event was seen; a failure with no `result` event (an infrastructure signature) waits `backoff_s × attempt` before the retry (from: review #3)
- M5 the cost of failed attempts is stamped as `artifacts.failed_attempts_cost_usd` (from: review #3 — spend vanished)
- M6 tokens and cost come only from a `type: result` event; tokens sum `modelUsage` across models when present (subagents included); no result event → unparseable (from: review #5 — 9% subagent tokens missing; a placeholder fallback)
- M7 each record stamps `artifacts.skill_sha256`: the sha256 of the workspace's `.claude/skills/add/SKILL.md`, or `none` (from: review #4 — base and ste carried one pin)
- M8 `pilot run-all --skill-file PATH` copies PATH over the workspace skill before the workspace's baseline commit (from: review #9 — A/B needs a repo copy or a new arm)
- M9 campaign.aggregate groups by arm and `skill_sha256` (label `<arm>@<first 8 hex>`) when stamped (from: review #4 — base and ste pooled as one `add-4`)
- M10 token_anatomy counts each API message once (dedupe by `message.id`) (from: review #5 — 1.6–1.8× inflation)
- M11 planning.py takes per-message output tokens from `message_delta` stream events (exact), not apportioned by characters (from: review #5 — thinking blocks are empty in the stream)
- M12 the ambiguity cut-point moves only on a write to an implementation file (Write/Edit, or a Bash redirect to an implementation path); a heredoc with no implementation target (a `git commit -m "$(cat <<EOF …)"`) does not move it; Bash-written prose enters the scanned prose (from: review #1)
- M13 compute_ambiguity_detail does not search final-state workspace files: their offsets are not in transcript coordinates, so text written after the cut-point passed the gate (from: review #1 — ste/rep2 A3b)
- R:NO-TUNE the detector's MARKERS and anchors are unchanged: widening them after seeing results is tuning (from: benchmark/ambiguity.py module doc)

## ASSUMPTIONS
- A1 [which] tokens_total now includes subagent tokens, so records before this change are not comparable on tokens_total → cost if wrong: a cross-version token comparison mixes definitions; records stamp `token_source` to tell them apart
- A2 [which] review items accepted, not fixed: #6 time_to_first_edit stays a positional proxy (stream events carry no timestamps); #7 token/turn ceilings stay declared-only (enforcing them truncates runs and breaks comparison with every earlier record); #8 the port race stays (scoring is sequential inside one process; the A/B scores in one process per arm); anchor vocabulary (R:NO-TUNE) → cost if wrong: those metrics keep their stated limits
- A3 [absent] a workspace without its own git repo cannot be reset; the attempt log says `reset: unavailable` and the retry proceeds → cost if wrong: the old dirty-retry behavior for arms with no workspace git
- A4 [who] earlier tests that pin the defects (pooled campaign groups, final-state artifacts) are updated with a LOG line each; the closed tasks are not edited

## PLAN
strategy: hermetic checks through the fake-agent seam and synthetic transcripts; then fix each module; full benchmark suite as regression
check: python3 -m pytest -q benchmark/tests/test_harness_fixes.py
regression: python3 -m pytest -q benchmark/tests && (cd add-method && python3 -m pytest -q)
observes: none — a harness, not a shipped surface; the 8-rep A/B (ste100-planning-8rep) is its first live use

## CHECKS
- C1 covers: M1 · acceptance · test_harness_fixes.py::test_aggregate_reps_excludes_failed · falsifier: n counts the failed run, or the mean includes its zero
- C2 covers: M2 · acceptance · ::test_report_cell_shows_status_for_failed · falsifier: `0.00` printed for a failed run
- C3 covers: M3, M4 · acceptance · ::test_retry_resets_workspace_and_splits_transcripts · falsifier: attempt 2 sees attempt 1's file, or the main transcript keeps attempt 1's lines
- C4 covers: M4 · acceptance · ::test_infra_failure_backs_off · falsifier: an immediate retry after a no-result failure
- C5 covers: M5 · acceptance · ::test_failed_attempt_cost_is_kept · falsifier: only the last attempt's cost survives
- C6 covers: M6 · acceptance · ::test_tokens_from_result_modelusage_only · falsifier: assistant placeholder usage accepted with no result event, or subagent model ignored
- C7 covers: M7, M8 · acceptance · ::test_skill_override_is_installed_and_stamped · falsifier: the copy lands after the baseline commit, or no hash
- C8 covers: M9 · acceptance · ::test_campaign_splits_by_skill_hash · falsifier: two skill texts pooled under one arm
- C9 covers: M10 · acceptance · ::test_anatomy_dedupes_by_message_id · falsifier: per-block events counted twice
- C10 covers: M11 · acceptance · ::test_planning_output_from_message_delta · falsifier: output split by characters
- C11 covers: M12 · acceptance · ::test_cut_point_ignores_commit_heredoc_and_keeps_bash_prose · falsifier: a commit-message heredoc ends the window
- C12 covers: M13 · acceptance · ::test_detail_does_not_search_final_state_files · falsifier: workspace files still passed to classify
- C14 covers: M12 · acceptance · ::test_shell_noise_redirects_do_not_move_the_cut_point · falsifier: `2>/dev/null`, `>/dev/null`, a log file or an fd redirect read as an implementation write
- C13 covers: R:NO-TUNE · regression · ::test_detector_vocabulary_unchanged · falsifier: MARKERS or an item's anchors edited

## LOG
- test_ambiguity_meter_fixes.py::TestArtifactWiringIsPinned now asserts the reverse (renamed test_surfacing_only_on_disk_is_not_credited): it pinned the final-state search that M13 removes. The closed task that added it is not edited.
- test_transcript_isolation.py::test_both_attempts_of_one_run_are_kept now finds attempt 1 in transcript.attempt1.jsonl and only attempt 2 in transcript.jsonl (M3): both attempts are still kept.
- refreeze 2: verify's rescore of base/rep0 turned A-conflict-response from surfaced to guessed_wrong — `cat SKILL.md 2>/dev/null | head` counted as a code write because `is_implementation_write` (the Write-tool rule: non-prose commits) read `/dev/null` as code. C14 added; shell redirects commit only on code or config suffixes, as the old `_BASH_WRITE` did.
- backoff defaults: 0 in execute_wm / run_pilot / run_reps (library and tests never sleep); 60 s on `pilot run-all --backoff-s` (the live path).

## EVIDENCE
freeze: fd60792 · refreeze: 93a01f2 (LOG: two earlier tests reversed), 8165be8 (C14) · head: f721d91
seal: git diff 8165be8 f721d91 -- .add/tasks/bench-harness-fixes.md benchmark/tests/test_harness_fixes.py → empty
red at freeze: 12 failed, 1 passed (C13, the no-tune regression pin); C12 was first green and was strengthened before the seal (the file must be authored in the transcript)
check: `python3 -m pytest -q benchmark/tests/test_harness_fixes.py` → exit 0 · 14 passed
regression: `python3 -m pytest -q benchmark/tests` → exit 0 · 571 passed, 16 skipped · `cd add-method && python3 -m pytest -q` → exit 0 · 203 passed, 2 skipped
consumers: S1 record artifacts are additive (validate accepts them; campaign reads skill_sha256) · S2 n_failed printed by `pilot run-all --reps` · S3 new CLI flags default to the old behavior except --backoff-s 60 on the live path · git grep: aggregate_reps, _parse_tokens_and_cost, token_anatomy, transcript_prose have no other callers outside benchmark/
real-data probe: rescored the 5 completed runs in benchmark/runs-ste100 with the new scorer. The first build flipped base/rep0 A-conflict-response surfaced → guessed_wrong: `cat SKILL.md 2>/dev/null | head` was read as a code write. Fixed under C14 (refreeze 8165be8); after the fix, 0 verdicts change. anatomy turns now match the result event (base/rep0 38, was 63)
residue: security — git runs with argument lists, no shell; `git reset --hard` / `git clean -fd` run only when the workspace has its OWN .git (never the harness repo); the --skill-file copy is an operator-given path · concurrency — attempts stay sequential per process; the port race is accepted (A2) · architecture — no new module; the scorer's vocabulary is unchanged (C13)
probes: the real-data rescore above (it caught one defect the sealed checks missed)
lens: method-steward (budget: no detector tuning, R:NO-TUNE pinned) · second reader: one independent subagent reviewed the harness before Direction; own cold reread before each seal
accepted, not fixed (A2): time_to_first_edit proxy · ceilings declared-only · port race · anchor vocabulary (A-cancel-authority named as "A9 [who] … owner-only cancel" in base/rep0 still scores guessed: the anchors need literal phrases, and widening them after seeing results is tuning)
verdict: PASS — the seal is intact, the run is freshly green, consumers are green, and the residue is clean. Every declared check held on f721d91
