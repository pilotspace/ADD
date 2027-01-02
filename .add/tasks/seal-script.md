---
type: Task
title: the seal is a tested script, run again in CI from the base branch
status: done
milestone: add-5-loop
kind: feature
risks: [false-green, compatibility]
scope: [add-method/skill/add, add-method/src/add_method/_bundled/skill/add, .claude/skills/add, add-method/scripts/candidate_artifact_smoke.py, add-method/tests, .github/workflows/ci.yml, .add/PROJECT.md]
gives: [S1 scripts/seal.sh freeze|refreeze|check|verify|audit with exit codes 0 ok · 1 usage · 2 refused · 3 seal broken]
---
## CARD
goal: a seal an agent cannot pass by misreading a sentence
why: the prose command once passed with no freeze at all; the owner approved seal.sh from PR #236 (2027-01-01)

## RULES
- M1 seal.sh ships identical in the three skill trees and in both packages (from: PROJECT.md invariants)
- M2 freeze, refreeze, check, verify and audit behave as PR #236's tests state (from: request)
- M3 RISK-ACCEPTED closes the task; there is no accept command (from: .add/specs/method.md D3)
- M4 CI audits a pull request with the base branch's copy of the script (from: derived: a gate run from the branch under review is self-attestation)
- M5 the skill seals and checks through the script, and PROJECT.md's invariant names it (from: request)
- R:SILENT a sealed file changed outside a refreeze exits 3 (from: PR #236)
- R:MONEY a risk naming money, payment or billing is high risk, in an inline or a block list (from: proposal tier T2, second reader)
- R:FORGED a seal point that drops a check, an assertion or a sealed path without approval fails, and so does a second freeze (from: second reader)
- R:HIDDEN the audit fails on a deleted task or .seal, a changed sealed file of an open task, and checks changed after a verify on the same branch unless a later seal made the change (from: second reader)
- R:UNPROVEN the audit fails a HARD-STOP, and a done task without PASS or RISK-ACCEPTED and its verify commit (from: second reader)
- R:NOTRUN a check command that exits 5, 126 or 127 seals nothing (from: second reader)

## ASSUMPTIONS
- A1 [which] "use seal.sh from PR #236" names the script, not that PR's other rules → its human accept gate is left out → an accepted risk closes without a named human
- A2 [when] base branch has no script yet (this pull request) → CI uses the branch's copy and says so → the first audit is self-attested
- A3 [experience] seal tags are not pushed by this task → CI on a pull request finds seals by commit subject → seals found by subject are weaker, and after a squash merge an old task cannot be re-checked without its tags
- A4 [who] the branch under review can also edit ci.yml and PROJECT.md → the owner's review and branch protection guard them, not this script → a pull request can switch its own gate off

## PLAN
strategy: port the script, drop accept, add the money words, add a CI job
check: cd add-method && python3 -m pytest -q tests/test_seal_script.py tests/test_skill_only.py
regression: cd add-method && python3 -m pytest -q

## CHECKS
- C1 covers: M1 · acceptance · tests/test_seal_script.py::test_the_script_ships_in_all_three_trees, ::test_the_release_gate_requires_the_script · falsifier: the script in one tree only
- C2 covers: M2, R:SILENT · acceptance · tests/test_seal_script.py (throwaway repos) · falsifier: a check that passes a silent edit
- C3 covers: M3 · acceptance · tests/test_seal_script.py::test_pass_and_risk_accepted_close_the_task · falsifier: status stays at review
- C4 covers: M4 · script · tests/test_seal_script.py::test_ci_audits_with_the_base_branch_copy · falsifier: CI runs the branch's script
- C5 covers: M5 · script · tests/test_seal_script.py::test_the_skill_seals_and_checks_with_the_script, ::test_the_invariant_names_the_one_script · falsifier: the skill still says to type the git commands
- C6 covers: R:MONEY · acceptance · tests/test_seal_script.py::test_money_is_high_risk · falsifier: the old risk words only
- C7 covers: R:FORGED · acceptance · tests/test_seal_script.py::test_a_forged_seal_point_does_not_sign_a_weaker_check · falsifier: trusting a commit subject
- C8 covers: R:HIDDEN · acceptance · tests/test_seal_script.py (checks_gutted, later_seal, deleting, sealed_check_alone) · falsifier: auditing only changed task files
- C9 covers: R:UNPROVEN · acceptance · tests/test_seal_script.py::test_a_hard_stop_fails_the_audit, ::test_done_without_a_verify_commit_fails_the_audit · falsifier: an audit that reads status only
- C10 covers: R:NOTRUN · acceptance · tests/test_seal_script.py::test_a_command_that_ran_no_check_is_not_red · falsifier: any non-zero exit is red
- C11 covers: R:HIDDEN, R:SILENT, R:FORGED, R:UNPROVEN · acceptance · tests/test_seal_script.py (the refuter block) · falsifier: the first build

## LOG
- refreeze: keeps — the refuter broke R:UNPROVEN, R:SILENT and R:FORGED and failed two kinds of legitimate work; nine checks added. A new task with no .seal now fails the audit. This refreeze also puts the hand-sealed task under the script.
- second reader (fresh subagent, security and DevOps lens): 8 findings on PR #236's script, reproduced in temp repos; taken as R:FORGED, R:HIDDEN, R:UNPROVEN, R:NOTRUN, block-list risks, the CI fallback test and A3, A4. Left: CODEOWNERS (needs the owner's branch rules).

## EVIDENCE
freeze: 9b4b8731 · refreeze: 8b31725a · head: 4db7b7b7
seal: sh add-method/skill/add/scripts/seal.sh check seal-script → intact, 1 refreeze (keeps)
check + regression: `cd add-method && python3 -m pytest -q` → exit 0 · 331 passed, 2 skipped; `pytest -q ../benchmark/tests` → exit 0 · 557 passed, 16 skipped
consumers: both installers copy the skill tree whole; npm pack and a built wheel list scripts/seal.sh; candidate_artifact_smoke.py requires it
gates: this repo's PROJECT.md names none, so no secret scan, static analysis or dependency audit ran here (CodeQL runs on the pull request)
residue: security — the script runs the caller's check command with sh -c, as the prose did; git arguments come from the task slug. A file name with a space cannot be frozen. refreeze runs in a fresh worktree, so checks that need untracked installs read as import errors
probes: fresh subagent, 8 findings reproduced in temp repos, each taken as a check or a skill line; 6 further probes found nothing
trust: the CI job has not run on GitHub at this commit; BSD sed and awk untested; the script stops shortcuts, not a hostile author, who can edit ci.yml, write a red log by hand or remove an assertion inside a line; left open: checks needing untracked installs, "SyntaxError" in a failing test's output reads as an import error
lens: build=self · second reader (fresh subagent): 8 found · refuter (fresh subagent): 8 found, fixed
verdict: RISK-ACCEPTED — every check holds on this commit. The first pull request audits itself with its own copy of the script, since the base branch has none. Owner: the repository owner.
