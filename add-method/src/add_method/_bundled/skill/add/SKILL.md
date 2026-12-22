---
name: add
description: >-
  AI work a human can trust without watching every step: direction first (rules, assumptions, failing
  checks sealed in git), build to green, then evidence for review. Use when a repo has `.add/`, the user
  says "add", "/add", "start a task", "specify this" or "ADD method", asks for ADD status, or wants
  spec- and tests-first rigor with proof before merge. Not for routine edits unless asked.
user-invocable: true
category: workflows
keywords: [add, aidd, ai-driven-development, spec-first, tdd, contract, evidence, task, explore, persona]
argument-hint: "<describe the change or goal> | status"
license: MIT
metadata: { author: add, version: "4.1.0", format: ABF-1 }
---

# ADD — direction · evidence · a durable bundle

## Orient — every session, first, in one command

`cat .add/PROJECT.md; grep -lsE '^status: (direction|build|review|active)' .add/tasks/*.md .add/milestones/*.md; git log --oneline -15`
— `goal:`, `invariants:` (they bind every change), `test_cmd:` and the open work. Resume an open task at
its `status:`, else size the request. No `.add/` yet → create `PROJECT.md` and empty `specs/ milestones/ tasks/` (`references/format.md`).

## Turns — the real cost

Each turn re-reads the context: cut round-trips, never steps. `$S` is
`sh .claude/skills/add/scripts/seal.sh` (or `~/.claude/skills/add/…`).
- **Direction = three turns**, plus the second reader on floor work. (1) One command reads what the task
  touches, finds how the tests run, installing what is missing in that same command. (2) The task file,
  its tests, and stubs that fail when called, as parallel writes in one message. (3) `$S freeze <slug> '<check>' <check files> -- <stubs>` makes the `freeze(<slug>)` commit.
- **Build:** several files per turn, checks once per batch. **Verify = two turns**, plus the refuter on
  high-risk work: `$S check <slug>`, `check:`, `regression:` and consumers' tests in one command; then `## EVIDENCE` and `$S verify`.
- **Subagents:** one per beat, foreground (`run_in_background: false`); never wait on a wakeup. Bare `$S` prints usage; never read it.

## Size the work — you route and go

| the request | lane | what persists |
|---|---|---|
| mechanical, or a small behavior: ≤3 adjacent files, one sitting, no unknowns | **Quick** | one commit; a test when behavior changes |
| one behavior worth a written contract | **Task** | `.add/tasks/<slug>.md` + its commits |
| the answer IS the deliverable — investigate · evaluate · research | **Explore** (`references/explore.md`) | the task's `## FINDINGS` |
| a theme, or more than one task | **Milestone** | `.add/milestones/<slug>.md` + its tasks |

**Floor:** work on security · data · architecture is at least a Task — never Quick. So is one
that changes the shape of a surface other code consumes (signature, return, status, format), or touches
a path in PROJECT.md `floor_paths:`. A fix that restores intended behavior without changing its shape
is not. When in doubt, size up.

**Quick:** read the nearest tests and sibling code, then grep every other site that calls or emits what you change. The fix keeps their conventions (inputs not mutated, parallel paths consistent, the neighbours' pattern), so the fix the request literally suggests can be wrong.

A change to behavior (a bug fix, a new case) gets a test. Use the request's own example and a falsifier, the case the likeliest wrong fix passes (non-code: the check that fits); watch it fail, then pass. No new behavior (a typo, a rename, docs, a config value, an already-failing test) needs no new test. Either way run the suite, review your diff.

No suite runs? Run the request's repro as written, else import every file you touched and trace its inputs. The last lines of your reply (and any commit body): `lane: quick — <why>` · `intent: <convention → how the fix keeps it>` · `red→green: <test>` or `test: none — <what covers it>` · `suite: <cmd> → <result>` (or `suite: unavailable — <why> · ran: <what>`). Floor touched, or a check to weaken? It is a Task now. A security issue you pass by stays out of the diff and leads the report: HARD-STOP.

## The task loop — Direction → Build → Verify

### 1 · Direction — write the contract, watch it fail, seal it

Ground first: read the code the task touches, its nearest tests, and `## Decisions that bind` in `.add/specs/`.
Name `risks:`, the failure classes the task can cause (authorization, data loss, concurrency …);
they pick the persona, evidence and residue lenses. Write `.add/tasks/<slug>.md`:

```markdown
---
type: Task
title: <title>
kind: feature | fix | explore …
status: direction
risks: [<failure classes this change can cause>]
scope: [<paths you may touch>]
gives: [S1 <a surface other code will depend on>]
---
## CARD
goal: <one outcome, true when done>
why: <the need it serves>
out: <what the request leaves for later → where it goes> | none — <why>
done-when: <check ids, or a measured threshold>
## RULES
- M1 <what it must do> (from: request | <file> | <spec> | derived: <why>)
- R:<CODE> <what it must refuse> (from: …)
## ASSUMPTIONS
- A1 [<dim>] <what is not said> → <reading taken> → <cost if wrong>
## PLAN
strategy: <how> · check: <this task's tests> · regression: <the full suite | affected: <cmd> — why>
observes: <rule> → <signal> · <threshold> · <action> | none — <why>
rollback: <how to undo it>   # required when risks: has data
## CHECKS
- C1 covers: M1 · acceptance · <test id> · falsifier: <the plausible wrong build it fails>
## EVIDENCE
<written once, at verify>
```

- **CARD** — `goal:` is one outcome, true when done; two outcomes are two tasks. `out:` names what
  the request leaves for later; build none of it. Each `done-when:` item is a check id or a threshold.
- **RULES** — what you were told or what code and specs require, with its source; an inferred rule is `derived:`.
- **ASSUMPTIONS** — every real silence you had to fill, one per line; a dimension the request settles
  gets no line. `- none — <why>` is valid. Sweep each public surface on six dims: *who* may act or see ·
  *which* cases are in · *when* (boundaries inclusive?) · *absent* values · *order* ·
  *experience*. A silent *who* gets the least-privilege reading:
  only the owner acts on a record or sees it, and an unscoped list returns the caller's own.
  Widening later is safe; narrowing breaks callers.
- **CHECKS** — at least one per Must and Reject: every RULES id appears on some `covers:` line. Its
  falsifier is the likeliest build that looks right but breaks the rule: an off-by-one boundary, the
  wrong actor, a missing filter. The check must fail it.
- **Acceptance checks** go through the public interface, in their own files. Send inputs the way a real caller
  sends them, in every form the spec allows. For an API: timestamps go with and without an offset (`Z`, `+00:00`),
  compared with the current UTC time. Expect malformed or wrong-typed input refused, never a crash: the
  body itself (not JSON, `null`, a list) and each field. Each check makes its own data: a new rule never
  breaks an old fixture.
- A `risks:` rule gets a second check of another kind, named in its kind slot. By risk: authorization →
  a bypass probe · data → a migrate–rollback round trip · `gives:` → consumer tests · concurrency → a
  stress probe. One kind only → say so as an ASSUMPTION (`references/evidence.md`).

**Second reader — every floor task.** One mind wrote rule, check and code; all three can agree and be wrong.
Before the seal, reread only the request and task file with the counter-lens (§ Personas). Name the likeliest
wrong readings of RULES and ASSUMPTIONS, fix what holds, log `second reader (self): …`. High-risk work (`risks:`
names security, authorization, privacy, data loss or migration) needs one fresh subagent, here or at Refute.

**Seal:** the checks **must fail because the behavior is absent**, on an assertion or the stub. `$S freeze`
refuses a green run or an import error. It keeps the run in `<slug>.red`, sets `status: build` and tags `add/<slug>/freeze`.

### 2 · Build — code to green, inside the lines

1. **Never edit a sealed check or the contract to get green.**
2. **Never move a `gives:` surface silently.** Internals are free.
3. **Stay inside `scope:`, and out of `out:`.** Needing more means the plan was wrong.

Contract wrong (a goal, rule, check, scope or risk)? Edit the task file and checks, note why under `## LOG`,
then `$S refreeze <slug> '<check>' '<why>' <changed checks>`. It re-runs them red on the freeze's code.
Dropping a check or assertions needs `--approved-by <the human who agreed>`. Other tests are yours to change.

### 3 · Verify — trust evidence, not the diff

1. **Seal intact:** `$S check <slug>` exits 0 and lists every refreeze; name each in EVIDENCE.
2. **Fresh green:** run `check:` and `regression:` on the clean committed tree. A check you cannot run is
   not green: record the Quick fallback; the verdict is RISK-ACCEPTED.
3. **Consumers:** a changed `gives:` surface → `git grep` its users, run their tests; a broken one blocks PASS.
4. **Residue** — what passing tests cannot show: read the diff for **security** (authz, injection, secrets,
   unsafe input) · **concurrency** · **architecture** · each `risks:` lens (`references/evidence.md`).
5. **Refute** — High-risk work, Security work included: the counter-lens reads the task file. Log
   `refuter (fresh subagent): …`; `(self)` if the second reader was fresh. Write 1–3 executable probes from the
   frozen rules into `.add/probes/<slug>/`: new values, composed rules, implied boundaries. Record each output. A break: rebuild or refreeze. Other tasks: `probes: none — <why>`, or yours.
6. **Verdict** — one, in `## EVIDENCE`: freeze and head sha, commands, exit codes, counts, consumers,
   residue, probes, `lens:` (who looked, what they caught; or `none — why`).
   - `PASS` — seal intact, fresh green, consumers green, residue clean, each `done-when:` answered. PASS means every declared
     check held on this exact commit — not that the code is right in production.
   - `RISK-ACCEPTED` — a known non-security risk, with its reason; the PR's reviewer owns it.
   - `HARD-STOP` — a security finding, or a green that will not reproduce. It stays open, leads
     your report; retry only after `refreeze(<slug>): <finding>`.

   `$S verify <slug> <verdict>` commits it: PASS → `status: done`, RISK-ACCEPTED → `status: review`.
   Only a human runs `$S accept <slug> <name>`; never run it yourself.

### 4 · Learn — close the loop

A lesson goes to `.add/specs/<lens>.md` `## Deltas` with evidence; one that holds later → `## Decisions that bind`. **An escaped defect** opens a new
task, `fixes: <old slug>@<verify sha>`; never edit the closed task. It closes with a reproducing check,
why the old checks missed it, and a bound prevention. Else a named owner accepts the risk until a date.
A control or persona with zero yield is a `method` delta: cut or fix it.

## Milestones and release

A theme becomes `.add/milestones/<slug>.md`: CARD · SCOPE (in/out) · EXIT (checkbox criteria that prove
the goal) · TASKS. Done when every EXIT box has evidence, not when its tasks are.
Tag only a commit whose tasks since the last tag sit at `status: done`, each with its `verify(` commit; other commits carry `lane: quick`.

**Team:** one branch per task; push the `add/<slug>/*` tags so a squash merge keeps the seal; CI runs
`$S audit origin/main`. Setup: `references/format.md` § Team.

## Report — the human's review

End every session with this summary, also in the PR body. First HARD-STOPs, `review` tasks with their risk,
and refreezes with what each changed. Then per task: goal, verdict, freeze sha, and five ASSUMPTIONS or
`derived:` rules, **costliest if wrong first**; link the rest. Update PROJECT.md's CARD.

## Personas — lenses that pick what must be proven

One command routes: `grep -H -E '^(flow|covers-risks|counter-lens):' .add/personas/*.md`.
Lead = best fit on beat and `risks:`; add one only for a risk it leaves bare. The grep prints
nothing → `references/personas.md`; none fits → proceed. The second reader and refuter load the
lead's `counter-lens:`. A persona never lowers a rule.

## Non-negotiable rules

<constraints>
1. **Direction before build:** no production code until RULES · ASSUMPTIONS · CHECKS fail right.
2. **Evidence, not inspection:** trust checks you ran on the committed tree, and the residue you read.
3. **Never weaken a sealed check or edit the contract to pass;** changed intent is a visible `refreeze`.
4. **No silent outcomes:** a verdict for every task, a written line for every guess.
5. **The bundle tells the truth:** current `status:`, no run you did not do, no closed task rewritten.
6. **`invariants:` bind every change**, Quick included.
</constraints>
