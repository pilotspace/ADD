---
type: Task
title: the skill runs Frame, Direct, Seal, Build, Prove, Ship with secure SDLC and an evidence ladder
status: done
milestone: add-5-loop
kind: feature
risks: [method-drift, security]
scope: [add-method/skill/add, add-method/src/add_method/_bundled/skill/add, .claude/skills/add, add-method/tests, add-method/CHANGELOG.md]
gives: [S1 the task template (deps: in PLAN, trust: in EVIDENCE), S2 PROJECT.md gates:]
---
## CARD
goal: a task built with ADD writes down its threats, its dependencies, its gates and what its green does not show
why: the owner approved the loop proposal (2027-01-01): https://claude.ai/artifact/LH2g9DnUsBbLQSyn2JDLVQ

## RULES
- M1 SKILL.md states six beats in order, within 200 lines (from: request)
- M2 Frame picks a tier: T0 Quick, T1 Task, T2 security, authorization, privacy, money, data loss, migration (from: proposal)
- M3 for T2, Direct writes each threat as a reject rule and reads .add/specs/security.md; PLAN lists deps: (from: proposal)
- M4 Build adds no dependency, permission or secret outside deps: without a refreeze labelled weakens, as is any change to gates: (from: proposal, second reader)
- M5 Prove runs PROJECT.md gates:; a gate not run caps at RISK-ACCEPTED, and on T2 is a HARD-STOP; a security finding is HARD-STOP (from: proposal)
- M6 the verdict carries trust:, verdicts have an order, a refreeze is labelled keeps or weakens (from: proposal, PR #238, proof design branch)
- M7 Ship records the digest, an SBOM where one exists and observes:, and feeds findings into the next Direct (from: proposal)
- M8 evidence.md has the model check and the Lean proof gates; it maps SSDF practices and claims no compliance (from: proposal)
- M9 format.md and the CHANGELOG say what changed (from: derived: consumers read them)
- R:DROPPED no rule the current skill guards by test is lost (from: PROJECT.md invariants)

## ASSUMPTIONS
- A1 [which] the book and front-door pages still teach three beats → left for a follow-up → readers see the old names until then
- A2 [when] no version bump and no release → 5.0 waits for the comparison with 4.1 → none
- A3 [absent] a project with no gates: → nothing to run, said in trust: → a project that never adds gates gets no scan
- A4 [experience] Lean gates are carried from PR #238 and not re-run here → its spike is the evidence → a gate may have drifted with a newer Lean

## PLAN
strategy: rewrite SKILL.md's loop in place; append to the two references
check: cd add-method && python3 -m pytest -q tests/test_add5_loop.py tests/test_reference_model.py tests/test_proof_check_kind.py tests/test_proof_gate_from_the_freeze.py
regression: cd add-method && python3 -m pytest -q
deps: none
observes: none — prose; the yield comparison with 4.1 is the milestone's open EXIT box

## CHECKS
- C1 covers: M1 · script · tests/test_add5_loop.py::test_six_beats_in_order, tests/test_skill_only.py::test_skill_md_stays_short · falsifier: a diagram added above the old three sections
- C2 covers: M2 · script · tests/test_add5_loop.py::test_frame_picks_a_tier · falsifier: no money or migration in T2
- C3 covers: M3 · script · tests/test_add5_loop.py::test_direct_writes_threats_as_reject_rules · falsifier: a threat list that needs no check
- C4 covers: M4 · script · tests/test_add5_loop.py::test_build_adds_no_unplanned_dependency · falsifier: advice with no refreeze
- C5 covers: M5 · script · tests/test_add5_loop.py::test_prove_runs_the_project_gates · falsifier: a skipped scanner still reaches PASS
- C6 covers: M6 · script · tests/test_add5_loop.py::test_the_verdict_says_what_green_does_not_show, ::test_a_refreeze_says_whether_it_weakened · falsifier: trust: optional
- C7 covers: M7 · script · tests/test_add5_loop.py::test_escapes_and_findings_feed_the_next_direct · falsifier: a lesson that no later task reads
- C8 covers: M8 · acceptance · tests/test_reference_model.py, tests/test_proof_check_kind.py, tests/test_proof_gate_from_the_freeze.py, tests/test_add5_loop.py::test_the_evidence_reference_maps_the_ssdf_practices_without_claiming_compliance · falsifier: an example that passes a combined-operation bug
- C9 covers: M9 · script · tests/test_add5_loop.py::test_the_bundle_format_documents_the_new_fields, ::test_the_changelog_says_what_changed · falsifier: fields only in SKILL.md
- C10 covers: R:DROPPED · script · tests/test_skill_only.py · falsifier: a closed-loop phrase deleted to make room
- C11 covers: M2, M7 · script · tests/test_add5_loop.py::test_every_tier_two_risk_gets_the_reader_probes_and_rollback_the_audit_asks_for · falsifier: the skill asks for less than the audit

## LOG
- refreeze: keeps — the refuter showed the audit asks T2 tasks for more than the skill told the agent to write.
- second reader (fresh subagent, security and DevOps lens): finding 8 taken into M4 and M5.

## EVIDENCE
freeze: c85e841b · refreeze: 617728d7 · head: 4db7b7b7
seal: sh add-method/skill/add/scripts/seal.sh check add-5-loop-skill → intact, 1 refreeze (keeps)
check + regression: `cd add-method && python3 -m pytest -q` → exit 0 · 331 passed, 2 skipped; `pytest -q ../benchmark/tests` → exit 0 · 557 passed, 16 skipped
consumers: both installers copy the skill tree whole; npm pack and a built wheel list scripts/seal.sh; candidate_artifact_smoke.py requires it
gates: this repo's PROJECT.md names none, so no secret scan, static analysis or dependency audit ran here (CodeQL runs on the pull request)
residue: security — prose only here; method-drift — the book and front-door pages still teach three beats
probes: fresh subagent; the one skill-side finding (T2 tasks told to do less than the audit asks) became C11
trust: no agent has run the new loop yet; Lean gates are carried from pull request 238 and were not re-run; cost and bugs caught against 4.1 are not measured; SKILL.md sits at 198 of 200 lines
lens: build=self · second reader (fresh subagent): 1 taken · refuter (fresh subagent): 1
verdict: RISK-ACCEPTED — every check holds on this commit; the effect on real tasks is unmeasured. Owner: the repository owner.
