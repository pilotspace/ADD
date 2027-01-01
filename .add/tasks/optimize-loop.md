---
type: Task
title: ADD 5 spends fewer turns and words for the same seal and security checks
status: done
milestone: add-5-loop
risks: [false-assurance, security, compatibility]
scope: [.add/tasks/optimize-loop.md, add-method/skill/add, add-method/src/add_method/_bundled/skill/add, .claude/skills/add, add-method/tests/test_seal_prove.py, add-method/CHANGELOG.md, benchmark/results/2027-01-add5-pilot]
gives: [S1 seal.sh commands, exit codes and the lines audit reads]
---
## CARD
goal: cut ADD 5's overhead without loosening any gate
why: 1.44x tool calls and 1.45x time against 4.1; task records are about 60% evidence prose, up to 13k chars

## RULES
- M1 `prove <slug> '<cmd>'...` runs the seal check, every command and every PROJECT.md gate in one call, and writes the shas, refreezes and exit codes under ## EVIDENCE (from: user "Optimize this loop")
- R:FAILED prove exits non-zero and records no proof when the seal is broken, a command or gate fails, or a file outside .add/ is uncommitted (from: derived: a proof must not overstate)
- M2 running prove again replaces its block and keeps what the agent wrote (derived)
- R:SELF audit fails a refreeze that loosened the seal when no person approved it and no person signed a review (from: threat: the agent approves its own loosening)
- M3 SKILL.md asks for: prove instead of separate runs, one line per judgement field, one task per request unless parts ship apart, and no refreeze for a probe that breaks an already frozen rule (from: pilot: 7 refreezes against 2)

- R:OVERSTATE prove runs the sealed check itself, reads PROJECT.md as committed, refuses gates it cannot fully read, multi-line commands, hidden or changed files before and after, and keeps all text it did not write (from: refuter)
- R:STALE a review that predates a loosening does not cover it (from: refuter)

## ASSUMPTIONS
- A1 [which] a probe that breaks a frozen rule is added as an ordinary, unsealed test → fewer refreezes → a later task could edit that test
- A2 [who] a name cannot be verified → a forged name still passes, as a forged review line does

## PLAN
strategy: one new seal.sh command, one audit rule, shorter skill text
check: cd add-method && python3 -m pytest -q tests/test_seal_prove.py
regression: cd add-method && python3 -m pytest -q
deps: none

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_seal_prove.py::test_prove_records_seal_commands_and_gates · falsifier: gates skipped
- C2 covers: R:FAILED · acceptance · ::test_prove_refuses_to_overstate · falsifier: writes the block before checking
- C3 covers: M2 · acceptance · ::test_proving_again_replaces_the_block · falsifier: appends or eats the agent's lines
- C4 covers: R:SELF · acceptance · ::test_a_self_approved_loosening_fails_audit · falsifier: any Approved-by text passes
- C5 covers: M3 · acceptance · ::test_the_skill_asks_for_the_cheaper_steps · falsifier: script added, skill unchanged

- C6 covers: R:OVERSTATE · acceptance · ::test_prove_cannot_be_talked_into_a_proof · falsifier: trusts the working tree
- C7 covers: R:OVERSTATE · acceptance · ::test_no_spelling_of_gates_skips_one · falsifier: a partial list parser
- C8 covers: R:OVERSTATE, M2 · acceptance · ::test_prove_keeps_agent_text_that_looks_like_a_proof · falsifier: deletes by line shape
- C9 covers: R:OVERSTATE · acceptance · ::test_prove_runs_the_sealed_check_even_when_not_named · falsifier: runs only what it is given
- C10 covers: R:SELF · acceptance · ::test_more_proxy_names_are_refused · falsifier: a short list, echo under dash
- C11 covers: R:STALE · acceptance · ::test_an_older_review_does_not_cover_a_later_loosening · falsifier: any review line

## LOG
refuter (fresh subagent): broke M1, M2, R:FAILED and R:SELF with probes. Refrozen with C6-C11.
second reader (self): prove runs commands from PROJECT.md, which the branch controls, so CI must not run prove on untrusted branches; audit does not call it. A failed prove must not leave an older passing block that looks current, so it removes it.

## EVIDENCE
<!-- proof -->
proved: e9a04f45 · 2027-01-01T11:48:57Z
  REFREEZE add/optimize-loop/refreeze-1: refreeze(optimize-loop): keeps — the refuter broke prove and the approval rule
  seal: intact optimize-loop (freeze 2de3f597, last seal point ef780112)
  `cd add-method && python3 -m pytest -q` → exit 0 · 404 passed, 2 skipped in 250.88s (0:04:10)
  `python3 -m pytest -q benchmark/tests` → exit 0 · 563 passed, 16 skipped in 263.37s (0:04:23)
  gates: none declared
<!-- /proof -->
consumers: benchmark/hard/run.py runs audit only; no other caller
residue: gates are stricter in every case tried; prove runs PROJECT.md commands, so do not run it on an untrusted branch
probes: refuter broke M1, M2, R:FAILED, R:SELF; each is now a sealed check (C6-C11)
trust: forged names still pass; a hand-written block outside the markers is not detected; dash only, not macOS; the token effect is not yet measured
lens: fresh subagent as refuter
verdict: RISK-ACCEPTED
