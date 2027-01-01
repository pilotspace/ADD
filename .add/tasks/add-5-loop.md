---
type: Task
title: what loop should ADD 5 run, with secure SDLC and Lean 4 built in
status: done
kind: explore
risks: [method-drift]
scope: [.add/tasks/add-5-loop.md]
gives: []
---
## CARD
goal: propose a loop that evolves from Direction → Build → Verify, for the owner to approve before any rewrite
why: the owner asked to reanalyze ADD's structure and redesign it around a new loop (SSDLC and Lean 4)

## QUESTIONS
- Q1 Where does today's loop fall short for a secure lifecycle?
- Q2 What loop replaces it, and what does each beat write down?
- Q3 What is taken from PR #236, PR #238 and the proof design branch?

## BUDGET
one session · no change to the skill, and no change to the three unmerged lines

## FINDINGS
Proposal: https://claude.ai/artifact/LH2g9DnUsBbLQSyn2JDLVQ
- Q1 On main the seal check passes when no freeze commit exists (reproduced: `F=$(git log -1 --format=%H --grep='freeze(no-such-slug)')` is empty and `git diff $F HEAD` prints nothing). Also: no threat step, no supply-chain gate, example-only evidence, lessons do not bind later tasks.
- Q2 Frame → Direct → Seal → Build → Prove → Ship, a risk tier T0–T2, escapes and findings feeding the next Direct.
- Q3 Ideas only. #236 and #238 conflict in SKILL.md in a trial merge. Open for the owner: the loop itself, and whether the seal becomes a script (changes the no-engine invariant).

## EVIDENCE
verdict: RISK-ACCEPTED — the owner approved the proposal on 2027-01-01 ("Yes"). The questions were not sealed before the findings, so no freeze commit exists.
