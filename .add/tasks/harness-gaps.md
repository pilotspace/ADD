---
type: Task
title: seal.sh holds up under the agent harnesses that run it
status: done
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
- M5 a sealed directory seals every file in it: check fails on a changed, deleted, added or untracked file, whatever git ignores; only .lake, __pycache__, .pytest_cache and *.pyc are excepted (from: Lean gate 1, measure-add5)
- M6 refreeze still sees assertions dropped inside a sealed directory (derived: M5 must not blind the loosening check)
- M7 audit reaches an open task when the branch adds a file inside its sealed directory (derived: M5)

- R:HIDE a sealed directory refuses symlinks, and any spelling of its path is audited (from: threat: refuter, an agent hides the change)
- M8 dropping or emptying any one file of a sealed directory is loosening, whatever its name (from: refuter)
- R:UNSIGNED the review line starts its line, names a person and says what they found (from: refuter)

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

- C8 covers: R:HIDE · acceptance · ::test_any_spelling_of_the_directory_is_audited · falsifier: string prefix match
- C9 covers: R:HIDE, M5 · acceptance · ::test_ignore_rules_and_index_flags_hide_nothing · falsifier: trusts git's ignore rules
- C10 covers: R:HIDE · acceptance · ::test_a_symlink_cannot_be_sealed · falsifier: follows the link
- C11 covers: M8, M6 · acceptance · ::test_loosening_one_file_of_a_sealed_directory_needs_approval · falsifier: one total over the directory
- C12 covers: M6 · acceptance · ::test_a_non_ascii_check_file_still_counts · falsifier: quoted path counts zero
- C13 covers: R:UNSIGNED, R:PROXY · acceptance · ::test_an_unsigned_or_unfinished_review_line_does_not_count · falsifier: matches anywhere in the line

## LOG
second reader (self): a directory seal that includes .add or the repo root would seal the task's own moving files; name only proof or test directories. `--trailer` must not break a multi-line refreeze body that check reads for Approved-by.

refuter (fresh subagent): broke M5, M6, M7 and R:PROXY with probes, and found non-ASCII single files no longer counted (a regression). Refrozen with C8-C13.

## EVIDENCE
- `seal.sh check harness-gaps` intact; one refreeze (keeps) after the refuter
- `cd add-method && python3 -m pytest -q`: 368 passed, 2 skipped
- consumers: benchmark/hard/run.py runs `audit`; SKILL.md and evidence.md describe the new behaviour
- probes: refuter scripts replayed against the fixed script; all breaks refused except a forged ignored .pyc and a forged name
- trust: a review line is trusted as written; ignored build output is not watched; the skill wording changes are not run by any agent; macOS `sed`/`grep` not tried
- residue: security - the gate is stricter than before in every case tried; no new dependency
- lens: fresh subagent as refuter; it broke M5, M6, M7, R:PROXY and found one regression
verdict: RISK-ACCEPTED
