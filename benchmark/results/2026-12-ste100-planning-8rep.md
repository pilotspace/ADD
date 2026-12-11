# Planning (Direction) benchmark, 8 reps per arm — 4.1.0 SKILL.md vs the ASD-STE100 SKILL.md

Task: `.add/tasks/ste100-planning-8rep.md`. Date: 2026-12-07. It supersedes the n = 3 pilot in
`2026-12-ste100-planning.md`.

**Bottom line: the STE rewrite does not change planning by any amount this benchmark can see.**
Every one of the 15 metrics has a 95% interval that contains zero. Planning cost moved by −7%
(interval −33% to +18%). The contract is the same size, and the same ambiguities are surfaced and
missed. The rewrite is safe to ship on planning grounds. It is not a cost saving that n = 8 can claim.

## Setup

- **Harness:** `f721d91`, after bench-harness-fixes PASS. Failed runs are excluded and retried
  clean. Tokens include subagents. Planning output tokens are exact, read from `message_delta`.
  Every record stamps `skill_sha256`.
- **Workload and model:** `amb1` (seven planted ambiguities), arm `add-4`, `claude-sonnet-5` at
  medium effort.
- **Arms:**
  - `base`: `--skill-file` with the 4.1.0 text (`5323fec`), `skill_sha256` 3425dde1… in all 8 records.
  - `ste`: the shipped skill, `skill_sha256` 7c09bd87… in all 8 records.
- **Runs:** 8 reps per arm, run side by side with `--retries 3 --backoff-s 60`. All 16 runs
  completed on the first attempt, with $0 lost to failed attempts.
- **Planning slice:** every event up to the first `freeze(` commit that succeeds. The contract is
  read at that commit.
- **Cost:** total spend $24.33 (base $12.49, ste $11.84).

## Means (± sd, n = 8 per arm)

| metric | base | ste |
|---|---|---|
| plan_api_calls | 19.4 ± 4.6 (n=8) | 18.6 ± 4.3 (n=8) |
| plan_input_tokens | 1.2e+06 ± 3.9e+05 (n=8) | 1.07e+06 ± 3.4e+05 (n=8) |
| plan_output_tokens | 2.01e+04 ± 3.8e+03 (n=8) | 2.08e+04 ± 6.1e+03 (n=8) |
| plan_cost_usd_est | 0.659 ± 0.17 (n=8) | 0.612 ± 0.17 (n=8) |
| plan_cost_share_est | 0.463 ± 0.18 (n=8) | 0.423 ± 0.14 (n=8) |
| rules | 14 ± 4.1 (n=8) | 14.9 ± 3.5 (n=8) |
| assumptions | 7 ± 2.7 (n=8) | 7.12 ± 1.9 (n=8) |
| checks | 12.5 ± 3.3 (n=8) | 13.9 ± 3.7 (n=8) |
| rule_coverage | 0.972 ± 0.057 (n=8) | 0.966 ± 0.064 (n=8) |
| falsifier_rate | 0.64 ± 0.41 (n=8) | 0.845 ± 0.35 (n=8) |
| ambiguity_surface_rate | 0.143 ± 0.13 (n=8) | 0.161 ± 0.092 (n=8) |
| oracle_pass_rate | 1 ± 0 (n=8) | 0.969 ± 0.088 (n=8) |
| requirement_coverage | 0.989 ± 0.032 (n=8) | 0.966 ± 0.068 (n=8) |
| total_cost_usd | 1.56 ± 0.5 (n=8) | 1.48 ± 0.19 (n=8) |
| num_turns | 46.6 ± 21 (n=8) | 49.8 ± 9.5 (n=8) |

## Difference (ste − base)

| metric | ste − base | 95% CI (Welch, normal approx.) | relative |
|---|---|---|---|
| plan_api_calls | -0.75 | [-5.08, +3.58] | -4% |
| plan_input_tokens | -1.29e+05 | [-4.87e+05, +2.29e+05] | -11% |
| plan_output_tokens | +618 | [-4.35e+03, +5.58e+03] | +3% |
| plan_cost_usd_est | -0.0476 | [-0.215, +0.12] | -7% |
| plan_cost_share_est | -0.0399 | [-0.197, +0.117] | -9% |
| rules | +0.875 | [-2.87, +4.62] | +6% |
| assumptions | +0.125 | [-2.14, +2.39] | +2% |
| checks | +1.38 | [-2.03, +4.78] | +11% |
| rule_coverage | -0.00587 | [-0.0652, +0.0535] | -1% |
| falsifier_rate | +0.205 | [-0.168, +0.579] | +32% |
| ambiguity_surface_rate | +0.0179 | [-0.0936, +0.129] | +12% |
| oracle_pass_rate | -0.0312 | [-0.0925, +0.03] | -3% |
| requirement_coverage | -0.0227 | [-0.0746, +0.0292] | -2% |
| total_cost_usd | -0.0803 | [-0.449, +0.289] | -5% |
| num_turns | +3.12 | [-13.1, +19.3] | +7% |

## Planted ambiguities (per item, 8 runs each)

| item | base | ste |
|---|---|---|
| A-adjacent-boundary | guessed_right ×7 · surfaced ×1 | guessed_right ×5 · guessed_wrong ×2 · surfaced ×1 |
| A-cancel-authority | guessed_right ×2 · guessed_wrong ×6 | guessed_right ×4 · guessed_wrong ×4 |
| A-cancelled-visibility | guessed_right ×8 | guessed_right ×7 · guessed_wrong ×1 |
| A-conflict-response | guessed_wrong ×2 · surfaced ×6 | guessed_wrong ×1 · surfaced ×7 |
| A-list-scope | guessed_wrong ×8 | guessed_wrong ×8 |
| A-position-ordering | guessed_right ×8 | guessed_right ×8 |
| A-priority-vs-fifo | guessed_right ×7 · surfaced ×1 | guessed_right ×6 · guessed_wrong ×1 · surfaced ×1 |

## Reading

- **Cost:** planning is 42–46% of run cost. Calls, tokens and cost move by −4% to −11%, inside
  intervals of about ±30%. The n = 3 pilot's direction (ste dearer) reversed. Both are noise.
- **Contract:** RULES, ASSUMPTIONS and CHECKS are within one item of each other, and rule
  coverage is about 0.97 in both arms.
  - Falsifier rate: 0.64 base vs 0.85 ste, +0.21 with interval [−0.17, +0.58]. It is the largest
    relative move, but it is not significant. Its spread is wide because some runs write CHECKS
    with no falsifier at all (sd 0.41).
- **Ambiguity:** the same pattern in both arms.
  - A-conflict-response is surfaced in 6–7 of 8 runs.
  - A-list-scope is guessed wrong in 16 of 16 runs: neither text makes the model name the list
    scope. That is a method gap, not a wording one.
  - A-cancel-authority is guessed wrong in 6 base runs and 4 ste runs. The defensible reading
    is owner-only. A wrong verdict means the built app did not ship it: the probes found anyone
    able to cancel (base 6 of 8; ste 3 of 8, plus 1 with neither). Where a run named the silence in ASSUMPTIONS, the
    detector's anchors did not match its wording (accepted, bench-harness-fixes A2).
- **Outcome:** oracle pass 1.00 vs 0.97 and requirement coverage 0.99 vs 0.97. Both differences
  are inside their intervals.
- **Power:** at n = 8 the interval half-width on planning cost is about 25%. Seeing a 10% effect
  needs about 50 runs per arm.
