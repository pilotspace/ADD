---
type: Milestone
title: Rattle's review ideas in ADD, with no new tool
status: active
---
## CARD
goal: the human can see what a green does not cover, which way a contract moved, and that a rule holds across sequences of operations — in any project, with the project's own test command
why: ADD-proof-design.md §3 — six rule-by-rule example checks caught 4 of 9 seeded bugs and a 12-line reference model caught 9; owner approved part A on 2026-12-22 ("Recommended")

## SCOPE
In:  the skill (SKILL.md, references/evidence.md, references/format.md), its guards, the book pages that teach them, CHANGELOG
Out: Lean (parts B and C of ADD-proof-design.md) · a version bump or release · paid benchmark runs without the owner's budget

## EXIT
- [x] every verdict states what its green does not show — evidence: trust-line · 119a70f (stated in the skill and guarded; adherence is the last box)
- [x] every refreeze says whether the contract still refuses all it refused — evidence: refreeze-direction · 119a70f (stated in the skill and guarded; adherence is the last box)
- [x] the skill asks for a `model` check where a rule spans a sequence, with an example that runs — evidence: reference-model · 119a70f (stated in the skill and guarded; adherence is the last box)
- [ ] on fixtures where the plausible build is wrong, the new skill ships fewer false PASSes than 4.1.0, or catches more seeded bugs, at ≤ 1.3× its cost per task; otherwise the `model` check is cut — evidence:

## TASKS
- trust-line — EVIDENCE says what the green does not show
- refreeze-direction — each refreeze is `keeps` or `weakens`
- reference-model — the `model` check for rules that span a sequence
- model-check-yield — measure all three against 4.1.0 (after: the three above; needs the owner's budget)
