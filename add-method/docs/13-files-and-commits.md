# 13 · Files and commits

[← 12 The .add/ bundle — ABF-1 format](./12-bundle-format.md) · [Contents](./README.md) · Next: [14 The foundation and the five living specs →](./14-foundation.md)

---

ADD has no engine. Everything it does is a file edit, a git command, the project's test command, or the one seal script. This page is the quick reference: which file each step writes, and which commit records it.

## Orient

| step | how |
|---|---|
| read the project | `.add/PROJECT.md` — `goal:`, `invariants:`, `test_cmd:`, and the CARD's `state:`/`next:` |
| find open work | `grep -lE '^status: (direction\|build\|active)' .add/tasks/*.md .add/milestones/*.md` |
| recent history | `git log --oneline -15` |
| one task's history | `git log --oneline --grep='(<slug>)'` |

In Claude Code, `/add status` asks the skill to do the above and summarize.

## The commits the method writes

| commit message | when | what it contains |
|---|---|---|
| `freeze(<slug>): <goal>` | Seal, checks red | the task file (`status: build`) and every check file named in CHECKS — the seal |
| `refreeze(<slug>): <why>` | the contract was wrong and changed | the edited task file and checks, with the reason under `## LOG` |
| *(ordinary commits)* | during Build | code and non-sealed tests, any message style the repo uses |
| `verify(<slug>): <verdict>` | end of Prove | the task file with `## EVIDENCE` written and `status: done` (or `build` on a `HARD-STOP`) |
| `<type>(<scope>): <what>` | a Quick change | the test and the fix, with a one-line why |

An Explore task uses the same `freeze` and `verify` commits; its `## FINDINGS` are committed with the verify commit.

## The seal script

`scripts/seal.sh` ships beside the skill. It is POSIX sh and git; `S="sh .claude/skills/add/scripts/seal.sh"`.

| command | what it does | it refuses |
|---|---|---|
| `$S freeze <slug> '<check>' <check files...> -- <stubs...>` | runs the checks red, commits and tags `freeze(<slug>)` | a green or unrunnable check; a floor task with no second reader |
| `$S refreeze <slug> '<check>' '<keeps or weakens> — <why>' <files...>` | re-proves red and re-seals | a loosening with no `--approved-by` |
| `$S check <slug>` | compares the sealed files with the last seal point | a changed sealed file |
| `$S prove <slug> '<check>' '<regression>'` | checks the seal, runs the commands and `gates:`, writes `## EVIDENCE` | uncommitted or hidden files |
| `$S feedback <slug> accept` (or `again`) ` <person> '<words>'` | records a person's answer to a proven try, commits `try(<slug>)` | an unproven try, a second answer to it, a fourth try, a proxy |
| `$S verify <slug> PASS` (or `RISK-ACCEPTED`, `HARD-STOP`) | commits the verdict | a pass after a refused proof, with a broken seal, or with no `accept` when `tries:` is set |
| `$S audit <base>` | re-checks every task on a branch, for CI | a broken seal, a high-risk task with no reader, a loosening no person approved |

Exit codes: 0 fine, 1 wrong usage, 2 refused, 3 seal broken. The script stops shortcuts, not a hostile author. Push the `add/<slug>/*` tags if you squash merge, or old seals cannot be re-checked.

## The seal check by hand

```bash
F=$(git log --format='%H %s' | grep -m1 -E '^[^ ]+ (re)?freeze\(<slug>\):' | cut -d' ' -f1)     # newest freeze or refreeze, by subject only
test -n "$F" && git diff --exit-code $F HEAD -- .add/tasks/<slug>.md <check files>   # must exit 0
```

## The fresh run

On a clean tree (`git status` shows nothing), run the task's `check:` command, then its `regression:` command, and record each as `` `<command>` → exit <code> · <counts> `` in `## EVIDENCE`.

## Which file holds what

| you want | it is in |
|---|---|
| the project's goal and invariants | `.add/PROJECT.md` |
| what a task must do and refuse | the task file, `## RULES` |
| what the agent guessed | the task file, `## ASSUMPTIONS` |
| why the contract changed | the task file, `## LOG`, and the `refreeze` commit |
| whether it was verified, and on what | the task file, `## EVIDENCE`, and the `verify` commit |
| what a milestone must prove | the milestone file, `## EXIT` |
| decisions every task must follow | `.add/specs/<lens>.md`, `## Decisions that bind` |
| lessons not yet settled | `.add/specs/<lens>.md`, `## Deltas` |
| an expert lens | `.add/personas/<name>.md` |
