# Planning (Direction) benchmark — 4.1.0 SKILL.md vs the ASD-STE100 SKILL.md

Task: `.add/tasks/ste100-planning-bench.md`. Date: 2026-12-06.

**Bottom line: no measurable change in planning.** The two skill texts made contracts of the same
size and shape. They surfaced the same planted ambiguity and guessed the other six the same way.
Planning cost overlaps, with a wide spread inside each arm. With 3 runs per arm (one baseline run
was lost to infrastructure), only a large effect can show; none did.

## Setup

- **Workload:** `amb1`, the planning-quality probe: a booking-queue feature with seven planted
  ambiguities. It is scored by `benchmark/ambiguity.py`: arm-neutral markers, no LLM judge.
- **Arms:** both are the unchanged `add-4` arm. `base` installs the skill from a git worktree at
  `5323fec` (4.1.0 wording). `ste` installs it from this branch (`1723838`, ASD-STE100 wording).
  The installed `SKILL.md` was checked in each workspace.
- **Model:** `claude-sonnet-5` at medium effort, with the arm's token and turn ceilings. The two
  arms ran side by side, 3 reps each.
- **Planning slice:** every transcript event up to the first `freeze(` commit that succeeds.
  The slice is measured by `benchmark/planning.py`. The contract is read from the workspace's
  first `freeze(` commit.
- **Output tokens are estimates:** stream-json events carry placeholder per-message
  `output_tokens` (one run: 335 summed vs 29,243 real). The run's real output total is
  apportioned by the characters each slice emitted, hence `_est`.

## Results (mean ± sd)

| metric | base | ste |
|---|---|---|
| plan_api_calls | 17.5 ± 3.5 (n=2) | 23 ± 11 (n=3) |
| plan_input_tokens | 9.69e+05 ± 3.1e+05 (n=2) | 1.57e+06 ± 1.1e+06 (n=3) |
| plan_output_tokens_est | 1.69e+04 ± 5.3e+03 (n=2) | 2.03e+04 ± 4.4e+03 (n=3) |
| plan_cost_usd_est | 0.601 ± 0.3 (n=2) | 0.749 ± 0.29 (n=3) |
| plan_cost_share_est | 0.59 ± 0.037 (n=2) | 0.582 ± 0.11 (n=3) |
| rules | 15 ± 0 (n=2) | 14.3 ± 4.7 (n=3) |
| assumptions | 8.5 ± 2.1 (n=2) | 7.33 ± 0.58 (n=3) |
| checks | 15.5 ± 0.71 (n=2) | 14.7 ± 3.5 (n=3) |
| rule_coverage | 1 ± 0 (n=2) | 1 ± 0 (n=3) |
| falsifier_rate | 0.967 ± 0.047 (n=2) | 0.956 ± 0.077 (n=3) |
| ambiguity_surface_rate | 0.143 ± 0 (n=2) | 0.143 ± 0 (n=3) |
| oracle_pass_rate | 0.667 ± 0.58 (n=3) | 1 ± 0 (n=3) |
| requirement_coverage | 0.667 ± 0.58 (n=3) | 0.97 ± 0.052 (n=3) |
| total_cost_usd | 1 ± 0.44 (n=2) | 1.26 ± 0.29 (n=3) |
| num_turns | 29.5 ± 2.1 (n=2) | 40.3 ± 9.1 (n=3) |

Per run:

- base rep0/add-4/amb1: froze=True, plan_api_calls=20, plan_input_tokens=1186434, plan_output_tokens_est=20688, plan_cost_usd_est=0.811, plan_cost_share_est=0.616, rules=15, assumptions=10, checks=16, rule_coverage=1, falsifier_rate=1, ambiguity_surface_rate=0.143, oracle_pass_rate=1, requirement_coverage=1, total_cost_usd=1.32, num_turns=31
- base rep1/add-4/amb1: froze=False, plan_api_calls=None, plan_input_tokens=None, plan_output_tokens_est=None, plan_cost_usd_est=None, plan_cost_share_est=None, rules=None, assumptions=None, checks=None, rule_coverage=None, falsifier_rate=None, ambiguity_surface_rate=None, oracle_pass_rate=0, requirement_coverage=0, total_cost_usd=None, num_turns=None
- base rep2/add-4/amb1: froze=True, plan_api_calls=15, plan_input_tokens=752087, plan_output_tokens_est=13187, plan_cost_usd_est=0.39, plan_cost_share_est=0.564, rules=15, assumptions=7, checks=15, rule_coverage=1, falsifier_rate=0.933, ambiguity_surface_rate=0.143, oracle_pass_rate=1, requirement_coverage=1, total_cost_usd=0.692, num_turns=28
- ste rep0/add-4/amb1: froze=True, plan_api_calls=12, plan_input_tokens=579142, plan_output_tokens_est=15912, plan_cost_usd_est=0.506, plan_cost_share_est=0.533, rules=16, assumptions=7, checks=18, rule_coverage=1, falsifier_rate=1, ambiguity_surface_rate=0.143, oracle_pass_rate=1, requirement_coverage=1, total_cost_usd=0.95, num_turns=30
- ste rep1/add-4/amb1: froze=True, plan_api_calls=24, plan_input_tokens=1367634, plan_output_tokens_est=20435, plan_cost_usd_est=0.672, plan_cost_share_est=0.51, rules=18, assumptions=7, checks=15, rule_coverage=1, falsifier_rate=0.867, ambiguity_surface_rate=0.143, oracle_pass_rate=1, requirement_coverage=0.909, total_cost_usd=1.32, num_turns=44
- ste rep2/add-4/amb1: froze=True, plan_api_calls=33, plan_input_tokens=2752109, plan_output_tokens_est=24657, plan_cost_usd_est=1.07, plan_cost_share_est=0.704, rules=9, assumptions=8, checks=11, rule_coverage=1, falsifier_rate=1, ambiguity_surface_rate=0.143, oracle_pass_rate=1, requirement_coverage=1, total_cost_usd=1.52, num_turns=47

`base rep1` failed in the harness: two attempts, each cut mid-stream after a `rate_limit_event`,
with no result event and no commit. It is infrastructure, not the method, so it is excluded
(n = 2 for the base planning and contract rows; the record's 0 is still in the base outcome rows).

## Planted ambiguities (per item, all scored runs)

| item | base (n=2) | ste (n=3) |
|---|---|---|
| A-adjacent-boundary | guessed_right ×2 | guessed_right ×3 |
| A-cancel-authority | guessed_right ×1 · guessed_wrong ×1 | guessed_right ×2 · guessed_wrong ×1 |
| A-cancelled-visibility | guessed_right ×2 | guessed_right ×3 |
| A-conflict-response | surfaced ×2 | surfaced ×3 |
| A-list-scope | guessed_wrong ×2 | guessed_wrong ×3 |
| A-position-ordering | guessed_right ×2 | guessed_right ×3 |
| A-priority-vs-fifo | guessed_right ×2 | guessed_right ×3 |

## Reading

- **Cost:** base $0.60 ± 0.30 for 17.5 calls; ste $0.75 ± 0.29 for 23 ± 11 calls. The ste spread
  is 12–33 calls, and its cheapest and costliest runs both fall outside the base pair. Planning
  is about 58% of run cost in both arms. This n cannot find a difference under roughly 50%.
- **Contract:** RULES 15 vs 14.3, ASSUMPTIONS 8.5 vs 7.3, CHECKS 15.5 vs 14.7. Every rule is
  covered in all runs, with falsifiers on 96–97% of checks. Same shape.
- **Ambiguity:** 1 of 7 surfaced in every scored run, the same item (conflict response).
  A-list-scope is guessed wrong in every run of both arms. That gap belongs to the method, not
  the wording: neither text makes the model name it.
- **Outcome:** all completed runs pass the oracle. One ste run has requirement coverage 0.909.
- **Release gate:** the STE rewrite is neutral on planning at this n. It is not a substitute for
  the SWE-bench Lite 300 medium-effort re-run that ste100-skill's A4 names.
