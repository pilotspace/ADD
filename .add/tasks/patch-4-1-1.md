---
type: Task
title: 4.1.1 — a re-run keeps the user's text, the seal check needs a real freeze, the plugin fix ships
status: done
kind: fix
risks: [data-loss, false-green, compatibility]
scope: [add-method/npm/cli.js, add-method/src/add_method/, add-method/skill/add/, .claude/skills/add/, add-method/tests/, add-method/docs/, add-method/BEYOND-CODE.md, add-method/GETTING-STARTED.md, add-method/scripts/candidate_artifact_smoke.py, add-method/CHANGELOG.md, add-method/pyproject.toml, add-method/package.json, add-method/package-lock.json, add-method/.claude-plugin/plugin.json, .add/PROJECT.md, .add/specs/method.md]
gives: [S1 what the installer writes to a guidance file, S2 Verify step 1's seal command]
---
## CARD
goal: a patch release with three fixes and nothing else · why: 4.1.0 (latest on npm and PyPI) can delete a user's own lines on a re-run, and its seal check passes with no freeze

## RULES
- M1 a refresh replaces the last whole block (a begin line, no marker line in between, an end line) and keeps every line before and after it (from: `_write_pointer` docstring "text outside it is never touched")
- M2 a file with no whole block loses nothing: the block is added at the end, and a second run changes nothing (from: the same docstring; test_rerun_is_idempotent)
- M3 a marker counts only at the start of a line, after an optional byte-order mark (derived: prose quotes markers; the installer always writes them at a line start)
- M4 both installers write the same bytes; only spaces, tabs and line breaks count as blank (from: PROJECT.md invariant "same install")
- M5 the seal command takes the newest commit whose subject starts `freeze(<slug>):` or `refreeze(<slug>):`; it fails with no such commit or on any sealed diff, and passes an untouched seal (from: SKILL.md § Direction; reproduced: an empty F diffs a clean tree and passes)
- M6 SKILL.md step 1 says a missing freeze or a diff is a HARD-STOP; explore.md and the book teach the same command and none looks the seal up with `--grep` (from: SKILL.md HARD-STOP "a green you cannot honestly trust")
- M7 every version declaration says 4.1.1 and the CHANGELOG has a 4.1.1 entry naming all three fixes, the plugin one included (from: request)
- M8 the release gate finds each installed package's launcher through that package's own `bin` entry, and still refuses a package whose launcher is missing (from: publish.yml upgrade probe; 4.1.0 ships bin/cli.js, 4.1.1 ships npm/cli.js)
- R:SCOPE no proof checks, no other Verify rule change, no new engine code or skill file (from: request)
- R:SMALL each installer stays ≤ 350 lines with no new dependency; SKILL.md ≤ 200 lines, three trees identical (from: tests; PROJECT.md invariants)

## ASSUMPTIONS
- A1 [which] with two whole blocks only the last is refreshed, as before → an older duplicate stays stale; nothing is lost
- A2 [which] an example block pasted at line starts after the real one counts as the block → it is overwritten; the `.bak` copy holds the original
- A3 [which] a hand-indented block is no longer recognised → a second block is added below it; no text is lost
- A4 [when] after a squash merge the freeze commit is gone, so the command fails → intended: failing beats passing on the wrong commit; re-checking an old task needs its recorded sha
- A5 [which] a mistyped path to a doc-only check file is not detected by `git diff` → not fixed here
- A6 [when] the release is dated today → one line to change if the tag is cut later

## PLAN
strategy: port the installer and seal-command changes from PR #238 without its proof material; the installers are checked against a second, independent line-by-line reading of M1–M4 written in the test
check: cd add-method && python3 -m pytest -q tests/test_keeps_user_text.py tests/test_seal_command.py tests/test_release_4_1_1.py
regression: cd add-method && python3 -m pytest -q
observes: M1 → issues about lost or duplicated guidance text after install · any report → open a `fixes:` task

## CHECKS
- C1 covers: M1, M2, M3 · property · add-method/tests/test_keeps_user_text.py::test_both_installers_match_the_line_model · falsifier: first begin to last end (4.1.0)
- C2 covers: M1, M3 · acceptance · add-method/tests/test_keeps_user_text.py::test_a_rerun_keeps_the_users_text · falsifier: the 4.1.0 installers
- C3 covers: M3 · acceptance · add-method/tests/test_keeps_user_text.py::test_a_mention_in_an_optional_file_is_not_a_block · falsifier: only the writer is fixed
- C4 covers: M4 · acceptance · add-method/tests/test_keeps_user_text.py::test_blank_means_the_same_to_both · falsifier: `strip()` against `trim()`
- C5 covers: M5 · acceptance · add-method/tests/test_seal_command.py::test_seal_command_needs_a_freeze, ::test_passes_an_untouched_seal_and_counts_from_refreeze, ::test_fails_a_silent_edit, ::test_a_mention_is_not_a_freeze · falsifier: 4.1.0's `--grep` command; one that always fails
- C6 covers: M5 · property · add-method/tests/test_seal_command.py::test_agrees_with_the_model_on_random_histories · falsifier: a command that reads commit bodies
- C7 covers: M6 · acceptance · add-method/tests/test_seal_command.py::test_broken_seal_is_a_hard_stop, ::test_every_page_teaches_the_new_command · falsifier: one page or tree left behind
- C8 covers: M7 · acceptance · add-method/tests/test_release_4_1_1.py · falsifier: a bump with no changelog entry for the plugin fix
- C10 covers: M8 · acceptance · add-method/tests/test_release_4_1_1.py::test_the_release_gate_finds_either_launcher · falsifier: a hard-coded npm/cli.js (today), or one that accepts a missing file
- C9 covers: R:SCOPE, R:SMALL · regression · add-method/tests/test_skill_only.py, add-method/tests/test_npm_pip_parity.py · falsifier: a new file in a skill tree, a parser in each twin

## LOG
- refreeze: the local run of the publish gate refused 4.1.1 at the upgrade probe ("npm install omitted launcher"): it looked for npm/cli.js inside the published 4.1.0, which has bin/cli.js. The plugin fix caused it, so the release cannot publish without this; scope grows to the smoke script (M8, C10)

## EVIDENCE
freeze: 02eecae · refreeze: 53999aa · head: fdac606
seal: the new subject-only command on this task → 53999aa, exit 0 (this file and the five check files; test_release_4_1_1.py changed at the refreeze, see LOG)
red at freeze: 31 failed, 5 passed; each red was missing behavior (the shipped command passed with no freeze, both installers differed from the line model). C10 red at refreeze: "npm install omitted launcher"
check: the three task test files → exit 0 · 37 passed
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 239 passed, 2 skipped · `python3 scripts/book_lint.py` → clean · `python3 -m pytest -q ../benchmark/tests` → 557 passed, 16 skipped (run at c69254c; only the smoke script and its check changed since)
release gate: candidate_artifact_smoke.py on freshly built 4.1.1 bytes against the published 4.1.0 → PASS (fresh install, upgrade, both channels); before the refreeze → REFUSED
consumers: S1 → CLAUDE.md, AGENTS.md and the optional pointer files all use the one block lookup · S2 → skill trees, explore.md, the book, GETTING-STARTED, BEYOND-CODE updated; benchmark arms and blog are frozen records, unchanged
residue: security: the slug is the only text placed in the seal pattern and the task author chooses it; the smoke script joins a `bin` path from a package this repo built or published · data: the `.bak` copy is still written before any change · concurrency: unchanged · open, not changed here: personas/build-craftsman.md uses `git log --grep` to orient (not as the seal); A2, A3, A5 stand
probes: published 4.1.0 npm package, re-run on a CLAUDE.md with a stray end marker → 1 of 2 user lines left; 4.1.1 → 2 of 2 · 5 MB unclosed and closed bodies, 20,000 begin markers → under 0.4 s each
lens: none — own cold reread; no security surface
verdict: PASS
