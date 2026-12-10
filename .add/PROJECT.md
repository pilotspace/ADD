---
type: Project
title: AIDD-Book
goal: ship ADD as one markdown skill any agent can follow — direction before build, evidence over inspection, a durable bundle — installable as @pilotspace/add / pilotspace-add, with no engine and no lost context across sessions
invariants:
  - the method is skill/add/SKILL.md plus references/{format,explore,evidence,personas}.md — no engine code ships (add-method/tests/test_skill_only.py)
  - the three shipped skill trees are byte-identical (skill/add, src/add_method/_bundled/skill/add, .claude/skills/add)
  - the npm and pip installers produce the same install
  - every version declaration agrees (add-method/tests/test_version_parity.py)
test_cmd: cd add-method && python3 -m pytest -q
stage: mvp
---
## CARD
goal: the method and its book — shipped as a skill, dogfooded on itself
state: on claude/intelligent-mendel-1zepep (PR #236): goal-ab-2 PASS with the sealed answer ADOPT — SKILL.md ships trim + goal block + timestamp sentence (2,100 words, 192 lines); goals bounded 0 → 1.0, observable 0 → 0.92, scope/core/trust/cost within margins at n=12 (benchmark/results/2026-12-goal-ab-2.md). skill-trim PASS. least-privilege-reads open: M3 own_only 4/12 on the dce7d4f text (8/12 inside the adopted text)
next: owner decides least-privilege-reads (refreeze C4 to the adopted text, tighten and rerun, or RISK-ACCEPTED); then review and merge PR #236; no release tag while least-privilege-reads is open
