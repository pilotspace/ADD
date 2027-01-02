---
type: Task
title: the book and front pages teach the six-beat loop
status: done
milestone: add-5-loop
kind: docs
risks: [false-assurance]
scope: [.add/tasks/book-six-beats.md, add-method/docs, add-method/tests/book, add-method/README.md, add-method/GETTING-STARTED.md, add-method/BEYOND-CODE.md, add-method/package.json, add-method/.claude-plugin/plugin.json, add-method/CHANGELOG.md, README.md, mkdocs.yml]
gives: []
---
## CARD
goal: a reader learns the loop the skill on main actually runs
why: ADD 5 is merged and the book still teaches Direction, Build, Verify

## RULES
- M1 the loop is taught as Frame, Direct, Seal, Build, Prove, Ship, with tiers T0 T1 T2 (from: SKILL.md)
- M2 the seal script, `prove`, `gates:` and `trust:` are documented (from: SKILL.md, scripts/seal.sh)
- R:PREMATURE the book must say which version it describes, so a 4.1 user is not misled (from: derived: pages publish from main before the tag)
- R:OLD no current page still teaches three beats; release history keeps its wording (from: request)

## ASSUMPTIONS
- A1 [which] chapter filenames → kept, titles change → external links keep working
- A2 [which] blog posts, RELEASES, CHANGELOG and chapter 20 → history, unchanged → they describe the version they shipped

## PLAN
strategy: retitle the Part II chapters and rewrite their loop text; edit reference pages in place
check: cd add-method && python3 -m pytest -q tests/book/test_book_loop.py
regression: cd add-method && python3 -m pytest -q
deps: none

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/book/test_book_loop.py::test_the_loop_chapter_names_six_beats_and_tiers · falsifier: only the heading changes
- C2 covers: M2 · acceptance · ::test_the_seal_script_and_new_fields_are_documented · falsifier: the beats are renamed but the script is not taught
- C3 covers: R:PREMATURE · acceptance · ::test_the_book_says_which_version_it_describes · falsifier: no version note
- C4 covers: R:OLD · acceptance · ::test_no_current_page_teaches_three_beats · falsifier: a front page is missed

## LOG
refreeze: the user asked to release 5.0, so the note names 5.0 instead of saying "not yet released".
second reader (self): phrase checks cannot tell whether the prose is right; each changed claim is read against SKILL.md by hand. The release note must come out when 5.0 ships.

## EVIDENCE
consumers: the Pages site publishes docs/ from main
residue: phrase checks cannot tell whether prose is right; claims were read against SKILL.md by hand
probes: none — documentation
trust: no reader outside this session has reviewed the prose
lens: self only
verdict: PASS
<!-- proof -->
proved: 1831550a · 2027-01-02T07:39:27Z
  REFREEZE add/book-six-beats/refreeze-1: refreeze(book-six-beats): weakens — release 5.0: the note names the version
  seal: intact book-six-beats (freeze b6ecf079, last seal point f40ffa82)
  `cd add-method && python3 -m pytest -q tests/book/test_book_loop.py` → exit 0 · 4 passed in 0.02s
  gates: none declared
<!-- /proof -->
