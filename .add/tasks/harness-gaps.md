---
type: Task
title: seal.sh holds up under the agent harnesses that run it
status: build
milestone: add-5-loop
risks: [false-assurance, security, compatibility]
scope: [.add/tasks/harness-gaps.md, add-method/skill/add, add-method/src/add_method/_bundled/skill/add, .claude/skills/add, add-method/tests/test_seal_harness.py, add-method/CHANGELOG.md, benchmark/results/2027-01-add5-pilot]
gives: [S1 seal.sh commands, exit codes and the lines audit reads]
---
## CARD
goal: close the gaps 14 agent runs showed between seal.sh and the harness running it
why: 5 of 5 ADD 5 workspaces failed audit with no way to turn it green; a sealed proof directory is not watched

## RULES
- M1 audit accepts a person's review for a high-risk task: `second reader (human: <name>)` or `refuter (human: <name>)` (from: pilot, no subagent tool)
- R:PROXY audit refuses that line when the name is a placeholder, the agent itself or a proxy (from: threat: a headless agent signs as the human)
- M2 the audit failure says both ways to satisfy it (from: pilot)
- M3 verify accepts the `- verdict:` list form audit already reads (from: this session, verify refused it)
- M4 SEAL_TRAILERS is appended to every commit seal.sh makes (from: ws9 and this session wrote hooks to get harness trailers)
- M5 a sealed directory seals every file in it: check fails on a changed, deleted, added or untracked file, ignored build output excepted (from: Lean gate 1, measure-add5)
- M6 refreeze still sees assertions dropped inside a sealed directory (derived: M5 must not blind the loosening check)
- M7 audit reaches an open task when the branch adds a file inside its sealed directory (derived: M5)

## ASSUMPTIONS
- A1 [who] a human review line is trusted as written → the script cannot prove who typed it → an agent can forge it, as it can already forge the subagent line

## PLAN
strategy: edit seal.sh and copy it to both mirrors; one line each in SKILL.md and evidence.md
check: cd add-method && python3 -m pytest -q tests/test_seal_harness.py
regression: cd add-method && python3 -m pytest -q
deps: none

## CHECKS
- C1 covers: M1, M2 · acceptance · add-method/tests/test_seal_harness.py::test_a_persons_review_satisfies_high_risk · falsifier: only a subagent counts
- C2 covers: R:PROXY · acceptance · ::test_a_proxy_is_not_a_person · falsifier: any text after human: counts
- C3 covers: M3 · acceptance · ::test_verify_reads_the_list_form · falsifier: only a bare verdict: line
- C4 covers: M4 · acceptance · ::test_trailers_are_on_every_seal_commit · falsifier: only the freeze commit
- C5 covers: M5 · acceptance · ::test_a_sealed_directory_is_watched · falsifier: only files present at freeze
- C6 covers: M6 · acceptance · ::test_dropping_an_assertion_in_a_sealed_directory_needs_approval · falsifier: counts the directory listing
- C7 covers: M7 · acceptance · ::test_audit_reaches_a_new_file_in_a_sealed_directory · falsifier: exact path match only

## LOG
second reader (self): a directory seal that includes .add or the repo root would seal the task's own moving files; name only proof or test directories. `--trailer` must not break a multi-line refreeze body that check reads for Approved-by.

## EVIDENCE
