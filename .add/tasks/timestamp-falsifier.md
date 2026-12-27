---
type: Task
title: Acceptance checks send a timestamp as Z and as +00:00, and compare it with the current UTC time
status: done
risks: []
scope: [add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/tests/test_timestamp_falsifier.py, add-method/CHANGELOG.md]
gives: []
---
## CARD
goal: SKILL.md names the two timestamp forms an acceptance check sends and the comparison that breaks on them, inside the word and line budgets
why: goal-ab new arm, 2/8 amb1 runs shipped a timestamp defect their own checks never sent: rep1 refused `+00:00`, rep5 crashed comparing an offset time with a naive now. The rule "with and without an offset" was present and not followed. Owner approved 2026-12-10
out: whether the sentence changes behavior → goal-ab-2 measures it (amb1, 12 runs per arm); a timestamp probe in the oracle → not needed, the amb1 oracle already sends `+00:00`
done-when: C1, C2
## RULES
- M1 the Acceptance checks bullet names both forms, `Z` and `+00:00`, and says to compare the value with the current UTC time (from: request; benchmark/results/2026-12-goal-ab.md)
- M2 the pinned phrase "with and without an offset" stays; SKILL.md stays ≤ 2,100 words and ≤ 192 lines; every sentence passes the STE limits; the three skill trees stay identical (from: add-method/tests/test_skill_only.py:122, test_skill_trim.py, test_ste100.py; PROJECT.md invariants)
## ASSUMPTIONS
- A1 [which] naming concrete forms beats the abstract rule for this model; the abstract rule was present in both goal-ab arms → cost: ~12 words that change nothing; goal-ab-2 shows it
## PLAN
strategy: split the long sentence in two, the second naming the forms · check: `cd add-method && python3 -m pytest -q tests/test_timestamp_falsifier.py` · regression: `cd add-method && python3 -m pytest -q`
## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_timestamp_falsifier.py::test_acceptance_names_both_forms · falsifier: the current text, which says "with and without an offset" and names neither form nor the comparison
- C2 covers: M2 · regression · the full add-method suite (pins, budget, STE, tree identity) with no other test changed · falsifier: a sentence over 25 words, or a text over budget
## LOG
- 2026-12-10 refreeze: scope named `CHANGELOG.md` at the repo root; the changelog is `add-method/CHANGELOG.md` (found at build, b5339e6). Path only, no rule or check changed. The budget cut took two unpinned words ("the session" in Subagents) after a first try hit the pin "installing what is missing in that same command"
## EVIDENCE
verdict: PASS — the text holds on this commit; whether it changes behavior is goal-ab-2's question (CARD out:)
- seal: freeze 407ead4 (`freeze(timestamp-falsifier)`), refreeze at b4698f8; `git diff <refreeze> HEAD -- .add/tasks/timestamp-falsifier.md add-method/tests/test_timestamp_falsifier.py` → empty
- check: `python3 -m pytest -q tests/test_timestamp_falsifier.py` → 1 passed (red at the freeze)
- regression: `cd add-method && python3 -m pytest -q` → 221 passed, 2 skipped: pins, STE, budget (2,100 words, 192 lines, both at the cap), tree identity
- files changed since the freeze: the three SKILL.md trees, add-method/CHANGELOG.md, the task file — all inside the refrozen scope
- residue: SKILL.md now sits exactly at the 2,100-word cap; the next sentence added needs a cut. The CHANGELOG's Unreleased section now opens with "Not adopted yet" (owner, 2026-12-10)
- probes: none — text task; goal-ab-2 is the behavior check
- lens: none — not a floor task
