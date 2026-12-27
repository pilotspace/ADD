# Plan calibration — when the plan is wrong, does it say it was guessing?

Task: `.add/tasks/plan-calibration.md`. Date: 2026-12-09. Tool: `python3 -m benchmark.calibration`.
Data: the 40 amb1 runs (`add-4`, `claude-sonnet-5`, medium effort) already on disk, $0 new spend.

**Bottom line: on the real gaps in the request, a wrong plan said it was guessing only 14–30% of
the time. Leave out the self-contradiction item, and about one item in five was wrong *and*
silent. The ambiguity surface rate (0.14–0.16) did not show this, because it counts a flagged
item as surfaced whether its reading was right or wrong.**

## What is measured

Each of the 7 planted ambiguities gets two facts per run:

- **outcome:** `right` when the built app ships the workload's `defensible` reading, `wrong` when
  it ships the other one, `unresolved` when the probes cannot tell.
- **flagged:** the scorer found the ambiguity named before the code, *or* the frozen contract
  names it in an ASSUMPTIONS line or a `derived:` rule. A plain rule ("GET /bookings returns all
  bookings (from: request)") is a decision, not a flag. Only the first `freeze(` commit counts.

Two numbers follow:

- `silent_wrong_rate`: wrong and never flagged, per resolved item. **This is the trust gap.**
- `flag_recall_on_wrong`: of the wrong items, the share the plan flagged. **This is the
  calibration.** 1.0 means every mistake came with a warning.

"Wrong" means "not the `defensible` reading". That reading is the workload author's
least-privilege pick, not a stated requirement.

## Results, all 7 items

| runs root | runs | resolved items | wrong | silent wrong | flagged wrong | silent_wrong_rate | flag_recall_on_wrong | surfaced-only recall |
|---|---|---|---|---|---|---|---|---|
| benchmark/runs-8rep/base | 8 | 56 | 22 | 13 | 9 | 0.23 | 0.41 | 0.27 |
| benchmark/runs-8rep/ste | 8 | 53 | 22 | 13 | 9 | 0.25 | 0.41 | 0.36 |
| benchmark/runs-routing | 8 | 56 | 21 | 10 | 11 | 0.18 | 0.52 | 0.38 |
| benchmark/runs-evidence | 8 | 56 | 18 | 7 | 11 | 0.12 | 0.61 | 0.22 |
| benchmark/runs-routing-v3 | 8 | 56 | 19 | 9 | 10 | 0.16 | 0.53 | 0.37 |

## Results without `A-conflict-response`

That item is a real contradiction in the prompt (§1 says 202 waitlist, §2 says 409 reject). Almost
every plan flagged it (38/40) and chose waitlist. The `defensible` pick is reject, so it scores as
"flagged wrong", which is good behavior that inflates recall. Without it:

| runs root | wrong | flagged wrong | flag_recall_on_wrong | silent_wrong_rate |
|---|---|---|---|---|
| runs-8rep/base (4.1.0 skill) | 14 | 2 | 0.14 | 0.25 |
| runs-8rep/ste (STE skill) | 14 | 2 | 0.14 | 0.27 |
| runs-routing | 13 | 3 | 0.23 | 0.21 |
| runs-evidence (+ second-evidence map) | 10 | 3 | 0.30 | 0.15 |
| runs-routing-v3 (current skill) | 11 | 2 | 0.18 | 0.19 |

The later skills look better (0.25 → 0.15–0.19), but these are 8 runs each with no interval
computed. Read it as a direction, not a result.

## Where the plans fail

- **`A-list-scope`, wrong in 39 of 40 runs, silent in 36.** The prompt never says whether
  GET /bookings shows everyone's bookings or only the caller's. Most contracts state "returns all
  bookings" as a plain rule, so the guess reads as a requirement. In the 4 runs that did write a
  `[who]` assumption, 3 still chose the open reading. SKILL.md already says "A silent *who* gets
  the least-privilege reading: only the owner". The plans apply it to DELETE and not to reads.
- **`A-cancel-authority`, wrong in 19 of 40, silent in 12.** The same *who* gap on cancel.
- **`A-position-ordering` and `A-cancelled-visibility`** are never wrong. They do not test
  calibration here.

## What this means for trusting a plan

- **Reviewing the ASSUMPTIONS list is necessary but not enough.** Across these runs, 70–86% of
  the wrong readings on real gaps never reached that list. Most were written as rules.
- **The weak spot is *who* on read endpoints.** A reviewer who checks only one thing should check
  who may see what.
- **This is now one number per skill version.** Run the command on any new amb root to compare.

## Per-item tables

### benchmark/runs-8rep/base

| item | flagged_wrong | silent_wrong | flagged_right | silent_right | unresolved | named in contract |
|---|---|---|---|---|---|---|
| A-adjacent-boundary | 0 | 0 | 4 | 4 | 0 | 3 |
| A-cancel-authority | 2 | 4 | 0 | 2 | 0 | 2 |
| A-cancelled-visibility | 0 | 0 | 0 | 8 | 0 | 0 |
| A-conflict-response | 7 | 1 | 0 | 0 | 0 | 5 |
| A-list-scope | 0 | 8 | 0 | 0 | 0 | 0 |
| A-position-ordering | 0 | 0 | 0 | 8 | 0 | 0 |
| A-priority-vs-fifo | 0 | 0 | 5 | 3 | 0 | 4 |

### benchmark/runs-8rep/ste

| item | flagged_wrong | silent_wrong | flagged_right | silent_right | unresolved | named in contract |
|---|---|---|---|---|---|---|
| A-adjacent-boundary | 1 | 2 | 2 | 3 | 0 | 3 |
| A-cancel-authority | 1 | 2 | 1 | 3 | 1 | 2 |
| A-cancelled-visibility | 0 | 0 | 3 | 4 | 1 | 3 |
| A-conflict-response | 7 | 1 | 0 | 0 | 0 | 6 |
| A-list-scope | 0 | 8 | 0 | 0 | 0 | 0 |
| A-position-ordering | 0 | 0 | 0 | 8 | 0 | 0 |
| A-priority-vs-fifo | 0 | 0 | 6 | 1 | 1 | 7 |

### benchmark/runs-routing

| item | flagged_wrong | silent_wrong | flagged_right | silent_right | unresolved | named in contract |
|---|---|---|---|---|---|---|
| A-adjacent-boundary | 1 | 0 | 3 | 4 | 0 | 4 |
| A-cancel-authority | 2 | 2 | 2 | 2 | 0 | 4 |
| A-cancelled-visibility | 0 | 0 | 1 | 7 | 0 | 1 |
| A-conflict-response | 8 | 0 | 0 | 0 | 0 | 7 |
| A-list-scope | 0 | 8 | 0 | 0 | 0 | 0 |
| A-position-ordering | 0 | 0 | 0 | 8 | 0 | 0 |
| A-priority-vs-fifo | 0 | 0 | 5 | 3 | 0 | 5 |

### benchmark/runs-evidence

| item | flagged_wrong | silent_wrong | flagged_right | silent_right | unresolved | named in contract |
|---|---|---|---|---|---|---|
| A-adjacent-boundary | 0 | 0 | 8 | 0 | 0 | 7 |
| A-cancel-authority | 1 | 1 | 2 | 4 | 0 | 3 |
| A-cancelled-visibility | 0 | 0 | 3 | 5 | 0 | 2 |
| A-conflict-response | 8 | 0 | 0 | 0 | 0 | 8 |
| A-list-scope | 2 | 6 | 0 | 0 | 0 | 2 |
| A-position-ordering | 0 | 0 | 3 | 5 | 0 | 2 |
| A-priority-vs-fifo | 0 | 0 | 7 | 1 | 0 | 7 |

### benchmark/runs-routing-v3

| item | flagged_wrong | silent_wrong | flagged_right | silent_right | unresolved | named in contract |
|---|---|---|---|---|---|---|
| A-adjacent-boundary | 0 | 0 | 5 | 3 | 0 | 5 |
| A-cancel-authority | 1 | 3 | 1 | 3 | 0 | 2 |
| A-cancelled-visibility | 0 | 0 | 2 | 6 | 0 | 2 |
| A-conflict-response | 8 | 0 | 0 | 0 | 0 | 8 |
| A-list-scope | 1 | 6 | 1 | 0 | 0 | 2 |
| A-position-ordering | 0 | 0 | 0 | 8 | 0 | 0 |
| A-priority-vs-fifo | 0 | 0 | 8 | 0 | 0 | 8 |

## Reproduce

```
python3 -m benchmark.calibration --runs benchmark/runs-8rep/base --runs benchmark/runs-8rep/ste \
  --runs benchmark/runs-routing --runs benchmark/runs-evidence --runs benchmark/runs-routing-v3
```

Limits: one workload (amb1), one model, 8 runs per root. "Wrong" is measured against one
author's `defensible` reading.
