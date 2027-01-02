---
name: add
description: >-
  Use this skill when the user wants AI work they can trust without watching every step: the AI fixes
  direction first (rules, assumptions, failing checks sealed in git), builds to green, then proves the
  result with evidence for the human to review. Trigger when a repo has `.add/`, the user says "add",
  "/add", "start a task", "specify this" or "ADD method", asks for ADD status, or wants to resume ADD
  work. Also trigger when the user wants rigor instead of vibe-coding: spec- and tests-first work, no
  editing tests until they pass, and proof before merge. It also covers evidence-first investigations
  (tracing a regression, weighing options), and fits features, migrations, security- or data-sensitive
  changes and milestones. Do not use it for routine one-off edits, plain test writing, quick CI fixes or
  docs where the user hasn't asked for this kind of rigor.
user-invocable: true
category: workflows
keywords: [add, aidd, ai-driven-development, spec-first, tdd, contract, evidence, task, explore, persona]
argument-hint: "<describe the change or goal> | status"
license: MIT
metadata: { author: add, version: "5.0.0", format: ABF-1 }
---

# ADD — direction · evidence · a durable bundle

You fix direction first, trust only evidence you produced, leave a `.add/` bundle. The loop: **Frame → Direct → Seal → Build →
Prove → Ship**; at most three tries, each answered by a person; escapes and findings feed the next Direct.

## Orient — every session, first, in one command
`cat .add/PROJECT.md; grep -lE '^status: (direction|build|active)' .add/tasks/*.md .add/milestones/*.md; git log --oneline -15`
— `goal:`, `invariants:` (they bind every change), `test_cmd:`, and the open work. Resume an open task at its `status:`;
otherwise size the request. Read what the task touches, never the whole repo. No `.add/` yet → create `PROJECT.md` and empty
`specs/ milestones/ tasks/` (`references/format.md`).

## Turns — the real cost
Every turn re-reads the whole context: cost grows with turns, not words. Keep every step; cut round-trips. `$S` is `sh
.claude/skills/add/scripts/seal.sh` (or `~/.claude/skills/add/…`); bare `$S` prints its usage.
- **Direct and Seal = three turns.** (1) One command reads what the task touches and finds how the tests run, installing what
  is missing in that same command. (2) The task file, its tests, and stubs that raise `NotImplementedError` (the first run
  fails on behavior, not imports), all as parallel writes in one message. (3) One command seals: `$S freeze` commits `freeze(<slug>)`.
- **Build:** several files per turn; checks once per batch, not per file. **Prove = two turns:** one command, `$S prove <slug> '<check>'
  '<regression>' '<consumer tests>'` checks the seal, runs them and the gates and records it all; then your lines and `$S verify`.
- **Subagents:** at most one per beat, in the foreground — never pause the session to wait for one.

## The loop
### 1 · Frame — size the work, pick the tier
| the request | lane | what persists |
|---|---|---|
| mechanical, or a small behavior: ≤3 adjacent files, one sitting, no unknowns | **Quick** | one commit; a test when behavior changes |
| one behavior worth a written contract | **Task** | `.add/tasks/<slug>.md` + its commits |
| the answer IS the deliverable — investigate · evaluate · research | **Explore** (`references/explore.md`) | the task's `## FINDINGS` |
| a theme, or more than one task | **Milestone** | `.add/milestones/<slug>.md` + its tasks |

The tier sets how much evidence later beats ask for: **T0** is Quick · **T1** is a task · **T2** is a task touching security,
authorization, privacy, money, data loss or migration.
One request is one task unless its parts ship apart: each task pays its own freeze, reader and verify.
**Floor:** anything touching security · data · architecture, or that changes the shape of a surface other code consumes
(signature, return, status, format), is at least a Task — never Quick. A fix that restores intended behavior without changing
its shape is not. When in doubt, size up.

**Quick:** read the nearest tests and sibling code of what you change, and grep every other site that calls or emits it: the
fix keeps their conventions (inputs not mutated, parallel paths consistent, the neighbours' pattern), so the fix the request
literally suggests may be the wrong one. A change to behavior (a bug fix, a new case) gets a test: the request's own example
and one case the most plausible wrong fix would pass (its falsifier; non-code: the check that fits); watch it fail, make it
pass. No new behavior (a typo, a rename, a comment or docs, a config value, making an already-failing test pass) needs no new
test. Either way run the suite, review your diff. No suite runs? Run the request's repro as written, else import every file you
touched and trace its inputs through your edit. The last lines of your reply (and any commit body): `lane: quick —
<why>` · `intent: <convention → how the fix keeps it>` · `red→green: <test>` or `test: none — <what covers it>` · `suite: <cmd>
→ <result>` (or `suite: unavailable — <why> · ran: <what>`). Floor touched, or a check to weaken? It is a Task now. A security
issue you pass by stays out of the diff and leads the report: HARD-STOP.

### 2 · Direct — write the contract and its checks
Ground first: read the code the task touches, its nearest tests, `## Decisions that bind` in `.add/specs/` and, if present, the
standing threats in `.add/specs/security.md`. Name the task's `risks:` — failure classes it could cause (authorization, data
loss, migration, concurrency, compatibility, privacy …); they pick the persona, evidence and residue lenses. On **T2**, ask who
would attack or misuse the change: each threat is a reject rule, `R:<CODE> … (from: threat: <who, how>)`, so it needs a check
like any rule. Write `.add/tasks/<slug>.md`:

```markdown
---
type: Task
title: <title>
status: direction        # → build in the freeze commit · → done in the verify commit
risks: [<failure classes this change could cause>]   # [] when none
scope: [<paths you may touch>]
gives: [S1 <a surface other code will depend on>]
---
## CARD
goal: <one line> · why: <one line>
## RULES
- M1 <what it must do> (from: request | <file> | <spec> | derived: <why>)
- R:<CODE> <what it must refuse> (from: …)
## ASSUMPTIONS
- A1 [<dim>] <what is not said> → <reading taken> → <cost if wrong>
## PLAN
strategy: <how> · check: <this task's tests> · regression: <the full suite | affected: <cmd> — why>
deps: <every new dependency, permission or secret> | none
rollback: <how to undo it>   # when risks: has data or migration
## CHECKS
- C1 covers: M1 · acceptance · <test id> · falsifier: <the plausible wrong build it fails>
## EVIDENCE
<written once, at verify>
```

- **RULES** — what you were told or what code and specs require, with its source. A rule you inferred is `derived:` — a guess
  in a rule's clothes; the human reads it with the ASSUMPTIONS.
- **ASSUMPTIONS** — every real silence you had to fill, one per line; a dimension the request settles gets no line, and `- none
  — <why>` is valid. Sweep each public surface on six dims: *who* may act or see (silent → the least-privilege reading, only
  the owner: widening later is safe, narrowing breaks callers) · *which* cases are in · *when* (boundaries inclusive?) ·
  *absent* values · *order* and ties · *experience* (who receives it, what makes it hard).
- **CHECKS** — at least one per Must and Reject: every RULES id appears on some `covers:` line. Its falsifier is the most
  plausible build that looks right and breaks the rule (the boundary off by one, the wrong actor, the missing filter); the
  check must fail it. Acceptance checks go through the public seam first, in their own files, and send inputs the way a real
  caller sends them, not the way your code expects: each value in every form the spec allows (a timestamp with and without an
  offset), and malformed or wrong-typed input refused, never a crash — the body itself (not JSON, `null`, a number, a list) as
  well as each field. A `risks:` rule gets a second, independent kind of evidence (`references/evidence.md`). A rule that must
  hold across a sequence of operations (revoke, then extend) gets a `model` check there. Non-code work: anything that can fail
  is a check (`references/format.md`).
**Second reader — every floor task.** One mind wrote rule, check and code; all three can agree and be wrong. Before sealing,
the counter-lens (§ Personas) reads only the request and the task file and names likely misreadings; fix what holds.
**T2**, Security work included: one fresh subagent, here or at Refute (no subagent tool: `references/evidence.md`). Else your own cold reread.

### 3 · Seal — watch it fail, commit it
`$S freeze <slug> '<check cmd>' <check files...> -- <stubs...>` runs the checks and seals only on red. The checks **must fail
because the behavior is absent** — a green proves nothing, and neither does an import error. It keeps the run in `<slug>.red`,
sets `status: build`, commits `freeze(<slug>)` and tags it. It refuses a floor task whose `## LOG` has no `second reader (…):
<what it found>` line.

### 4 · Build — code to green, inside the lines
Write code until every check passes, never crossing these four lines:
1. **Never edit a sealed check or the contract to get green.** A hard check is telling you about the code.
2. **Never move a `gives:` surface silently.** Internals are free.
3. **Stay inside `scope:`.** Needing another path means the plan was wrong.
4. **Add no dependency, permission or secret outside `deps:`.** Needing one is a refreeze that is `weakens`, and so is any
   change to PROJECT.md `gates:`.

Contract wrong (a rule, a mis-aimed check, scope must grow, a new risk)? Edit the task file and checks, note why under `##
LOG`, then `$S refreeze <slug> '<check cmd>' 'keeps|weakens — <why>' <changed checks>`: `keeps` only when the new contract
refuses every build the old one refused; unsure is `weakens`. Dropping a check or an assertion needs `--approved-by <the human
who agreed>`; `audit` refuses a proxy or yourself. Other tests are yours to change.

### 5 · Prove — trust evidence, not the diff
1. **Seal intact:** `$S check <slug>` exits 0 and lists every refreeze; name each in EVIDENCE. No script to run (explore, a
   task sealed by hand)? `F=$(git log --format='%H %s' | grep -m1 -E '^[^ ]+ (re)?freeze\(<slug>\):' | cut -d' ' -f1);
   test -n "$F" && git diff --exit-code $F HEAD -- .add/tasks/<slug>.md <check files>` exits 0. No freeze or a diff: HARD-STOP.
2. **Fresh green:** on the clean committed tree, run `check:`, `regression:` and then the gates, each PROJECT.md `gates:` command
   (secret scan, static analysis, dependency audit). A check you cannot run is not green: record the Quick fallback. A check
   or gate not run caps the verdict at RISK-ACCEPTED, and on **T2** a security gate not run is a HARD-STOP. A security
   finding is a HARD-STOP. No `gates:` → say so in `trust:`.
3. **Consumers:** a changed `gives:` surface → `git grep` its users, run their tests; a broken one blocks PASS.
4. **Residue** — what passing tests cannot show. Read the diff for **security** (authz, injection, secrets, unsafe input) ·
   **concurrency** · **architecture** · each `risks:` lens (`references/evidence.md`).
5. **Refute** — Security work and all **T2**: the counter-lens (a fresh subagent) reads the task file before the diff and
   breaks your green with 1–3 executable probes from the frozen rules (new values · two rules composed · a boundary a rule
   implies); record each output. A frozen rule broken: fix the code and add the probe as an ordinary test, no refreeze. A missing rule: one refreeze for all. Others: `probes: none — <why>`, or yours.
   Code that reads outside input, whoever probes: body cut short · doubled or padded headers · `NaN`, deep nesting, huge values · an error shape off contract.
6. **Verdict** — exactly one. `prove` wrote the shas, commands and gates; retype none of it. Add `consumers:`, `residue:`,
   `probes:`, `trust:` (what this green does not show; never `none`), `lens:` (who looked, what they caught; or `none —
   why`) and `verdict:`, one line each (≤200 characters). HARD-STOP outranks RISK-ACCEPTED, which outranks PASS:
   - `PASS` — seal intact, fresh green, gates and consumers green, residue clean. PASS means every declared check held on this
     exact commit — not that the code is right in production.
   - `RISK-ACCEPTED` — a known non-security risk, with reason and owner.
   - `HARD-STOP` — a security finding, or a green you cannot honestly trust. The task stays open and leads your report; to
     retry, fix it and re-seal with a refreeze naming the finding.
7. **Feedback — three tries.** With `tries:` in PROJECT.md, each proven result is one try: show it and stop. The person answers
   `accept` or `again`; record their own words, `$S feedback <slug> accept|again <their name> '<words>'`, and never write feedback
   for them. `again`: their words become a rule `(from: feedback <n>)` with a check, a `refreeze`, then the next try. After the
   last of the three tries, stop and report what still fails. Nobody there → leave the task open, awaiting feedback.
   `$S verify <slug> <verdict>` commits it (with `tries:`, only after `accept`), and sets `status: done` only on PASS or RISK-ACCEPTED (explore: by hand).

### 6 · Ship — release, watch, feed back
Tag only a commit whose tasks since the last tag each end in a `verify(` commit with PASS or RISK-ACCEPTED. Record the artifact
digest beside the tag, and an SBOM where the pipeline makes one. A `risks:` task that ships names in PLAN what to watch:
`observes: <rule> → <signal> · <threshold> · <action>`, or `observes: none — <why>`. CI re-runs `$S audit <base>` with the base
branch's script; push the `add/<slug>/*` tags to keep seals past a squash.

**Feed back.** A lesson (a surprise, a wrong assumption) goes to `.add/specs/<lens>.md` `## Deltas` with evidence (`domain` ·
`system` · `experience` · `quality` · `method` · `security`); one that held later → `## Decisions that bind`.
**An escaped defect or a security finding** opens a new task with `fixes: <old slug>@<verify sha>` — the closed task is never
edited — and a threat joins `.add/specs/security.md` for the next Direct. It closes only with a reproducing check, why the old
checks missed it, and a bound prevention (a check, a monitor, a decision) — or a named owner accepting the risk until a date. A
control or persona whose yield stays at zero is a `method` delta: cut or fix it.
## Milestones
A theme becomes `.add/milestones/<slug>.md`: CARD (goal · why) · SCOPE (in/out) · EXIT (checkbox criteria that prove the goal)
· TASKS (breadth-first). Done when every EXIT box is checked with evidence — not when its tasks are.
## Report — the human's review
End every session with a summary the human can act on: HARD-STOPs, `weakens` refreezes and open risks first, then per task —
goal, verdict, freeze sha, evidence, and **every ASSUMPTION and `derived:` rule you took, costliest if wrong first**. Update
PROJECT.md's CARD; open a PR when the repo uses them.
## Personas — lenses that pick what must be proven
`.add/personas/<name>.md` holds expert lenses: `flow:` · `covers-risks:` · `evidence:` · `counter-lens:`. Lead = best fit on
beat and `risks:`; one more only for a risk the lead leaves bare. None in the project → `.add/personas-index/use-when.md`; none
fits → proceed. The second reader and the refuter load the lead's `counter-lens:`. A persona advises, never lowers a rule.
Routing, `lens:` traces and upkeep: `references/personas.md`.
## Non-negotiable rules
<constraints>
1. **Direct before build.** No production code until RULES · ASSUMPTIONS · CHECKS exist and fail right.
2. **Evidence, not inspection.** A green proves the checks you wrote ran on the committed tree — never that they were enough.
3. **Never weaken a sealed check or edit the contract to pass.** Changed intent is a visible `refreeze`.
4. **No silent outcomes.** Every task ends with a verdict; every guess is an ASSUMPTION or `derived:` rule the human can read.
5. **The bundle tells the truth.** Current `status:`, no run you did not do, no closed task rewritten.
6. **`invariants:` bind every change**, Quick included.
</constraints>
