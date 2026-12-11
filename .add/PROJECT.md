---
type: Project
title: AIDD-Book
goal: ship ADD as one markdown skill any agent can follow — direction before build, evidence over inspection, a durable bundle — installable as @pilotspace/add / pilotspace-add, with no engine and no lost context across sessions
invariants:
  - the method is skill/add/SKILL.md plus references/{format,explore,evidence,personas}.md and one POSIX script, scripts/seal.sh — no other engine code ships (add-method/tests/test_skill_only.py)
  - the three shipped skill trees are byte-identical (skill/add, src/add_method/_bundled/skill/add, .claude/skills/add)
  - the npm and pip installers produce the same install
  - every version declaration agrees (add-method/tests/test_version_parity.py)
test_cmd: cd add-method && python3 -m pytest -q
floor_paths: [add-method/skill/add/scripts/*, add-method/src/add_method/_installer.py, add-method/bin/cli.js]
stage: mvp
---
## CARD
goal: the method and its book — shipped as a skill, dogfooded on itself
state: on claude/intelligent-mendel-1zepep (PR #236): goal-ab-2 PASS with the sealed answer ADOPT — SKILL.md ships trim + goal block + timestamp sentence (2,100 words, 192 lines); goals bounded 0 → 1.0, observable 0 → 0.92, scope/core/trust/cost within margins at n=12 (benchmark/results/2026-12-goal-ab-2.md). skill-trim PASS. least-privilege-reads PASS on the adopted text after an owner refreeze (own_only 8/12; 8/20 on dce7d4f)
next: (seal-enforcement done: seal.sh freeze/refreeze/check/verify/accept/audit, 16 script tests; skill-review-fixes done: red run kept, refreezes listed, RISK-ACCEPTED → review, fresh second reader; fixture-isolation PASS: wm2 fixture refreezes 4/6 → 1/6, cost −21%; read-scope-source dropped after a red run: label fixed, own_only still 8/12, room waitlist over-narrowed 2/12; its meter benchmark/list_scope_source.py kept) review and merge PR #236; then tag a release (every task since the last tag ends in a PASS verify); optional: a second brownfield workload for the goal block, wm2 cost (+14%), a second model
