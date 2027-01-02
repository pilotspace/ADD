# 21 · What changed in 5.0 — migrating from 4.x

[← 20 What changed in 4.0](./20-whats-new-in-4.md) · [Contents](./README.md) · Next: [Appendix C Glossary →](./appendix-c-glossary.md)

---

## In one paragraph

ADD 5.0 names the loop as six beats, **Frame → Direct → Seal → Build → Prove → Ship**, and gives the seal a script,
`seal.sh`, that CI can re-run. It adds security lines to the task file and an evidence ladder that reaches Lean 4
proof checks. There is still no engine and no approval before building. A person now answers each result, in at most three tries.

## What you do

1. Update: `npx @pilotspace/add@latest update` or `pipx run pilotspace-add update`. Your `.add/` files are not touched.
2. To get the three-try loop, add `tries: 3` to `.add/PROJECT.md`. Without it, tasks run as before.
3. Add `gates:` to `.add/PROJECT.md`: your secret scan, static analysis and dependency audit, or `[]`.
4. To have CI check seals, add a job that runs the base branch's `.claude/skills/add/scripts/seal.sh audit <base>`.

## What changes

| 4.x | 5.0 |
|---|---|
| Direction, Build, Verify | Frame, Direct, Seal, Build, Prove, Ship, with tiers T0, T1, T2 |
| freeze, seal check and verdict by git commands | the same commits, made and checked by `seal.sh` |
| fresh run typed into `## EVIDENCE` | `seal.sh prove` runs it, with the `gates:`, and writes it |
| — | `deps:`, `rollback:`, `trust:`, threats as reject rules on T2 |
| — | loosening a sealed check needs a person's approval |
| review after the work | with `tries:`, a person answers each proven result; no fourth try |

Tasks sealed by hand under 4.x keep working. `audit` lists them as `LEGACY` and does not re-check them.

## What it costs

On twelve builds against 4.1, hidden tests tied, a blind review was about a tie, and 5.0 used 1.24x the tokens.
No accuracy gain is shown. Take 5.0 for the seal that a script checks and the security lines.
