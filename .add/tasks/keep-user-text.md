---
type: Task
title: re-running the installer never deletes or overwrites the user's own text in CLAUDE.md and AGENTS.md
status: done
kind: fix
sensitivity: data
risks: [data-loss, compatibility]
scope: [add-method/src/add_method/_installer.py, add-method/npm/cli.js, add-method/tests/test_managed_block.py, add-method/tests/managed_block_vectors.txt, add-method/CHANGELOG.md, proofs/managed-block/, spikes/formal-proof-checks/gate.py, .add/PROJECT.md, .add/specs/method.md]
gives: [S1 what the installer writes to a guidance file]
---
## CARD
goal: the promise in the code, "text outside it is never touched", is true for every file, on both installers
why: reproduced on both: a stray end marker after the block makes a re-run delete the user's lines in between; prose that mentions both markers is overwritten while the real block stays stale. It is also the first real module for formal-proof-checks Q6 (a Lean model as the oracle for Python and JS)

## RULES
- M1 a refresh replaces the last whole block (a begin line, no marker line in between, an end line) and keeps every line before and after it (from: `_write_pointer` docstring "text outside it is never touched")
- M2 a file with no whole block loses nothing: the block is added at the end (from: the same docstring; test_3x_blocks_in_other_pointer_files…)
- M3 a second run changes nothing (from: test_rerun_is_idempotent)
- M4 a marker counts only at the start of a line, after an optional byte-order mark; a mention inside a line is user text, for `_has_block` too (derived: prose quotes markers, the installer always writes them at a line start)
- M5 both installers write the same bytes, and only a file made of spaces, tabs and line breaks counts as blank (from: PROJECT.md invariant "same install"; reproduced: BOM-only and \\x1c-only files differ)
- R:SMALL each installer stays ≤ 350 lines with no new dependency (from: test_npm_pip_parity.py::test_each_twin_stays_small)

## ASSUMPTIONS
- A1 [which] with two whole blocks only the last is refreshed, as today → an older duplicate stays stale → none lost
- A2 [which] an example block pasted at line starts, for instance in a code fence after the real block, still counts as the last block → it is overwritten → rare; the `.bak` copy holds the original
- A3 [which] a hand-indented block is no longer recognised → a second block is added below it → no text lost
- A4 [order] when the block is added at the end, blank lines at the very end of the file collapse to one, as today → none

## PLAN
strategy: seal the model's statements; one shared "find the last whole block" per installer, used by both the writer and `_has_block`; replay the model's exported answers on the real code
build-owned: proofs/managed-block/ManagedBlock/Impl.lean, proofs/managed-block/ManagedBlock/Proofs.lean
check: cd add-method && python3 -m pytest -q tests/test_managed_block.py ; python3 spikes/formal-proof-checks/gate.py proofs/managed-block <freeze> ManagedBlock
regression: cd add-method && python3 -m pytest -q

## CHECKS
- C1 covers: M1, M2, M3, M4 · property · add-method/tests/test_managed_block.py::test_both_installers_match_the_proved_model · falsifier: first begin to last end (today)
- C2 covers: M1, M4 · acceptance · add-method/tests/test_managed_block.py::test_a_rerun_keeps_the_users_text · falsifier: today's installers
- C3 covers: M4 · acceptance · add-method/tests/test_managed_block.py::test_a_mention_in_an_optional_file_is_not_a_block · falsifier: only the writer is fixed
- C4 covers: M5 · acceptance · add-method/tests/test_managed_block.py::test_blank_means_the_same_to_both · falsifier: `strip()` against `trim()`
- C5 covers: M1 · proof · Proofs.c1 : Contract.C1 Impl.refresh · falsifier: a refresh that never touches the file
- C6 covers: M2 · proof · Proofs.c2 : Contract.C2 Impl.refresh · falsifier: a refresh that writes only the block
- C7 covers: M3 · proof · Proofs.c3 : Contract.C3 Impl.refresh · falsifier: a refresh that always appends
- C8 covers: M1, M2 · property · add-method/tests/test_managed_block.py::test_the_vectors_come_from_the_model · falsifier: hand-edited expected results
- C9 covers: R:SMALL, M3 · regression · add-method/tests/test_npm_pip_parity.py · falsifier: a parser added to each twin

## EVIDENCE
freeze: 4173587 · head: 6a7dea7
seal: subject lookup → 4173587, exit 0 (this task file, test_managed_block.py, managed_block_vectors.txt, test_npm_pip_parity.py); the gate seals proofs/managed-block except Impl and Proofs
red at freeze: test_managed_block.py 13 failed, 4 passed; both installers differed from the model on 975 of 1365 files; the gate was RED at the audit (`sorryAx` on C5–C7)
check: test_managed_block.py green inside the full suite · gate.py proofs/managed-block 4173587 ManagedBlock → GREEN, 3 of 3, axioms propext and Quot.sound
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 250 passed, 2 skipped · test_gate.py 13 passed · `python3 -m pytest -q benchmark/tests` → 557 passed, 16 skipped · book_lint exit 0
falsifiers: C5–C7, each named bad model is proved in Lean not to satisfy its statement
consumers: S1 → CLAUDE.md, AGENTS.md and the optional pointer files (`_has_block`) all use the one lookup; both installers write the same bytes
residue: security: n/a, no new input reaches a command · concurrency: unchanged, last writer wins · architecture: one pattern per installer, no dependency, both at the 350-line limit · model ↔ code: compared for every file of up to 5 lines of 4 kinds, LF and CRLF; longer files rest on the proof plus the code having no length-dependent step · A1–A4 stand
probes: 5 MB unclosed body, 5 MB closed body and 20,000 begin markers → same bytes from both, under 1 s in total each
lens: method-steward (cold reread) · found: the installers also disagreed on what an empty file is (BOM, \x1c), closed as M5
verdict: PASS
