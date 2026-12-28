---
type: Task
title: a `proof` check kind — a sealed theorem the build must prove, and what "proof green" means before a verdict may trust it
status: done
kind: feature
risks: [method-drift, false-green]
scope: [add-method/skill/add/references/evidence.md, add-method/src/add_method/_bundled/skill/add/references/evidence.md, .claude/skills/add/references/evidence.md, add-method/skill/add/references/format.md, add-method/src/add_method/_bundled/skill/add/references/format.md, .claude/skills/add/references/format.md, add-method/tests/test_proof_check_kind.py, add-method/CHANGELOG.md]
gives: [S1 the shipped skill tree skill/add — evidence mode E9 and the `· proof ·` CHECKS form]
---
## CARD
goal: ADD can seal a theorem as a check (Lean 4 today, Rattle + AnTT when it matures), and its green cannot be faked by sorry, an axiom, a swapped statement or an edited contract
why: a test samples inputs; a proof covers every input of its statement. The spike showed five gates make that green trustworthy, and that three obvious shortcuts don't (evidence: .add/tasks/formal-proof-checks.md Q1, Q2, Q5)

## RULES
- M1 evidence.md §3's mode table has an E9 proof row: a sealed theorem checked by a proof kernel, which defends against cases no sample covers (from: formal-proof-checks Q5)
- M2 evidence.md states "proof green" as five gates in order: seal (statements, vocabulary, audit, build config), the kernel stays on (`debug.skipKernelTC`), the build, a sealed audit (statement binding + axiom allowlist), an independent kernel replay (`leanchecker --fresh` · `antt-core`) (from: formal-proof-checks Q2)
- M3 the axiom gate is an allowlist, never a denylist, and it walks the proofs itself instead of trusting a table the build wrote (from: formal-proof-checks Q2 (a), (b) — `native_decide` mints fresh axioms in Lean 4.33; `collectAxioms` reads a precomputed `.olean` table)
- M4 statement files import nothing the build owns, and take the implementation as a parameter; a proof is bound to `Statement impl` exactly (from: formal-proof-checks Q2 (c) · Rattle THREAT_MODEL "specifications can't depend on `proofs/`")
- M5 the falsifier of a proof check is the vacuous build (an implementation that satisfies the other theorems trivially), and each contract carries the theorem that refuses it (from: formal-proof-checks Q3 — `verdict _ := .hardStop` passes C1–C4)
- M6 a proof about a model leaves model ↔ code as residue, covered by an E1/E2/E3 check; Rattle's trusted base (front end, research preview) is named residue, never a release gate alone (from: formal-proof-checks Q4, Q6)
- M7 format.md's CHECKS accept `· proof · <proof name> : <Statement> <impl> · falsifier: …`, and the statement and audit files count as check files for the seal (from: formal-proof-checks Q5)
- R:SHAPE the method stays SKILL.md + four references, SKILL.md ≤ 200 lines unchanged, three trees identical, no engine code (from: PROJECT.md invariants)

## ASSUMPTIONS
- A1 [which] Lean 4 and Rattle are named as examples; the gates are stated for any proof assistant → a tool with no independent replay can't meet gate 5 → its best verdict is RISK-ACCEPTED, stated
- A2 [experience] no audit file ships (engine-code invariant); evidence.md describes it in words plus a short Lean core → each project writes its own ~50-line audit; the spike's `Audit.lean` is the worked reference → first use costs one sitting
- A3 [when] a subsection inside §3, not a new numbered section → the Contents list and §13 stay as they are → none
- A4 [which] SKILL.md is not edited (200/200 lines); E9 is reached through the existing route "A `risks:` rule gets a second, independent kind of evidence (`references/evidence.md`)" → a task without `risks:` may never read it → acceptable: proofs are for high-risk logic

## PLAN
strategy: red text guards pin M1–M7 in the shipped reference; write the §3 subsection and the CHECKS form; mirror to all three trees; CHANGELOG Unreleased
check: cd add-method && python3 -m pytest -q tests/test_proof_check_kind.py
regression: cd add-method && python3 -m pytest -q

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_proof_check_kind.py::test_e9_proof_is_an_evidence_mode · falsifier: the subsection exists, but the mode table never lists it
- C2 covers: M2 · acceptance · add-method/tests/test_proof_check_kind.py::test_proof_green_is_five_gates_in_order · falsifier: "the proof compiles" as the whole gate
- C3 covers: M3 · acceptance · add-method/tests/test_proof_check_kind.py::test_axioms_are_allowlisted_and_walked · falsifier: "reject sorryAx and Lean.ofReduceBool"
- C4 covers: M4 · acceptance · add-method/tests/test_proof_check_kind.py::test_statements_import_nothing_the_build_owns · falsifier: a statement file that imports the implementation
- C5 covers: M5 · acceptance · add-method/tests/test_proof_check_kind.py::test_falsifier_is_the_vacuous_build · falsifier: the falsifier is a wrong proof (the kernel already refuses one)
- C6 covers: M6, A1 · acceptance · add-method/tests/test_proof_check_kind.py::test_model_gap_and_trusted_base_are_residue · falsifier: "proved, therefore PASS" with no residue
- C7 covers: M7 · acceptance · add-method/tests/test_proof_check_kind.py::test_checks_accept_a_proof_line · falsifier: format.md shows only test ids
- C8 covers: R:SHAPE · regression · add-method/tests/test_skill_only.py · falsifier: a new references/proof.md file, or one tree left behind

## EVIDENCE
freeze: 2862aa4 · head: 63ee483
seal: `F=$(git log -1 --format=%H --grep='freeze(proof-check-kind)'); test -n "$F" && git diff --exit-code $F HEAD -- .add/tasks/proof-check-kind.md add-method/tests/test_proof_check_kind.py` → exit 0
red at freeze: 7 failed, each an AssertionError on the missing text
check: `cd add-method && python3 -m pytest -q tests/test_proof_check_kind.py` → exit 0 · 7 passed
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 217 passed, 2 skipped (test_skill_only: still SKILL.md plus four references, 200/200 lines, three trees identical; npm/pip parity green) · `python3 -m pytest -q benchmark/tests` → 557 passed, 16 skipped · book_lint → exit 0
consumers: S1 is additive (one new mode row, one new risk row, one subsection inside §3, one CHECKS example plus a bullet). The Contents list and §13 are unchanged; no existing reader parses the mode table
residue: security: none. This is method text; the gates it describes harden against faked greens, and their claims match the spike (`spikes/formal-proof-checks/test_gate.py`, 9 passed) and AnTT's README for `antt-core` · concurrency: n/a · architecture: no engine code ships (A2: each project writes its own audit, with the spike as the reference)
probes: none. Not security work; the spike's nine mutation probes are the executable evidence behind M2–M5
lens: method-steward (cold reread). It caught the reading that a proof could replace E1/E7, so the section now states "Every task still has E1 and E7"
risk to watch: no CI here has Lean, so the five gates are proven only on the spike, not on a user project. The first real proof task is the field test
verdict: PASS
