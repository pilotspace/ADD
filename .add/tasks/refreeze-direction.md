---
type: Task
title: Each refreeze says whether the contract got weaker
status: build
milestone: evidence-without-lean
risks: [method-drift, false-assurance]
scope: [add-method/skill/add/, add-method/src/add_method/_bundled/skill/add/, .claude/skills/add/, add-method/tests/test_refreeze_direction.py, add-method/docs/, add-method/CHANGELOG.md, ADD-proof-design.md, .add/]
gives: [S1 the refreeze commit subject `refreeze(<slug>): keeps|weakens — <why>`]
---
## CARD
goal: the reviewer finds every loosened contract without reading every refreeze · why: verify diffs against the latest refreeze, so a PASS says nothing about the contract first sealed
## RULES
- M1 a refreeze commit is labelled `keeps` or `weakens` in its subject (from: ADD-proof-design.md §5; owner approval)
- M2 `keeps` only when RULES and CHECKS still refuse every build they refused before; unsure is `weakens` (from: ADD-proof-design.md §5)
- M3 the report leads with `weakens` refreezes, beside HARD-STOPs and open risks (from: ADD-proof-design.md §5)
- R:SEAL the seal lookup `--grep='freeze(<slug>)'` still finds a labelled refreeze (from: SKILL.md Verify step 1)
- R:BUDGET SKILL.md stays ≤ 200 lines, three trees identical (from: PROJECT.md invariants)
## ASSUMPTIONS
- A1 [which] growing `scope:` alone is `keeps`: the label is about RULES and CHECKS → a scope grab is not flagged by the label → it still shows in the commit
- A2 [which] the design's words were `strengthens` / `weakens-or-unknown`; `keeps` / `weakens` says the same with no label for "equal" → a reader of the design meets two vocabularies → the design is updated here
## PLAN
strategy: guard first; the label lives in the commit subject, an artifact the model must write anyway · check: cd add-method && python3 -m pytest -q tests/test_refreeze_direction.py · regression: cd add-method && python3 -m pytest -q
observes: M1 → share of refreeze commits labelled in the next benchmark run · below half → move or cut it
## CHECKS
- C1 covers: M1, M2 · acceptance · add-method/tests/test_refreeze_direction.py::test_build_asks_for_the_label_and_unsure_is_weakens · falsifier: a doubtful change may be called `keeps`
- C2 covers: M3 · acceptance · add-method/tests/test_refreeze_direction.py::test_the_report_leads_with_weakened_contracts · falsifier: the label exists but never reaches the human
- C3 covers: R:SEAL · acceptance · add-method/tests/test_refreeze_direction.py::test_the_seal_lookup_finds_a_labelled_refreeze · falsifier: a subject the documented git command misses · green at the freeze: it guards a lookup that already works
- C4 covers: R:BUDGET · regression · add-method/tests/test_skill_only.py · falsifier: a 201st line, a drifted tree
