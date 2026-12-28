---
type: Task
title: the seal check fails when no freeze is found, and Verify says which outcome follows a broken seal, a red check, and two verdicts at once
status: done
kind: fix
risks: [method-drift, false-green]
scope: [add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/skill/add/references/explore.md, add-method/src/add_method/_bundled/skill/add/references/explore.md, .claude/skills/add/references/explore.md, add-method/tests/test_seal_needs_a_freeze.py, add-method/CHANGELOG.md, add-method/docs/03-direction.md, add-method/docs/04-build.md, add-method/docs/appendix-d-worked-example.md, add-method/docs/05-verify.md, add-method/docs/13-files-and-commits.md, add-method/docs/19-dynamic-workflow.md, add-method/docs/20-whats-new-in-4.md, add-method/docs/appendix-c-glossary.md, add-method/docs/appendix-e-checklists.md, add-method/BEYOND-CODE.md]
gives: [S1 the shipped skill tree skill/add — Verify step 1's seal command]
---
## CARD
goal: a seal check that cannot pass without a freeze, and a Verify whose outcomes leave no case open
why: formal-proof-checks G1 reproduced it — `F` empty → `git diff $F HEAD -- <task>` diffs the clean tree → 0 lines, exit 0, "seal intact" for a mistyped slug or a never-frozen task; G2–G4 are cases the prose leaves open (evidence: .add/tasks/formal-proof-checks.md Q3)

## RULES
- M1 Verify step 1's command, run as written, exits non-zero when no `freeze(<slug>)` commit exists, and when the task file changed after the latest freeze or refreeze; it exits 0 when nothing changed since then (from: .add/tasks/formal-proof-checks.md Q3 G1 · spike C7/C8)
- M2 step 1 states that a missing freeze or any diff is a HARD-STOP (from: derived: SKILL.md "HARD-STOP — a green you cannot honestly trust"; spike C3)
- M3 a red check (step 2) or a broken consumer (step 3) sends the task back to Build — not a verdict, so never RISK-ACCEPTED (from: derived: spike C6; RISK-ACCEPTED is "a known non-security risk", a red sealed check is a failing contract)
- M4 step 6 states precedence: HARD-STOP outranks RISK-ACCEPTED, which outranks PASS (from: derived: spike G4 · C2 security wins whatever else holds)
- M5 explore.md's seal step uses the same freeze-must-exist command (from: references/explore.md §4 has the same vacuous diff)
- M6 the book (add-method/docs/, BEYOND-CODE.md) teaches the same command: every seal diff it shows uses `--exit-code`, and each runnable block that sets `F` tests it is non-empty (from: consumers of S1 found at verify — `git grep 'must print nothing'` → 8 book pages teach the vacuous form)
- R:BUDGET SKILL.md stays ≤ 200 lines · R:MIRROR three trees identical · R:INVARIANTS closed-loop phrases stay (from: PROJECT.md invariants; add-method/tests/test_skill_only.py)

## ASSUMPTIONS
- A1 [when] `--grep='freeze(<slug>)'` also matches `refreeze(<slug>)` → intended: the seal counts from the latest re-seal, as SKILL.md § Build says refreeze is the visible change → none; C1 pins it
- A2 [which] a broken seal from an honest edit someone forgot to refreeze is still HARD-STOP → retry is "fix, then refreeze" (already SKILL.md text) → one extra commit for an honest mistake
- A3 [experience] `git diff --exit-code` replaces "must print nothing": a machine-readable exit, same output → none
- A4 [which] M3 is derived, not stated by the owner → a reader who wanted RISK-ACCEPTED for a red regression test outside the task loses that path → the owner reviews it here

## PLAN
strategy: red checks pin the behavior of the shipped command (extracted from SKILL.md and run in throwaway git repos) and the three Verify phrases; edit SKILL.md lines in place (no growth), explore.md §4, mirror to the two other trees, CHANGELOG Unreleased
check: cd add-method && python3 -m pytest -q tests/test_seal_needs_a_freeze.py
regression: cd add-method && python3 -m pytest -q

## CHECKS
- C1 covers: M1, A1 · acceptance · add-method/tests/test_seal_needs_a_freeze.py::test_seal_command_needs_a_freeze · falsifier: today's command (exit 0 with no freeze)
- C2 covers: M1 · acceptance · add-method/tests/test_seal_needs_a_freeze.py::test_seal_command_passes_an_untouched_seal_and_counts_from_refreeze · falsifier: a command that always fails
- C3 covers: M1 · acceptance · add-method/tests/test_seal_needs_a_freeze.py::test_seal_command_fails_a_silent_edit · falsifier: `git diff` without `--exit-code`
- C4 covers: M2 · acceptance · add-method/tests/test_seal_needs_a_freeze.py::test_broken_seal_is_a_hard_stop · falsifier: step 1 names no outcome
- C5 covers: M3, A4 · acceptance · add-method/tests/test_seal_needs_a_freeze.py::test_red_check_and_broken_consumer_go_back_to_build · falsifier: "blocks PASS" kept
- C6 covers: M4 · acceptance · add-method/tests/test_seal_needs_a_freeze.py::test_verdicts_have_a_precedence · falsifier: step 6 says "exactly one" with no order
- C7 covers: M5 · acceptance · add-method/tests/test_seal_needs_a_freeze.py::test_explore_seal_needs_a_freeze · falsifier: explore.md keeps `git diff <freeze> HEAD`
- C9 covers: M6 · acceptance · add-method/tests/test_seal_needs_a_freeze.py::test_the_book_teaches_the_freeze_must_exist_command · falsifier: the book keeps `git diff $F HEAD` without `--exit-code`
- C8 covers: R:BUDGET, R:MIRROR, R:INVARIANTS · regression · add-method/tests/test_skill_only.py · falsifier: the fix adds a line, or lands in one tree

## LOG
- refreeze: verify step 3 (consumers) found the book teaching the old, vacuous seal command on 8 pages; scope grows to them, with M6 and C9. Benchmark arm variants, the runner prompt and blog posts are frozen historical records and stay as they were
- refreeze: C9 found two pages the first grep missed (04-build.md, appendix-d-worked-example.md — they show the command without "must print nothing"); scope grows to them

## EVIDENCE
freeze: 16ede64 · refreeze: c079b17, d3e275d · head: b6c812c
seal: `F=$(git log -1 --format=%H --grep='freeze(seal-needs-a-freeze)'); test -n "$F" && git diff --exit-code $F HEAD -- .add/tasks/seal-needs-a-freeze.md add-method/tests/test_seal_needs_a_freeze.py` → exit 0 (the new command, checking its own task)
red at freeze: 6 failed, 1 passed (C2 is the control that today's command already passes; its falsifier is an always-failing command) · each red was an AssertionError on the missing behavior, not an import error
check: `cd add-method && python3 -m pytest -q tests/test_seal_needs_a_freeze.py` → exit 0 · 8 passed
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 210 passed, 2 skipped (includes test_skill_only: SKILL.md 200/200 lines, three trees identical, closed-loop phrases present) · `python3 -m pytest -q benchmark/tests` → 557 passed, 16 skipped (run after the skill edit, ed80fad) · `python3 add-method/scripts/book_lint.py` → exit 0
consumers: S1 changed → `git grep 'must print nothing\|blocks PASS\|git diff <freeze> HEAD'` found the book (10 pages, now fixed, which took two refreezes). Benchmark arm variants (`benchmark/arms/variants/*/SKILL.md`), `benchmark/runner/core.py` and `blog/` are frozen measurement or history records and stay unchanged on purpose; `references/evidence.md:122` says "A broken consumer blocks PASS. Either fix the provider, widen scope…", which is the back-to-Build path in other words, so it stays
residue: security: none; the change is text plus one shell guard, and `$F` is a hash from git log, never user input · concurrency: n/a · architecture: no engine code, no new file in any skill tree
probes: none. This is not security work; C1–C3 already execute the shipped command in throwaway repos (missing freeze, mistyped slug, silent edit, refreeze)
lens: method-steward (cold reread). It caught that M2 also stops an honest edit someone forgot to refreeze (recorded as A2) · the C9 sweep caught 2 pages that my first grep missed
verdict: PASS
