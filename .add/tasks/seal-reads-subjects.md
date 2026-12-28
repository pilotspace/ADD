---
type: Task
title: the seal is found by commit subject, so a commit body that mentions a freeze can no longer move it
status: done
kind: fix
risks: [false-green, method-drift]
scope: [add-method/skill/add/SKILL.md, add-method/skill/add/references/explore.md, add-method/src/add_method/_bundled/skill/add/, .claude/skills/add/, add-method/tests/test_seal_reads_subjects.py, add-method/docs/, add-method/BEYOND-CODE.md, add-method/GETTING-STARTED.md, add-method/CHANGELOG.md, spikes/formal-proof-checks/, .add/specs/method.md]
gives: [S1 Verify step 1's seal command]
fixes: seal-needs-a-freeze@fc3d56b
---
## CARD
goal: only a real `freeze(<slug>):` or `refreeze(<slug>):` commit can be the seal
why: `git log --grep` searches the whole message. A later commit whose body names `freeze(<slug>)` became the seal, so a weakened check passed (reproduced; 23 of 150 random histories were false greens). In this repo four closed tasks resolve to the squash commit ae2c87d
why the old checks missed it: every history in test_seal_needs_a_freeze.py used one-line messages, and the Lean model has no notion of a commit body
prevention: C2 compares the shipped command with an independent model on random histories that include bodies

## RULES
- M1 the seal command takes the newest commit whose subject starts with `freeze(<slug>):` or `refreeze(<slug>):`; text elsewhere in a subject or in a body never counts (from: review 2026-12-22; SKILL.md § Direction names the subject form)
- M2 it still fails with no freeze and on any sealed diff, and still passes an untouched seal (from: seal-needs-a-freeze M1)
- M3 the skill, explore.md and the book show no seal lookup by `--grep` (from: seal-needs-a-freeze M5, M6)
- R:SHAPE SKILL.md ≤ 200 lines · three trees identical (from: PROJECT.md invariants)

## ASSUMPTIONS
- A1 [when] after a squash merge the freeze commit is gone, so the command fails → intended: Verify runs before the merge, and failing beats passing on the wrong commit → re-verifying old tasks needs their recorded sha
- A2 [which] a check path that is mistyped in the command is not detected by `git diff` → not fixed here: `check:` runs the same files and errors on a missing one → a doc-only check file could slip

## PLAN
strategy: `git log --format='%H %s'` + an anchored grep, in one code span so it copies as one command; mirror; book; add the Lean comparison to the spike
check: cd add-method && python3 -m pytest -q tests/test_seal_reads_subjects.py tests/test_seal_needs_a_freeze.py
regression: cd add-method && python3 -m pytest -q

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_seal_reads_subjects.py::test_a_mention_is_not_a_freeze · falsifier: `--grep`, or an unanchored grep
- C2 covers: M1, M2 · property · add-method/tests/test_seal_reads_subjects.py::test_the_command_agrees_with_the_model_on_random_histories · falsifier: a command that always fails, or one that reads bodies
- C3 covers: M3 · acceptance · add-method/tests/test_seal_reads_subjects.py::test_no_page_finds_the_seal_by_grep · falsifier: one page or tree left behind
- C4 covers: R:SHAPE, M2 · regression · add-method/tests/test_skill_only.py, add-method/tests/test_seal_needs_a_freeze.py · falsifier: the fix adds a line

## LOG
- refreeze: C2's sample-mix guard (≤ 30 accepting of 40) was an arbitrary bound; the sample held 33 and 7, and all 40 agreed. Now 5–35, and the histories replay in parallel (19 s before). What C2 asserts about the command is unchanged

## EVIDENCE
freeze: aee6fe3 · refreeze: 0b4fd29 · head: 79d5f0f
seal: the new command on this task → 0b4fd29, exit 0 (this task file, test_seal_reads_subjects.py, test_seal_needs_a_freeze.py)
red at freeze: 10 failed, 2 passed (the two are the look-alikes `--grep` already refused: `freeze(t2)`); after the refreeze the old command still disagrees with the model on 4 of 40 histories
check + regression: `cd add-method && python3 -m pytest -q` → exit 0 · 229 passed, 2 skipped · `python3 -m pytest -q benchmark/tests` → 557 passed, 16 skipped · book_lint exit 0
second evidence: 150 random histories against the Lean model (contractOf/signedOf) before the build: shipped command 23 false greens, subject-only lookup 0, wrongly refused 0
consumers: S1 → 5 book pages, GETTING-STARTED and add-value.html updated; benchmark arms and blog are frozen records, unchanged
residue: security: slugs are the only text placed in the pattern and are chosen by the task's author · concurrency: n/a · architecture: one shell pipeline (git, grep, cut), no engine code · open: A2, a mistyped path to a doc-only check file is not detected
probes: none — not security work; C2 is the generated-input probe
lens: method-steward (cold reread) · found: squash merges carry freeze lines in their body, seen in this repo at ae2c87d
verdict: PASS
