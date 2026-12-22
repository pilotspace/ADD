# The `.add/` bundle — ABF-1, maintained by hand

Plain markdown with YAML frontmatter. The files are the state; git is the history and the seal.
You write every file — keep each one short and true. Nothing here is compiled or generated.

```
.add/
  PROJECT.md             goal · invariants · test_cmd — read first, every session
  specs/<lens>.md        domain · system · experience · quality · method
  milestones/<slug>.md
  tasks/<slug>.md        the contract and its evidence
  tasks/<slug>.red       the failing runs — written by seal.sh, never edited
  tasks/<slug>.seal      the sealed paths — written by seal.sh
  tasks/<slug>.findings.md   an explore task's findings, committed as they come
  probes/<slug>/         refute probes, written after the build
  personas/<name>.md     optional expert lenses
```

Slugs are kebab-case and stable: commits and tags refer to them (`freeze(<slug>)`, `verify(<slug>)`,
`add/<slug>/freeze`). `$S` is `sh .claude/skills/add/scripts/seal.sh`; run it with no argument for its usage.

## PROJECT.md

```markdown
---
type: Project
title: <name>
goal: <one line — what this project is for>
invariants:                  # bind every change, Quick included; [] when none yet
  - <a property no change may break>
test_cmd: <the full suite command>
floor_paths: [src/auth/*, migrations/*]   # a task whose scope: touches one is floor work; [] when none
stage: prototype | mvp | production
---
## CARD
goal: <the goal, in plain words>
state: <where things stand — one line, updated at the end of each session>
next: <the next piece of work>
```

## Task

```markdown
---
type: Task
title: <title>
status: direction | build | review | done | dropped
milestone: <slug>            # omit when standalone
kind: feature | fix | refactor | explore | docs | test | data | infra | ui | security | release | integration
risks: [authorization, compatibility]   # failure classes this change could cause; [] when none
scope: [src/auth/session.py, tests/auth/test_session_expiry.py]
gives:
  - S1 POST /sessions -> 201 {id, expires_at}
needs: [tasks/session-store.md#gives]   # surfaces from other tasks this one builds on
fixes: session-store@8be0d44            # only on a successor to an escaped defect (evidence.md §11)
---
## CARD
goal: expired sessions are refused
why: support saw week-old sessions still acting after password resets
out: refresh tokens → task session-refresh; an admin revoke screen → owner decides
done-when: C2, C3 (the refusals)

## RULES
- M1 a session within its lifetime is accepted (from: request)
- R:EXPIRED a session past `expires_at` is refused with 401 "session expired" (from: docs/auth.md)
- R:REVOKED a session issued before the user's last password reset is refused (from: derived: the CARD's why)

## ASSUMPTIONS
- A1 [when] the boundary second is not specified → `expires_at` itself is already expired → one second of access

## PLAN
strategy: compare against a clock port, not the wall clock
check: pytest tests/auth/test_session_expiry.py
regression: pytest
observes: R:EXPIRED → auth_refused_total{reason="expired"} · alert if 0 for 24h after rollout

## CHECKS
- C1 covers: M1 · acceptance · tests/auth/test_session_expiry.py::test_live_session_accepted · falsifier: every session refused
- C2 covers: R:EXPIRED, A1 · acceptance · tests/auth/test_session_expiry.py::test_expired_at_boundary_refused · falsifier: `expires_at < now`
- C3 covers: R:REVOKED · acceptance · tests/auth/test_session_expiry.py::test_pre_reset_session_refused · falsifier: checks expiry only

## LOG
- second reader (fresh subagent): "R:REVOKED may be read as any reset, not the user's own" → held; rule names the user's own reset
- refreeze: C2 aimed at the wrong clock; now uses the injected clock

## EVIDENCE
freeze: 3f2a91c · head: 8be0d44
red: .add/tasks/session-expiry.red → 2 failed on assertions (C2, C3), 1 passed (C1)
seal: `$S check session-expiry` → exit 0 · seal intact · REFREEZE add/session-expiry/refreeze-1 (C2 clock; not loosened)
check: `pytest tests/auth/test_session_expiry.py` → exit 0 · 2 passed
regression: `pytest` → exit 0 · 318 passed
consumers: S1 unchanged → none
residue: security — refusal leaks no session id; concurrency — n/a; architecture — clock port only
probes: `pytest .add/probes/session-expiry/` → 3 passed (now±1ms; reset during a live request)
lens: build=feature-builder · refute=security-reviewer (counter) · found: 0 confirmed, 0 rejected
verdict: PASS
```

- `status:` moves `direction → build` in the freeze commit (`$S freeze`). `$S verify` sets `done` on PASS
  and `review` on RISK-ACCEPTED; only a human moves `review` to `done`, with `$S accept <slug> <name>`. A HARD-STOP leaves it at `build`. `dropped` carries `dropped: <reason>` in the CARD.
- `## EDGES` is optional: `E<n> Given <state> · When <action> · Then <result>` — readable examples.
  A written edge needs a check that covers it.
- `## LOG` is written at Direction (the second reader's findings) and changes after the seal only in a
  `refreeze(<slug>)` commit. `## EVIDENCE` is written once, at verify.
- `<slug>.red` holds the failing runs: the freeze's, then each refreeze's re-run on the freeze's code.
  `$S` appends to it; nobody edits it. `<slug>.seal` lists what `$S check` holds still.
- `rollback:` in PLAN is required when `risks:` names data or a migration (`$S audit` fails without it).
- An explore task (`kind: explore`) carries `## QUESTIONS`, `## BUDGET` and `## FINDINGS` instead of
  RULES/CHECKS — see `explore.md`.

## Milestone

```markdown
---
type: Milestone
title: <title>
status: active | done
---
## CARD
goal: <the outcome that makes this worth doing>
why: <one line>

## SCOPE
In:  <what this milestone covers>
Out: <what it deliberately does not>

## EXIT
- [ ] <a criterion that proves the goal> — evidence: <task slug | sha>

## TASKS
- session-store — sessions persist across restarts
- session-expiry — expired sessions are refused (after: session-store)
```

Tick an EXIT box only with its evidence on the line. `status: done` when every box is ticked.

## Spec — one per lens

```markdown
---
type: Spec
lens: domain | system | experience | quality | method
---
## Now
<what is true today, a few lines>

## Decisions that bind
- D1 <a decision future tasks must follow> (evidence: <sha | task>)

## Deltas
- 2026-09-28 open · <lesson> (evidence: <sha | task>)
```

Lenses: **domain** — the business language and rules · **system** — architecture and interfaces ·
**experience** — users and their journeys · **quality** — tests, reliability, performance ·
**method** — how this team works. A delta is `open`, then `folded` into a decision or `rejected`.
An escaped defect's delta names why the checks missed it and the check that now prevents it.

## Persona

```markdown
---
type: Persona
title: <the lens, in a phrase>
flow: design, verify               # the beats it serves: design (= Direction), build, verify
task-kinds: feature, security
covers-risks: [authorization, secrets]   # failure classes it is good at catching
evidence: [negative-path acceptance, bypass probe]   # what it wants proven
counter-lens: <another persona's file name>          # its orthogonal reader at verify
use-when: <when to load it>
not-when: <when not to>
---
<what this expert checks, prefers and refuses — distilled, not copied>
```

Routing, the counter-lens, `lens:` traces, evals and lifecycle: `personas.md`.

## Team

- **Branches.** One task per branch, `add/<slug>`; two agents never share a task file.
- **Tags.** `$S` tags `add/<slug>/freeze`, `refreeze-<n>`, `verify` and `accepted`. Push them
  (`git push origin 'refs/tags/add/*'`): they survive a squash merge, and `$S check` reads them.
- **Acceptance.** RISK-ACCEPTED leaves `status: review`. The PR's reviewer accepts it with
  `$S accept <slug> <name>`; an `accept(` commit carrying an agent's co-author trailer fails the audit.
- **Dependencies.** Installing to run the checks is fine. A dependency the change keeps is a RULE
  with its source; its lockfile diff and licence go in EVIDENCE.
- **Quick commits** carry their `lane: quick — <why>` line in the commit body; the release rule accepts them.
- **CI.** Run the audit on every pull request; it fails on a broken seal, an unapproved loosening,
  a self-accepted risk, a floor task with no second reader, a high-risk task with no fresh subagent
  (as second reader or refuter) or no refute probes, and a data risk without `rollback:`. A verified task's seal holds from
  freeze to its verify commit; later tasks may change its checks. Tasks frozen before `seal.sh` show as `LEGACY` and are skipped.

```yaml
# .github/workflows/add-audit.yml
name: add-audit
on: pull_request
jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { fetch-depth: 0 }
      - run: git fetch --force origin 'refs/tags/add/*:refs/tags/add/*' || true
      - run: sh .claude/skills/add/scripts/seal.sh audit "origin/${{ github.base_ref }}"
```

## Non-code work

The loop is the same. A check is anything that can fail and be run or read: a lint, link or
spelling script, a schema validator, a rendered-output diff, or a pass/fail rubric scored against
the artifact. Name the mode on the CHECKS line (`script` · `validator` · `rubric`) so a reviewer
knows how it was judged.

## Coming from ADD 3.x

A 3.x bundle reads as-is. Its extra frontmatter (`verified:`, `generated:`, digests), `graph.json`,
`index.md`, `log.md`, `runs/` and `tasks/<slug>.d/` are history: leave them, do not maintain them.
New work uses the shapes above.
