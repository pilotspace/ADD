# Persona routing — two builds, 8 amb1 runs each

Task: `.add/tasks/persona-routing.md` (freeze `996132c`). Date: 2026-12-07.

**Bottom line: the routing change made runs consult installed personas more often (2/8 → 5/8 in
both runs), but it did not stop index reads. The index body was printed in 5/8 runs under each
build, the same as the 5/8 baseline. Check C4 (index ≤ 1/8) fails, so the task stays open.**

## Setup

- Workload `amb1`, arm `add-4`, `claude-sonnet-5` at medium effort, 8 reps, `--retries 3`.
- Baseline: `benchmark/runs-8rep` arm `ste` (the shipped skill before this task).
- v1 (`benchmark/runs-routing`): SKILL.md gives the grep, and names the index only when the grep prints nothing. Cost $11.45.
- v2 (`benchmark/runs-evidence`, after `94c32be`): one command,
  `grep … .add/personas/*.md || cat .add/personas-index/use-when.md`. This run also measured task
  evidence-inline. Cost $11.89.
- All 16 runs completed (`status: done`).

## Results

| measure | baseline (ste) | v1 | v2 |
|---|---|---|---|
| index body printed (direct count, below) | 5/8 | 5/8 | 5/8 |
| census `read-personas-index` | 5/8 | 5/8 | 7/8 |
| census `read-personas` | 2/8 | 5/8 | 5/8 |
| mean cost per run | $1.48 | $1.43 | $1.49 |

The census row `read-personas-index` matches the path in a command's text. Under v2 the routing
command itself names the index path, so the census counts every routing grep as an index read
(7/8). The direct count is whether the tool output held the index's first line
(`# Persona routing index`). That is 5/8 under v1 and v2.

## Why the fix missed

v1: the model batched the grep and `cat .add/personas-index/use-when.md` into one orient command,
so "read it only if the grep prints nothing" never applied. v2 moved that condition into the shell
(`||`). But in the v2 runs that printed the index, the model did not run the routing command at
all. It ran `cat .add/personas-index/use-when.md` itself during orient (reps 1, 2, 3, 5, 6). In
reps 2 and 3 it also ran the grep afterwards. So any concrete index path in SKILL.md is read as
"open this file", whatever condition surrounds it.

## What would close it (not done; owner's call)

1. Drop the index path from SKILL.md. Keep it only in `references/personas.md`. This needs a
   `refreeze`: `test_round8_lessons` and C2 pin the literal path in SKILL.md.
2. Or make the installer skip `.add/personas-index/` when personas are installed. Out of this
   task's scope.
3. Or accept the result: the index read rate is unchanged, but persona use rose 2/8 → 5/8.
