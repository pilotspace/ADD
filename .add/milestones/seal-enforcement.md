---
type: Milestone
title: Move the seal from prose into a tested script
status: done
---
## CARD
goal: the skill's gates are commands a test and CI can hold, not sentences an agent self-attests
why: the second independent review (2026-12-11) found the seal commands broken when run (stubs not committed, status never set, probes inside the seal, no real refreeze filter) and every gate self-attested
mode: direct update at the owner's request ("apply all"); the script's own tests and both suites are the check

## SCOPE
in: skill/add/scripts/seal.sh and its tests; SKILL.md, references, book chapters and guides that state the seal
out: benchmarking the new text; the repo's own CI running `seal.sh audit` (its tasks predate seal.sh and show as LEGACY)

## EXIT
- [x] seal commands fixed: freeze commits stubs, sets status: build, refuses green and import-error red, tags add/<slug>/freeze — tests/test_seal_script.py
- [x] refreezes accountable: re-run red on the freeze's code; dropping a check id or assertions needs --approved-by; check lists every refreeze — tests
- [x] seal survives a squash merge (tag-based, content compare) — test_the_seal_survives_a_squash_merge
- [x] RISK-ACCEPTED → review; only `accept` (a human) moves it to done; audit flags an agent's accept — tests
- [x] floor decided by floor_paths / gives; audit holds floor tasks to a fresh second reader and refute probes; data risk needs rollback: — tests
- [x] consistency: turn budgets count the subagents; Quick lane line accepted by the release rule; Explore findings file; bypass check vs E6 probe; flow: advisor removed; HARD-STOP vs unrunnable split; web-API detail scoped "For an API"
- [x] team: § Team in format.md (branches, tags, acceptance, dependencies, Quick, CI workflow); fixed report shape
- [x] invariants: three trees identical; both installers ship scripts/seal.sh; SKILL.md 2,099 words, 192 lines; add-method suite green; book_lint clean
