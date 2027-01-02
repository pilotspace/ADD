# 02 · The loop, and what is disposable

[← 01 Core principles](./01-principles.md) · [Contents](./README.md) · Next: [03 Frame, Direct and Seal →](./03-direction.md)

---

## The loop

> **Version.** This book describes ADD 5.0. The 4.1 package runs the same core in fewer beats and has no
> seal script; its book is at the `v4.1.0` tag. Check what you have installed with `/add status`.

ADD is one repeatable loop with **six beats**, run on one task file:

**Frame → Direct → Seal → Build → Prove → Ship.** Escapes and security findings feed the next Direct.

- **Frame** sizes the request and picks its tier, which sets how much evidence the later beats ask for.
- **Direct** is the steering. The agent grounds itself in the code the task touches, then writes `.add/tasks/<slug>.md`: its **RULES** (what it must do and must refuse), its **ASSUMPTIONS** (every silence it had to fill), its **PLAN** and its **CHECKS**.
- **Seal** watches the checks fail for the right reason and commits the task file and checks together as `freeze(<slug>)`.
- **Build** writes code until the checks pass, staying inside `scope:` and never touching a sealed file.
- **Prove** confirms the seal, runs the checks, the full suite and the security gates on the committed tree, reads what tests cannot show, tries to break the green, and writes one verdict into `## EVIDENCE`.
- **Ship** releases only proven work, names what to watch, and turns every lesson and escape into the next task's input.

| tier | what it is | what it adds |
|---|---|---|
| **T0** | Quick: mechanical or a small behavior | one commit, a test when behavior changes; no task file |
| **T1** | a task | the sealed task file, a second reader, Prove |
| **T2** | a task touching security, authorization, privacy, money, data loss or migration | threats written as reject rules, a fresh subagent as second reader or refuter, security gates that must run |

```mermaid
flowchart LR
  F["Frame<br/>lane and tier"] --> D["Direct<br/>rules · assumptions<br/>plan · checks"]
  D --> S["Seal<br/>checks red<br/>freeze(slug) commit"]
  S --> B["Build<br/>red → green<br/>inside scope"]
  B --> P["Prove<br/>seal · fresh green · gates<br/>residue · refute · verdict"]
  P --> H["Ship<br/>release · watch · lessons"]
  B -. "a rule was wrong → refreeze" .-> D
  P -. "a probe breaks it" .-> B
  P -. "again (at most 3 tries)" .-> D
  H -. "escapes and findings" .-> D
```

> **Solid arrows are the forward path** — you never open a beat before its input exists. **Dashed arrows are backward correction**. A build that shows a rule was wrong goes back to Direct and lands as a `refreeze(<slug>)` commit. That is the loop working ([principle 4](./01-principles.md)), and git history shows it.

## Three tries, a person after each

No one approves the plan up front: the agent routes, seals, builds and proves on its own. Then it stops and shows the proven result. That is one **try**, and a person answers it:

- **accept** — the agent records the verdict and may ship.
- **again**, with what should change — their words become a rule with a check, the task is re-sealed, and the next try starts.

There are **at most three tries**. After the third the agent stops and reports what still fails; the task stays open. Start a new task, or drop it.

`tries: 3` in `PROJECT.md` turns this on, and new projects get it. The limit is copied into the task when it is sealed, so editing the file later does not lift it. With nobody there, the task waits as it is. Quick changes (T0) do not stop.

The seal script records each answer with `$S feedback` and refuses a pass without an `accept` for the current code. It cannot tell who typed the answer: an agent that writes feedback for a person is breaking the method, and review is what catches it.

## Many tasks: listed up front, written just in time

A milestone holds several tasks. It lists them breadth-first when it is created — `slug — one line (after: <dependency>)` — and then runs each task's loop only when work reaches it. A later task's direction absorbs what earlier tasks taught; a task file written too early rots before you arrive at it. Breadth is planned once; depth is earned one task at a time.

## Why the order is the order

Each beat produces what the next one needs.

| Beat | Produces | Needed by |
|------|----------|-----------|
| Frame | the lane and tier | every later beat, to know how much evidence to ask for |
| Direct | rules, assumptions, plan, checks | Seal |
| Seal | the sealed contract and its failing checks | Build (its target) and Prove (its standard) |
| Build | the code, at green | Prove |
| Prove | a verdict on evidence, in the task file | Ship and the report |
| Ship | a release, its monitors, lessons | the next task's Direct |

**Backward correction is always allowed; forward skipping never is.** Once a task is `done`, its `## EVIDENCE` is not rewritten. New findings about it become a new task that says which one it follows up.

## Who does what

| | The agent | The human |
|---|---|---|
| Frame | sizes the request, picks the tier | sets the goal |
| Direct and Seal | grounds itself, writes rules, assumptions and checks, runs them red, seals | later reads the assumptions |
| Build | codes to green inside scope | approves any loosening of the seal |
| Prove | proves the seal, runs fresh, reads residue, refutes, writes the verdict | answers each try: accept, or again; owns any `HARD-STOP` |
| Ship | tags proven commits, records lessons | decides releases, and which lessons become binding |

## What survives, and what is disposable

**The direction is the durable asset.** Rules, assumptions, contracts, checks and evidence capture decisions and meaning. They are what you protect and carry forward.

**The code is disposable.** It is one implementation that satisfies the sealed direction. If a better approach appears, or the model improves, it can be regenerated against the same rules and checks without loss.

A quick test of whether a team has absorbed this: ask what they would be upset to lose. If the answer is "the code", they are still working the old way. If it is "the contracts and the checks", they are working in ADD.

> **Do:** invest in clear rules, honest assumptions and discriminating checks.
> **Don't:** measure progress by how much code was generated.

The next chapters take the beats in turn: [Frame, Direct and Seal](./03-direction.md), [Build](./04-build.md), [Prove](./05-verify.md), and [Ship](./06-the-loop.md).
