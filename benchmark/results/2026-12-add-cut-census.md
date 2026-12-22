# ADD control census and cut list

Task: `.add/tasks/add-cut-census.md`. Date: 2026-12-07. Tool: `benchmark/cut_census.py`, tested by
`benchmark/tests/test_cut_census.py`.

A control counts as used only when its **artifact** exists: a field filled, a line written, a
file read, a commit made. Prose that mentions a control never counts.

**Sources:**
- 21 completed benchmark runs on `amb1`: 16 from `runs-8rep` and 5 from `runs-ste100`, both
  skill texts.
- This repo's own 22 closed tasks: the maintainer's dogfooding.

`amb1` is one greenfield task. It cannot exercise Explore, an escaped defect (`fixes:`) or a
multi-task milestone, so a zero there is UNTESTED, not unused.

## Census

| control | SKILL.md | benchmark runs | bundle tasks | carried tokens / run (mean) |
|---|---|---|---|---|
| risks-filled | Direction: risks: | 21/21 | 22/22 |  |
| scope-filled | Direction: scope: | 21/21 | 22/22 |  |
| gives-filled | Direction: gives: | 21/21 | 17/22 |  |
| rule-derived | RULES: derived: | 20/21 | 11/22 |  |
| rule-reject | RULES: R:<CODE> | 21/21 | 20/22 |  |
| assumptions | ASSUMPTIONS | 21/21 | 20/22 |  |
| assumption-dims | ASSUMPTIONS: [dim] sweep | 21/21 | 20/22 |  |
| plan-regression | PLAN: regression: | 21/21 | 20/22 |  |
| checks-falsifier | CHECKS: falsifier on every check | 12/21 | 19/22 |  |
| log | Build: ## LOG (contract change noted) | 9/21 | 11/22 |  |
| evidence-verdict | Verify: verdict | 21/21 | 22/22 |  |
| evidence-consumers | Verify: consumers | 21/21 | 17/22 |  |
| evidence-residue | Verify: residue | 21/21 | 21/22 |  |
| evidence-probes | Verify: probes: | 21/21 | 17/22 |  |
| evidence-lens | Verify: lens: | 19/21 | 19/22 |  |
| observes | Release: observes: | 3/21 | 4/22 |  |
| fixes-link | Learn: escaped defect fixes: | 1/21 | 1/22 |  |
| orient-project | Orient: one command | 21/21 | n/a |  |
| stubs-notimplemented | Turns: NotImplementedError stubs | 18/21 | n/a |  |
| red-before-seal | Seal: checks fail first | 21/21 | n/a |  |
| second-reader | Second reader before the seal | 8/21 | n/a |  |
| subagent | Turns: subagents | 8/21 | n/a |  |
| seal-diff | Verify: seal diff | 21/21 | n/a |  |
| freeze-commit | Seal: freeze commit | 21/21 | 18/22 |  |
| refreeze-commit | Build: refreeze | 9/21 | 4/22 |  |
| verify-commit | Verify: verify commit | 21/21 | 18/22 |  |
| learn-spec-delta | Learn: specs ## Deltas | 0/21 | n/a |  |
| project-card-update | Report: PROJECT.md CARD | 21/21 | n/a |  |
| milestone-file | Milestones | 6/21 | n/a |  |
| task-file | Task file | 21/21 | 22/22 |  |
| report-assumptions | Report: ASSUMPTIONS listed | 18/21 | n/a |  |
| read-ref-format | read references/format.md | 7/21 | n/a | 30,796 |
| read-ref-evidence | read references/evidence.md | 2/21 | n/a | 12,345 |
| read-ref-explore | read references/explore.md | 0/21 | n/a |  |
| read-ref-personas | read references/personas.md | 0/21 | n/a |  |
| read-personas | read .add/personas/ | 5/21 | n/a | 12,210 |
| read-personas-index | read personas-index/ | 11/21 | n/a | 78,241 |

"Carried tokens" counts the tokens of each read (chars / 4) times the API calls that re-read it
afterwards. The persona-index read averages 2.2% of a run's cache-read tokens, with a maximum of
17.3%. The format.md and persona reads stay under 1% on average.

## Calls

**CUT or FIX — recommended, each a separate owner-approved Task:**

| # | control | evidence | call |
|---|---|---|---|
| 1 | reading `personas-index/use-when.md` when personas exist | read in 11/21 runs, though every workspace had 9 starter personas installed. SKILL.md says to read the index only when the project has none. 6,974 words; 78k carried tokens per run (max 17% of a run's cache reads) | **FIX:** route the lead persona by grepping the installed personas' `covers-risks:` frontmatter; keep the index only for a project with no personas |
| 2 | `observes:` (Milestones and release) | 3/21 runs, 4/22 bundle tasks. Every run had a `risks:` task that shipped, so the workload exercises it. It sits in prose, not in the template | **CUT** it from SKILL.md, or **FIX** by moving it into the template's PLAN line. The method.md delta says a rule transfers when it names an artifact the model writes. Recommend CUT: nothing reads it after release |
| 3 | `references/evidence.md` (1,919 words, the largest reference) | read in 2/21 runs, though 21/21 runs declared `risks:`, the rule that routes to it | **FIX:** move the one paragraph that matters (the second kind of evidence per risk class) into SKILL.md's CHECKS bullet; then cut or shrink the file. test_skill_only pins every reference as routed, so this is one Task |
| 4 | `references/personas.md` | 0/21 reads | **CUT** candidate, but SKILL.md routes `lens:` traces and upkeep to it, and maintainer persona upkeep may need it. Merge its routing rule into #1's fix and drop the file |
| 5 | CHECKS "falsifier on every check" | 12/21 runs (57%), bundle 19/22. 8-rep falsifier rate 0.64–0.85 | **FIX**, not cut: the method.md delta says the falsifier is the practice with a measured gain (mutation +0.17/+0.26). Make the template's `falsifier:` slot mandatory per line |
| 6 | second reader before the seal | 8/21 runs read a persona or used a subagent before the seal. The rest record a cold reread, if anything, which no artifact can show | **FIX:** for non-security work it is unobservable; either require a `lens:` line at freeze or drop "your own cold reread" as a stated step |

**KEEP — used in ≥ 50% of the runs that exercise it, or load-bearing:**
- **Direction:** risks / scope / gives, RULES with `R:` and `derived:`, the ASSUMPTIONS `[dim]` sweep, PLAN `regression:`.
- **Seal:** stubs (18/21), red before the seal (21/21), the freeze commit.
- **Verify:** the seal diff and the verify commit (21/21). EVIDENCE verdict, consumers, residue, probes and `lens:` are 19–21/21.
- **Orient and report:** orient, the PROJECT.md CARD update, and the report's ASSUMPTIONS list (18/21).
- **Build:** `## LOG` and `refreeze` (9/21 runs). They are event-driven, written only when the contract changes, which is what they are for.

**UNTESTED by this workload — keep, with the reason:**
- `references/explore.md` (0/21 reads): Explore is used by the maintainer in 3 of 22 bundle tasks.
- `fixes:` (1/21, 1/22): it fires only on an escaped defect.
- Learn `## Deltas` (0/21 runs): no agent run wrote a lesson, but the maintainer keeps 4 open
  deltas in `.add/specs/method.md`. It is a cross-session practice that one-task runs cannot show.
- Milestones (6/21 runs created one unprompted): exercised by multi-task work, not by `amb1`.

## Limits

- One workload, one model (`claude-sonnet-5`, medium effort). A control unused on a one-task
  greenfield run can matter on a brownfield, multi-task or security-floor job.
- Each "cut" above names its evidence and is advice. Cutting from the shipped skill is a later
  Task per item, pinned by test_skill_only.
