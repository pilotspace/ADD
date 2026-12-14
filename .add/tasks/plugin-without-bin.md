---
type: Task
title: The plugin folder ships no bin/, so claude.ai and Claude Desktop accept the marketplace
status: build
risks: [compatibility]
scope: [add-method/bin/, add-method/npm/, add-method/package.json, add-method/package-lock.json, add-method/tests/, add-method/scripts/candidate_artifact_smoke.py, add-method/src/add_method/_cli.py, add-method/src/add_method/_installer.py, add-method/CHANGELOG.md, .github/workflows/, .add/specs/system.md, .add/PROJECT.md]
gives: [S1 the npm bin entry `add` of @pilotspace/add, S2 the plugin folder add-method/ that .claude-plugin/marketplace.json points at]
---
## CARD
goal: adding `pilotspace/ADD` as a marketplace in Claude Desktop passes validation, and `npx @pilotspace/add` keeps working · why: the desktop "Add marketplace" dialog answers "1 plugin failed validation" (owner, 2026-12-14); `claude plugin validate ./add-method` says claude.ai refuses a plugin with files in bin/

## RULES
- M1 the folder the marketplace entry `add` points at has no `bin/` directory (from: `claude plugin validate ./add-method` — "Claude Code loads plugins with files in bin/, but claude.ai refuses them")
- M2 the npm launcher lives outside `bin/`; `package.json` and `package-lock.json` name the same existing file for the `add` command, and running it installs the skill as before (from: PROJECT.md invariant "the npm and pip installers produce the same install")
- M3 the packed npm tarball carries that launcher and no `bin/` path (derived: a file moved but left out of `files` passes every local test and breaks `npx` for every user)
- R:INVARIANTS the three skill trees stay identical, every version declaration still agrees, no version is bumped (from: PROJECT.md invariants; the owner cuts releases)

## ASSUMPTIONS
- A1 [which] `bin/` is the only thing claude.ai refuses → taken from the local validator, the one refusal it reports; the desktop dialog gives no detail → cost if wrong: a second fix after this one is on the default branch
- A2 [which] the launcher's new home is `add-method/npm/cli.js` → any folder but `bin/` satisfies M1; `npm/` says which installer twin it is → cost if wrong: one rename
- A3 [experience] people who already installed through npm → npm rewrites the command link on the next install; nothing to migrate → cost if wrong: none found
- A4 [which] the READMEs do not yet describe the desktop steps → they are added only after the marketplace is seen to sync from the default branch, so the docs never promise an untested path → cost if wrong: a short delay

## PLAN
strategy: move bin/cli.js to npm/cli.js with `git mv`; point package.json, the lock, the tests, the smoke script and the comments at it
check: cd add-method && python3 -m pytest -q tests/test_plugin_without_bin.py
regression: cd add-method && python3 -m pytest -q
observes: M1 → the "Add marketplace" dialog in Claude Desktop for pilotspace/ADD after merge · any validation error → open a `fixes:` task

## CHECKS
- C1 covers: M1 · acceptance · add-method/tests/test_plugin_without_bin.py::test_the_plugin_folder_has_no_bin_dir · falsifier: the launcher is copied, not moved, or another file lands in bin/
- C2 covers: M2 · acceptance · add-method/tests/test_plugin_without_bin.py::test_the_npm_command_points_at_a_launcher_that_installs · falsifier: the file moves but package.json or the lock still says bin/cli.js
- C3 covers: M3 · acceptance · add-method/tests/test_plugin_without_bin.py::test_the_packed_tarball_carries_the_launcher · falsifier: `files` still lists bin/ and omits the new folder
- C4 covers: R:INVARIANTS · regression · the full suite (test_skill_only, test_version_parity, test_npm_pip_parity) · falsifier: a tree drifts or a version moves

## EVIDENCE
<written once, at verify>
