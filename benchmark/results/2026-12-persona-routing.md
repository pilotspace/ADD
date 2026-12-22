# Persona routing — three builds, 8 amb1 runs each

Task: `.add/tasks/persona-routing.md` (freeze `996132c`). Date: 2026-12-07.

**Bottom line: the third build passes. Once SKILL.md stopped naming the index path, the index was
printed in 1/8 runs (5/8 before), and installed personas were consulted in 5/8 (2/8 before).
Builds v1 and v2 kept the path in SKILL.md behind a condition, and the model read it at orient in
5/8 runs either way.**

## Setup

- Workload `amb1`, arm `add-4`, `claude-sonnet-5` at medium effort, 8 reps, `--retries 3`.
- Baseline: `benchmark/runs-8rep` arm `ste` (the shipped skill before this task).
- v1 (`benchmark/runs-routing`): SKILL.md gives the grep, and names the index only when the grep prints nothing. Cost $11.45.
- v2 (`benchmark/runs-evidence`, after `94c32be`): one command,
  `grep … .add/personas/*.md || cat .add/personas-index/use-when.md`. This run also measured task
  evidence-inline. Cost $11.89.
- v3 (`benchmark/runs-routing-v3`, after refreeze `16652a2` and build `612e7e9`): SKILL.md names no
  index path; a grep that prints nothing routes through `references/personas.md`. Cost $11.25. A
  container restart cut the first batch after rep4; reps 5–7 were run again on the same commit.
- All 24 runs completed (`status: done`).

## Results

| measure | baseline (ste) | v1 | v2 | v3 |
|---|---|---|---|---|
| index body printed (direct count, below) | 5/8 | 5/8 | 5/8 | **1/8** |
| census `read-personas-index` | 5/8 | 5/8 | 7/8 | 1/8 |
| census `read-personas` | 2/8 | 5/8 | 5/8 | 6/8 |
| personas consulted (a body or frontmatter loaded) | 2/8 | 5/8 | 5/8 | 5/8 |
| mean cost per run | $1.48 | $1.43 | $1.49 | $1.41 |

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

## v3: what closed it

The owner chose to drop the index path from SKILL.md (refreeze `16652a2`). The one v3 run that
printed the index (rep0) opened it by its full path with a direct Read, with no routing command
before it. The routing grep itself ran in only 2/8 v3 runs: the other runs consulted personas with
their own Read or `head` loop. So the gain comes from removing the path, not from the command.
The census row `read-personas` counts a bare `ls .add/personas/` (rep2), so it reads 6/8 where 5/8
runs loaded a persona. Mean cost per run did not move beyond noise; n = 8 cannot show the ~70k
tokens saved per avoided index read as a dollar change.
