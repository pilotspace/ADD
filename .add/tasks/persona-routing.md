---
type: Task
title: Route the lead persona from installed frontmatter, not the 7,000-word index
status: build
risks: [compatibility, cost]
scope: [.add/tasks/persona-routing.md, add-method/tests/test_persona_routing.py, add-method/tests/test_round8_lessons.py, add-method/skill/add/SKILL.md, add-method/src/add_method/_bundled/skill/add/SKILL.md, .claude/skills/add/SKILL.md, add-method/skill/add/references/personas.md, add-method/src/add_method/_bundled/skill/add/references/personas.md, .claude/skills/add/references/personas.md, add-method/CHANGELOG.md, benchmark/results/2026-12-persona-routing.md, .add/PROJECT.md]
gives: []
---
## CARD
goal: a run with installed personas routes by grepping their frontmatter and never opens the index · why: add-cut-census call #1. The index (6,974 words) was read in 11/21 runs, though every workspace had 9 personas installed. That carries 78k tokens per run, up to 17% of a run's cache reads.

## RULES
- M1 SKILL.md gives one routing command. It prints each installed persona's `flow:` and `covers-risks:` lines, not the persona bodies (from: benchmark/results/2026-12-add-cut-census.md call #1)
- M2 SKILL.md never names the index path. When the routing grep prints nothing, SKILL.md sends the model to `references/personas.md`, and only that reference names `.add/personas-index/use-when.md` (from: owner, 2026-12-09, after C4 failed twice; see LOG)
- M3 On amb1 with 9 installed personas, the index is read in at most 1 of 8 runs. The baseline is 5/8 on the shipped skill and 11/21 over both arms (from: request "fix persona routing")
- R:GROW SKILL.md stays ASD-STE100 valid and at most 2,209 words. The three skill trees stay byte-identical, and `references/personas.md` names the installed index path (from: .add/PROJECT.md invariants; ste100-skill; test_round8_lessons)
- R:LOSE routing still reaches a persona. Installed personas are consulted in at least 4 of 8 runs; the baseline is 2/8 (from: derived: a fix that stops index reads by dropping routing entirely is not a fix)

## ASSUMPTIONS
- A1 [which] Runs read the index because "None in the project" reads as "PROJECT.md lists no personas". In all 7 traced runs, the index read came right after PROJECT.md, with no look at `.add/personas/` → the fix is the wording plus a concrete command → if wrong, M3 fails and the cause is elsewhere (for example the orient listing of `.add/`)
- A2 [which] references/personas.md routing step 2 gets the same command, so the two texts agree → minor cost: one more file in the diff
- A3 [experience] Measured on claude-sonnet-5 at medium effort, amb1 only → transfer to other models and workloads is not proven
- A4 [when] 8 runs is enough to see 5/8 → ≤1/8 (Fisher exact one-sided p ≈ 0.06). It is not enough to see a cost change in planning, which is reported and not gated → a small effect stays unproven

## PLAN
strategy: Replace the Personas-section routing lines in SKILL.md with a grep over `.add/personas/*.md` frontmatter. Name the index only behind "prints nothing". Cut words elsewhere in the section to hold the 2,209 ceiling. Mirror to the three trees, update references/personas.md step 2, then run amb1 at 8 reps and census the runs.
check: `cd add-method && python3 -m pytest -q tests/test_persona_routing.py` + the census of `benchmark/runs-routing` (`python3 -m benchmark.cut_census --runs benchmark/runs-routing`)
regression: the full suite — `cd add-method && python3 -m pytest -q` (STE, skill-only, parity, round8 pins)

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_persona_routing.py::test_route_command_lists_installed_personas · falsifier: a command that greps the wrong field, misses a persona, or cats whole files
- C2 covers: M2 · acceptance · add-method/tests/test_persona_routing.py::test_route_command_prints_nothing_without_personas + ::test_skill_never_names_the_index + ::test_reference_names_the_index_only_when_the_grep_prints_nothing · falsifier: the index path kept in SKILL.md (in the command's `||` or in prose), or the fallback dropped from the reference
- C3 covers: R:GROW · regression · add-method/tests/test_ste100.py + test_skill_only.py + test_round8_lessons.py + test_npm_pip_parity.py · falsifier: the new command added without cutting words, or one tree not mirrored
- C4 covers: M3, R:LOSE · acceptance (behavior) · `python3 -m benchmark.pilot run-all --family amb --arms add-4 --reps 8 --runs-root benchmark/runs-routing-v3 --retries 3`, then `cut_census`: all 8 runs done, read-personas-index ≤ 1/8 (and the index body printed in ≤ 1/8), read-personas ≥ 4/8 · falsifier: a wording change that the model ignores (index still read in most runs)

## LOG
- 2026-12-07 build v1 (`30d3f98`, runs `benchmark/runs-routing`): C4 failed. The index was read in 5/8 runs, because the model batched the grep and the index read into one orient command.
- 2026-12-07 build v2 (`94c32be`, runs `benchmark/runs-evidence`): the fallback moved into the shell (`|| cat …`). C4 failed again: the index body was printed in 5/8 runs. The model ran `cat .add/personas-index/use-when.md` on its own during orient and often skipped the routing command. A concrete path in SKILL.md is read as "open this file", whatever condition surrounds it. Persona use rose 2/8 → 5/8 (R:LOSE held). Details: benchmark/results/2026-12-persona-routing.md.
- 2026-12-09 refreeze, owner's choice: drop the index path from SKILL.md and route a grep that prints nothing through `references/personas.md`. M2, R:GROW and C2 change. `test_round8_lessons.py::test_persona_index_path_resolves` (sealed by lean-bounded-fixes) moves with them: its intent is that the index is always named by its installed path. It now requires that path in `references/personas.md`, and requires SKILL.md to name no index path at all, which is stricter for SKILL.md.

## EVIDENCE
<written once, at verify>
