---
type: Milestone
title: Goal setup — a task goal with limits and a done signal, judged against the old one on plan and execution
status: done
---
## CARD
goal: every ADD task states an outcome, its limits and how done is seen, and the owner can see, with numbers, what that changes in the plan and the execution compared with the one-line goal · why: owner, 2026-12-09: "a task's goal and its limits are very important for focus, efficiency and results; define a method to improve goal setup and evaluate the consequences of the new and old goal for the whole plan and execution". Baseline (tasks/goal-baseline.md): 41/48 benchmark goals describe a deliverable, 1/48 says how done is seen, 2/48 state a limit.

## SCOPE
in: the task CARD format in SKILL.md and references/format.md; goal rules the model applies at Direction and checks at Verify; benchmark metrics for goal quality and its effects; one scope-sensitive workload; an A/B of old against new goal setup.
out: milestone EXIT format (it already has SCOPE in/out and EXIT); Quick lane (no CARD); changing the oracle of existing workloads; any release tag.

## METHOD (proposal — the goal-block task freezes the final text)

### The goal block (task CARD)

```markdown
## CARD
goal: <the outcome — a state that is true when the task is done, one line>
why: <the need or decision it serves>
limits: <what this task will not do, each with where it goes (next task, never, owner); or none — <why>>
done-when: <the evidence that shows the goal: check ids, a metric and threshold, a command>
```

### Five goal properties (applied at Direction, checked at Verify)

| id | property | passes | fails |
|---|---|---|---|
| G1 | outcome | "expired sessions are refused" | "implement session expiry"; "a service with A, B and C" |
| G2 | observable | `done-when` names checks or a measure, and each item maps to a CHECK | "works well"; no done-when |
| G3 | bounded | `limits` names what is deferred or excluded, drawn from the request's edges, or `none — why` | silent; "everything in the request" for a request with phases |
| G4 | single | one outcome | two outcomes joined by "and" → two tasks or a milestone |
| G5 | sized | reachable in one Direction → Verify loop | a goal that needs a second freeze to finish |

### How the goal binds the rest of the task

- **RULES trace to the goal.** Each Must serves the goal. A rule that serves no part of it is out of limits: drop it, move it to the named next task, or refreeze the goal.
- **Limits settle silences.** An ASSUMPTION about something the limits exclude is not needed; the limit is the answer.
- **CHECKS cover done-when.** Every done-when item is a check id or a measured threshold.
- **Build stays inside the limits.** Work toward an excluded item is scope creep, the same as a path outside `scope:`.
- **Verify answers done-when.** EVIDENCE has one line per done-when item. A goal or limit changed after the freeze is a `refreeze(<slug>): goal — <why>`, and it is counted as goal drift.

## EVALUATION (old goal against new, plan and execution)

- **Arms:** the shipped SKILL.md (one-line goal) against the same text plus the goal block, run with `--skill-file`. Same model and effort; 8 runs per arm per workload.
- **Workloads:** amb1 (ambiguity, one task); a new scope-sensitive workload `goal1`, a request with a core outcome, named "later" items and tempting extras, whose oracle probes the core and detects extras; one brownfield step from the wm family.
- **Plan metrics:** goal lint score (G1–G5), rule-to-goal traceability, out-of-limit rules, assumption count, contract size, done-when → check coverage, plan cost, silent-wrong rate (`benchmark.calibration`).
- **Execution metrics:** per-task scope adherence without housekeeping files, gold-plating (behavior the request did not ask for), goal drift and refreezes, turns and cost, oracle pass, requirement coverage, done-when answered in EVIDENCE.
- **Decision rule (frozen in goal-ab):** adopt the goal block if G1–G3 rise clearly, gold-plating and out-of-scope work fall, oracle pass and coverage drop by at most 0.02, silent-wrong does not rise, and cost rises by at most 15%.

## DECISIONS (owner interview, 2026-12-09)
- Failures to fix, in the owner's words: scope overrun / gold-plating · no clear "done" · goal too big. (Wrong target was not chosen.)
- limits: an explicit `out:` list of what this task does not do; a needed item becomes a later task. No numeric budget.
- An unclear goal: the AI picks a reading and writes it as an ASSUMPTION; no stop-and-ask before freeze.
- done-when: every line appears on some CHECKS `covers:` line, and verify records evidence per line (enforceable by test).
- Too big: one goal = one outcome. "and" joining two independent outcomes → split; the other goes to `out:` and a later task or a milestone.
- Order: skill-trim and goal-block land together. goal-ab compares the current SKILL.md (old) against trim + goal block (new); the two effects are not separated.
- least-privilege-reads: no separate run; goal-ab measures list scope, and lp-reads verifies from those runs.
- Budget: goal-ab approved at about $50–75 (amb1, goal1, one brownfield step × 2 arms × 8 runs).

## EXIT
- [x] Baseline of today's goals and what existing data can and cannot show — evidence: tasks/goal-baseline.md
- [x] Goal metrics computed by the harness and re-scored on existing runs — evidence: tasks/goal-metrics.md (verify f22120d), benchmark/results/2026-12-goal-metrics-baseline.md
- [x] A scope-sensitive workload with an oracle that detects extras — evidence: tasks/goal-workload.md (verify 8c23ddb)
- [x] The goal block in SKILL.md and references/format.md, inside the word and line budgets — evidence: tasks/goal-block.md (verify ef4511a; 2,096 words, 191 lines)
- [x] A/B of old against new on the workloads above, with the decision rule applied — evidence: tasks/goal-ab.md, benchmark/results/2026-12-goal-ab.md — **rule says do not adopt** (scope and core fail)

## TASKS
1. goal-baseline (Explore) — done, PASS
2. goal-metrics (Task, $0) — done, PASS: benchmark/goal_metrics.py; baseline on 38 amb1 runs: G2 observable 0.0, G3 bounded 0.0, G4 single 0.0–0.25, G1 outcome 0.25–0.40
3. goal-workload (Task, $0) — done, PASS: benchmark/workload/goal1 (release-1 oracle, 12-row checklist) + benchmark.extras (4 release-2 items); --family goal
4. goal-block (Task) — done, PASS (ef4511a): CARD goal / why / out / done-when; trim + goal landed together (merge 2b1b363)
5. goal-ab (Task) — done, PASS: 48 runs, ~$63; decision **no** — bounded, trust, cost hold; scope (outside files 0.042 → 0.25 per run) and core (amb1 coverage 1.0 → 0.875, wm 1.0 → 0.75) fail. Same runs: least-privilege-reads C4 red (waitlist hidden 1/8, guard items 4 > 2), skill-trim C5 red (coverage 0.875, list own_only 2/8); both back to Build

## OUTCOME
EXIT met; the answer is no. The branch still carries trim + goal block in SKILL.md (owner chose to land them together, DECISIONS). What ships is the owner's call: revert SKILL.md to dce7d4f, or keep it and fix the causes the report names (timestamp-offset checks, wm1 stdlib-only, out-of-scope edits) and rerun.
- 2026-12-10 goal-ab-2 (n=12, bootstrap rule sealed before the runs, harness fixed by meter-fixes) reverses goal-ab's no: **adopt**. The goal block now ships. goal-ab keeps its sealed verdict; goal-ab-2 is the later measure on a fixed harness.
