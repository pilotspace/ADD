---
type: Task
title: write SKILL.md in ASD-STE100 Simplified Technical English
status: done
kind: docs
risks: [method-drift, compatibility]
scope: [add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/tests/test_ste100.py, add-method/CHANGELOG.md, .add/tasks/ste100-skill.md]
gives: [S1 the shipped skill tree skill/add — same sections, same artifact names, same record fields]
---
## CARD
goal: the model reads SKILL.md every session; write it to the ASD-STE100 writing rules so each instruction is short, active and has one meaning · why: owner request 2026-12-06 "optimize ADD use asd-ste100"; long compound sentences (up to 67 words) hide the instruction inside the clause list

## RULES
- M1 every sentence in SKILL.md prose has at most 25 words (from: ASD-STE100 rule 5.1 descriptive limit; derived: one cap for all prose, see A2)
- M2 every paragraph or list item has at most 6 sentences (from: ASD-STE100 rule 6.6)
- M3 SKILL.md uses none of these non-approved words: via, e.g., i.e., etc, utilize, leverage, whilst, in order to, ensure, should, could, would, might (from: ASD-STE100 dictionary — approved verbs are "can" and "must"; derived: this list is the subset an agent prompt tends to use)
- R:GROWTH the rewrite does not add words: SKILL.md stays at or under 2209 words, its size at 4.1.0 (from: derived — "optimize"; the D5 budget decision in .add/specs/method.md)
- R:INVARIANTS every earlier guard stays green: pinned phrases, the 200-line ceiling, the inline template, three identical trees (from: PROJECT.md invariants; add-method/tests/)

## ASSUMPTIONS
- A1 [which] "optimize ADD" means the hot path SKILL.md only; the four references stay as they are this task → a follow-up task per reference if the owner wants all of them → cost if wrong: one more task each
- A2 [which] one 25-word cap for all prose, not the STE 20-word cap for procedural sentences: telling procedural from descriptive by machine is not reliable → cost if wrong: some imperative sentences stay at 21–25 words
- A3 [which] text in backticks, code blocks, tables and front matter is a technical name, not prose: a backtick span counts as one word → cost if wrong: record templates stay long (they are formats the model copies, not sentences)
- A4 [which] STE wording changes no measured behavior; not re-benchmarked → cost if wrong: SWE-bench resolve rate drifts from 226/300; the owner re-runs the medium-effort benchmark before the next release
- A5 [experience] pinned phrases the guard tests check stay word for word, even where STE would reword them → cost if wrong: a few clauses keep non-STE wording

## PLAN
strategy: a lint test with the STE checks first; rewrite SKILL.md section by section, splitting compound sentences and keeping every pinned phrase; mirror to the two other trees; one CHANGELOG line
check: cd add-method && python3 -m pytest -q tests/test_ste100.py
regression: cd add-method && python3 -m pytest -q

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_ste100.py::test_every_sentence_is_at_most_25_words · falsifier: long sentences joined by semicolons or dashes so the splitter sees short ones (a semicolon does not end a sentence)
- C2 covers: M2 · acceptance · add-method/tests/test_ste100.py::test_every_paragraph_is_at_most_6_sentences · falsifier: the long Quick paragraph cut into short sentences but left as one 10-sentence block
- C3 covers: M3 · acceptance · add-method/tests/test_ste100.py::test_no_unapproved_words · falsifier: "would" and "could" kept in the second-reader and contract-wrong sentences
- C4 covers: R:GROWTH · acceptance · add-method/tests/test_ste100.py::test_no_word_growth · falsifier: each long sentence split by repeating its subject, so the file grows
- C5 covers: R:INVARIANTS · regression · the full suite (test_skill_only, test_tests_for_behavior_only, test_round8_lessons, test_maintainer_intent, test_blind_spots, test_value_final, test_cut_sites_record) · falsifier: a pinned phrase reworded, or one tree not mirrored

## EVIDENCE
freeze: 3492d0a3 · head: 1723838c
seal: git diff 3492d0a3 1723838c -- .add/tasks/ste100-skill.md add-method/tests/test_ste100.py → empty
red at freeze: test_ste100.py → 3 failed (25-word, 6-sentence, unapproved words), 1 passed (growth: 2209 is the ceiling itself)
check: `cd add-method && python3 -m pytest -q tests/test_ste100.py` → exit 0 · 4 passed
regression: `cd add-method && python3 -m pytest -q` → exit 0 · 203 passed, 2 skipped (199 before + 4 new)
consumers: S1 skill tree → three trees byte-identical (cmp, and test_skill_only parity green); npm/pip parity green. Old wording survives only in benchmark/arms/variants/*/SKILL.md — frozen benchmark arms, left as they are
measure: longest prose sentence 67 → 25 words; paragraphs over 6 sentences 1 → 0; should/could/would/might 3 → 0; words 2209 → 2208; lines 200 → 197
residue: docs-only diff — no code, no secrets, no input handling · security clean · concurrency n/a · architecture: same sections, template, artifact names and record fields (pinned-phrase guards green). During build, two guards caught case changes ("Grep every other site", "(3) One command"); both restored to the pinned wording, the guards were not edited
probes: none — docs task; the sealed lint and the 199 earlier guards are the probes
lens: method-steward (budget: line and word ceilings held) · second reader: own cold reread — likeliest wrong reading was "optimize" meaning fewer tokens, covered by R:GROWTH
verdict: RISK-ACCEPTED — A4: the wording change is not re-benchmarked; the SWE-bench Lite 300 medium-effort result (226 vs 215) was measured on the 4.1.0 wording. Owner: maintainer — re-run the medium-effort benchmark before the next release tag
