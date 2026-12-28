---
type: Task
title: the proof gate builds from the freeze, so no added file can swap the contract, and the model matches the skill
status: done
kind: fix
risks: [false-green, method-drift]
scope: [add-method/skill/add/references/evidence.md, add-method/src/add_method/_bundled/skill/add/references/evidence.md, .claude/skills/add/references/evidence.md, add-method/tests/test_proof_gate_from_the_freeze.py, add-method/CHANGELOG.md, spikes/formal-proof-checks/, .add/specs/method.md, .add/PROJECT.md]
gives: [S1 evidence.md §3, "Proof green"]
fixes: proof-check-kind@7b4e0c1
---
## CARD
goal: a green proof gate means the sealed contract was proved, whatever files the build added
why: adding `lakefile.lean` (Lake prefers it to the sealed lakefile.toml) pointed the build at a weakened contract; no sealed file changed, 8 of 8 checks were GREEN, and the code returned RISK-ACCEPTED for a security finding
why the old checks missed it: the seal listed sealed files, so a new file was outside it; every mutation edited an existing file
prevention: C1 replays the bypass; the rule is inverted to a list of build-owned files
corrects formal-proof-checks (closed, not edited): Q2 said every gate closed a fake that had been tried, but gate 5 and a forged build were never tried; Q3 G4 said the model puts back to Build above RISK-ACCEPTED, but it returned RISK-ACCEPTED when a check was unrunnable and another was red

## RULES
- M1 the build-owned files are listed at the freeze; every other file is sealed, and one that is changed or added since the freeze is red (from: review 2026-12-22)
- M2 the gate builds in a fresh directory from the freeze commit plus the committed build-owned files, so untracked, ignored or stale files cannot reach it (derived: closes stale `.olean` files as well)
- M3 the kernel replay refuses a declaration that skipped the kernel, which the audit alone accepts (from: probe 2026-12-22)
- M4 in the model a red check or broken consumer is back to Build even when another check cannot run (from: SKILL.md Verify steps 2–3)
- M5 evidence.md states M1 and M2, the project-only replay (`leanchecker <Root>`), and the limit: build files run code while they compile, so the gates stop shortcuts, not hostile code (from: M1–M3; Rattle THREAT_MODEL "We don't defend against hostile source code")
- R:SHAPE SKILL.md + four references, three trees identical, no engine code (from: PROJECT.md invariants)

## ASSUMPTIONS
- A1 [who] the author of build code may take shortcuts but is not attacking the machine → hostile code can still rewrite outputs during the build → run untrusted builds in a sandbox
- A2 [which] the replay covers the project's own modules and trusts the installed Lean library → about 1 s instead of about 100 s → a corrupted toolchain is caught only by `--fresh`, kept as the release-time option

## PLAN
strategy: invert the seal in gate.py, assemble from git, scope the replay; strengthen C6 and reorder the model; rewrite gates 1 and 5 in evidence.md; mirror
check: python3 -m pytest -q spikes/formal-proof-checks/test_gate.py add-method/tests/test_proof_gate_from_the_freeze.py add-method/tests/test_proof_check_kind.py
regression: cd add-method && python3 -m pytest -q

## CHECKS
- C1 covers: M1 · acceptance · spikes/formal-proof-checks/test_gate.py::test_an_added_build_config_is_refused · falsifier: a seal that lists sealed files
- C2 covers: M2 · acceptance · spikes/formal-proof-checks/test_gate.py::test_only_committed_content_is_judged · falsifier: building in the working tree
- C3 covers: M3 · acceptance · spikes/formal-proof-checks/test_gate.py::test_a_forged_declaration_is_caught_only_by_the_replay · falsifier: a gate that stops at the audit
- C4 covers: M4 · acceptance · spikes/formal-proof-checks/test_gate.py::test_an_unrunnable_check_does_not_hide_a_red_one · falsifier: C6 limited to the case where every check ran
- C5 covers: M5, A1 · acceptance · add-method/tests/test_proof_gate_from_the_freeze.py · falsifier: "lakefile unchanged" kept as the rule
- C6 covers: R:SHAPE · regression · add-method/tests/test_skill_only.py · falsifier: one tree left behind

## EVIDENCE
freeze: 07e37dd · head: 0bc2b69
seal: subject lookup → 07e37dd, exit 0 (this task file, test_proof_gate_from_the_freeze.py, test_gate.py)
red at freeze: C1 and C4 failed because the old gate said GREEN (104 s each), C2 because an untracked file reached the build, C5 4 of 4 failed. C3 was not run against the old gate (its `--fresh` replay of a file importing Lean is very slow); by hand, the audit accepted the forged proof and `leanchecker AddProof` refused it
check: test_gate.py → 13 passed in 43.78 s · C5 and test_proof_check_kind.py pass inside the full suite
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 233 passed, 2 skipped · `python3 -m pytest -q benchmark/tests` → 557 passed, 16 skipped · book_lint exit 0
second evidence: `oracle.py`, 150 histories → `--grep` lookup 23 false greens, subject-only lookup 0 false greens and 0 wrongly refused
consumers: S1 is read only by the skill's own route; format.md's proof line still holds
residue: security: build code runs while it compiles, so hostile code can defeat the gate (A1, stated in evidence.md) · concurrency: each run has its own temporary directory · architecture: no engine code ships; gate.py stays a spike. No CI here has Lean, so the spike tests run only where Lean is installed
probes: none beyond C1–C4, which are the executed attacks
lens: method-steward (cold reread) · found: a stale `.olean` was a second way in, closed by building in a fresh directory
verdict: PASS
