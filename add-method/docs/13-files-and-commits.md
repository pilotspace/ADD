# 13 · Files and commits

[← 12 The .add/ bundle — ABF-1 format](./12-bundle-format.md) · [Contents](./README.md) · Next: [14 The foundation and the five living specs →](./14-foundation.md)

---

ADD has no commands of its own. Everything it does is a file edit, a git command, or the project's test command. This page is the quick reference: which file each step writes, and which commit records it.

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
| `freeze(<slug>): <goal>` | end of Direction, checks red (`seal.sh freeze`) | the task file (`status: build`), checks, stubs, `<slug>.red`, `<slug>.seal` — tag `add/<slug>/freeze` |
| `refreeze(<slug>): <why>` | the contract was wrong and changed (`seal.sh refreeze`) | the edited task file and checks, the re-run red; `Approved-by:` when it loosens — tag `add/<slug>/refreeze-<n>` |
| *(ordinary commits)* | during Build | code and non-sealed tests, any message style the repo uses |
| `verify(<slug>): <verdict>` | end of Verify (`seal.sh verify`) | the task file with `## EVIDENCE`; `status: done` on PASS, `review` on RISK-ACCEPTED, `build` on HARD-STOP; `.add/probes/<slug>/` |
| `accept(<slug>): <name>` | a human accepts a RISK-ACCEPTED task (`seal.sh accept`) | `status: review → done` |
| `<type>(<scope>): <what>` | a Quick change | the test and the fix; the body carries `lane: quick — <why>` |

An Explore task uses the same `freeze` and `verify` commits; its findings live in `.add/tasks/<slug>.findings.md`, committed as they come.

## The seal check

```bash
sh .claude/skills/add/scripts/seal.sh check <slug>     # exit 0: sealed files unchanged since the last seal point; lists every refreeze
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
