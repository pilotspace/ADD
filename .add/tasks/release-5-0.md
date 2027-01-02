---
type: Task
title: ADD 5.0.0 is ready to tag
status: done
milestone: add-5-loop
kind: release
risks: [compatibility]
scope: [.add/tasks/release-5-0.md, add-method, .claude/skills/add/SKILL.md, mkdocs.yml]
gives: [S1 the published 5.0.0 packages]
---
## CARD
goal: a 5.0.0 candidate that installs fresh and upgrades a 4.1.0 project
why: the user asked to keep going to the 5.0 release; the 4.1.1 tag is skipped, so its fixes ship in 5.0

## RULES
- M1 every version declaration says 5.0.0 (from: request)
- M2 the 5.0.0 changelog entry names what changes for a 4.x user, the 4.1.1 fixes, and that no accuracy gain is shown (from: request · measure-hard)
- M3 the book has a 4.x → 5.0 migration page (from: derived: a major version)

## PLAN
strategy: bump the manifests, fold Unreleased and 4.1.1 into one entry, add one docs page
check: cd add-method && python3 -m pytest -q tests/test_release_5_0.py
regression: cd add-method && python3 -m pytest -q
deps: none
observes: none — a file-only package; breakage shows at install and the publish gate installs it first
rollback: a published version cannot be replaced; ship 5.0.1

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_release_5_0.py::test_5_0_0_is_declared · falsifier: one manifest left behind
- C2 covers: M2 · acceptance · ::test_the_changelog_tells_a_4_x_user_what_changes · falsifier: the 4.1.1 fixes are lost because 4.1.1 never shipped
- C3 covers: M3 · acceptance · ::test_the_book_has_a_migration_page · falsifier: the page exists but no reader can reach it

## LOG
second reader (self): 4.1.1 was never tagged, so its changelog heading would claim a release that does not exist; the test for it pins 4.1.1 in pyproject and must lose that pin. Seals made by hand in 4.x show as LEGACY in audit and are not re-checked.

refreeze not needed: the full suite showed two book headings that tests pin (restored) and the ADD 5 changelog test pinning Unreleased, now pointed at the 5.0.0 entry.

## EVIDENCE
consumers: npm and PyPI installers; publish gate reproduced locally on 5.0.0 with upgrade from 4.1.0 → PASS
residue: compatibility — hand-sealed 4.x tasks show LEGACY and are not re-checked; the 4.1.1 test lost its version pin
probes: upgrade a 4.1.0 install by pip → 5.0.0 skill and seal.sh present, a file under .add/ kept
trust: registry publication and Windows or macOS installs not run; no accuracy gain over 4.1 is shown
lens: self only
verdict: RISK-ACCEPTED
<!-- proof -->
proved: 9df200d6 · 2027-01-02T07:44:20Z
  seal: intact release-5-0 (freeze 65d3a712, last seal point 65d3a712)
  `cd add-method && python3 -m pytest -q tests/test_release_5_0.py` → exit 0 · 3 passed in 0.01s
  `cd add-method && python3 -m pytest -q` → exit 0 · 414 passed, 2 skipped in 280.87s (0:04:40)
  `python3 -m pytest -q benchmark/tests` → exit 0 · 563 passed, 17 skipped in 268.88s (0:04:28)
  gates: none declared
<!-- /proof -->
