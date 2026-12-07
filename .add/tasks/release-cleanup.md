---
type: Task
title: remove unused files and dead code before the release
status: done
kind: refactor
risks: [compatibility]
scope: [ADD-next-enhancement-plan.md, ADD-enhancement-proof.md, add-task-growth-wheel.png, add-milestone-task-lifecycle.png, blog-fast-waste-add-fixes-ai-era-sdlc.md, case-study-ai-proxy-add-in-production.md, archive/drafts-3x/, benchmark/score.py, benchmark/judge.py, benchmark/tests/, add-method/tests/test_release_cleanup.py, .add/tasks/release-cleanup.md]
gives: []
---
## CARD
goal: the release tree carries no file nothing references and no function nothing calls · why: owner request 2026-12-07 "Clean up unused files, codes to release"

## RULES
- M1 the root drops files that nothing in the repo references and that belong to the retired 3.x method: the two 3.x plan documents (they cite `tmp/` files that do not exist) and two unreferenced images (3.1 MB) (from: request; `git grep` of each basename outside itself and archive/ → 0 hits)
- M2 the two unpublished root blog drafts move to `archive/drafts-3x/`, content unchanged except the image link to `add-flow.png`, a file that never existed in history (from: request; derived: authored writing is kept, not deleted)
- M3 every relative link and image in tracked markdown resolves, outside `archive/`, run trees, and the vendored `personas-teacher` corpus (it links upstream folders that are not vendored and is refreshed by a workflow) (from: derived — a deletion must not leave a dangling link)
- M4 dead harness code is removed: `score.read_prior_wm_record` (no caller, no test), `score.authored_prose_paths` and `score._workspace_artifacts` (no caller since bench-harness-fixes M13), `judge.judge_fidelity`, `judge.judge_fidelity_median`, `judge.build_rubric_prompt` (the LLM fidelity judge, retired for probe-based requirement_coverage) — with the tests that exercised only them (from: vulture + `git grep` call graph, 2026-12-07)
- R:LIVE nothing still called is removed: the code-quality judge, `_BASH_WRITE` (interrupt.py), persona_eval, the workload oracles and every add-method script stay (from: same call graph)
- R:SHIP the npm and pip installs are unchanged (from: PROJECT.md invariants)
- R:ARCHIVE archive/add-2x-bundle and archive/add-3x-bundle stay (from: add-method/tests/test_repo_dogfood.py pins them as the record)

## ASSUMPTIONS
- A1 [which] `.impeccable.md` and `.clinerules` stay: tool configuration read by agents outside this repo, not repo files that need a reference → cost if wrong: two small files remain
- A2 [which] `add-method/diagrams/` stays: the image-generation prompts are the source of the README's PNGs → cost if wrong: six small files remain
- A3 [when] M4 waits until ste100-planning-8rep's runs end: that task froze the harness for the duration → cost if wrong: none; the order only
- A4 [which] local run trees (benchmark/runs*, gitignored) are data for the open Explore tasks, not release files: left in place → cost if wrong: disk, not the release

## PLAN
strategy: checks first; root moves and deletes now; dead harness code after the runs; full suites, docs build and both installer parity tests as regression
check: cd add-method && python3 -m pytest -q tests/test_release_cleanup.py ; cd .. && python3 -m pytest -q benchmark/tests/test_release_cleanup_harness.py
regression: (cd add-method && python3 -m pytest -q) && python3 -m pytest -q benchmark/tests && mkdocs build --strict

## CHECKS
- C1 covers: M1, M2 · acceptance · add-method/tests/test_release_cleanup.py::test_root_carries_no_stale_files · falsifier: a draft deleted instead of archived, or a plan document left at the root
- C2 covers: M3 · acceptance · add-method/tests/test_release_cleanup.py::test_relative_links_resolve · falsifier: the moved draft's cross-link or the deleted images still linked
- C3 covers: M4, R:LIVE · acceptance · benchmark/tests/test_release_cleanup_harness.py::test_dead_harness_code_is_gone · falsifier: the code-quality judge removed with the fidelity judge
- C4 covers: R:SHIP, R:ARCHIVE · regression · add-method/tests/test_npm_pip_parity.py + test_repo_dogfood.py · falsifier: an install difference, or the archive touched

## EVIDENCE
- Seal: `git diff c0b2cb1 HEAD` on the contract and both sealed test files is empty.
- C1, C2: `test_release_cleanup.py` passes (root carries no stale files; relative links resolve).
- C3: `test_release_cleanup_harness.py` passes. The dead names are gone. `code_quality_annotation`, `build_code_quality_prompt`, `build_judge_argv`, both `_BASH_WRITE` copies, `compute_ambiguity_detail` and `transcript_prose` remain.
- C4: `test_npm_pip_parity.py` + `test_repo_dogfood.py`: 53 passed, 2 skipped.
- Fresh full runs: benchmark 564 passed, 16 skipped; add-method 205 passed, 2 skipped; `mkdocs build --strict` clean.
- Removed tests (they exercised only the deleted code): `test_authored_artifacts.py` (6), three median tests in `test_judge_median.py`, `test_workspace_artifacts_reads_prose_not_code`. Before: 571 benchmark tests.
- Residue: two `monkeypatch.setattr(..., "judge_fidelity*", raising=False)` guards stay in `test_score.py` and `test_requirement_coverage.py`. They are harmless; they still prove the metric path does not call a judge.
- Verdict: PASS.
