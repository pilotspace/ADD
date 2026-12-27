---
type: Milestone
title: Close the trust gaps an independent review found in the skill
status: done
---
## CARD
goal: the skill's own controls can no longer be passed by the agent alone
why: an independent review (2026-12-11) found the red run unrecorded, refreezes resetting the seal,
self-granted RISK-ACCEPTED, a same-mind second reader, and template drift between SKILL.md and references
mode: direct update at the owner's request ("skip ADD"); no per-task freeze/verify, the suites are the check

## SCOPE
in: SKILL.md and references (format, evidence, explore, personas), in all three skill trees
out: squash-merge trail (review item 6); renumbering evidence.md's C1–C12 (pinned by tests); explore FINDINGS kept uncommitted until verify

## EXIT
- [x] 1 red run recorded: the seal writes `.add/tasks/<slug>.red` and commits it; checks must fail on an assertion or the stub, never an import error; `red:` in the EVIDENCE example
- [x] 2 refreezes accountable: the seal diff starts at the first `^freeze(`; changes may come only from `refreeze(` commits; each is listed in EVIDENCE and the report; one that drops or loosens a check caps the verdict at RISK-ACCEPTED
- [x] 3 RISK-ACCEPTED sets `status: review`; only its human owner moves it to `done`; Orient lists `review`; the tag rule needs `status: done`
- [x] 4 second reader on floor work is a fresh subagent with findings pasted under LOG; refute runs for security work or any `risks:`; a self reread is labelled `lens: self (not independent)`
- [x] 5 consistency: `kind:` in the SKILL.md template; `sensitivity:` removed; the `A2 [who] n/a` example removed; LOG rule matches practice; "beat" defined; six dims read as one list
- [x] invariants: three trees identical; SKILL.md 2,099 words, 188 lines; add-method 223 passed, 2 skipped; benchmark 637 passed, 16 skipped

## TASKS
direct edits, one commit
