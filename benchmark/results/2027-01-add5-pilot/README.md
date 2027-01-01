# ADD 5 against ADD 4.1.1, small pilot (2027-01-01)

Arms: ADD 4.1.1 (`40a6f23a`) and ADD 5 (`be421a98`), same model, same prompt, fresh git workspace per run.
Runs were in-session subagents, because the headless runner could not sign in here. 14 agent runs:
amb1 x3 per arm; wm1 then wm2 in one workspace x2 per arm. Tasks and hidden tests come from the
benchmark fixes on `claude/intelligent-mendel-1zepep`. Scripts here use this run's /tmp paths.

| measure | 4.1.1 | ADD 5 |
|---|---|---|
| hidden acceptance and edge tests failed | 0 of 179 | 2 of 179 |
| security and sequence probes failed | 0 of 35 | 0 of 35 |
| reported tokens, all 7 runs | 666,484 | 789,338 (1.18x) |
| tool calls | 57 | 82 (1.44x) |
| wall time, summed | 1,125 s | 1,634 s (1.45x) |

Per run (mean): amb1 94k tokens / 170 s against 112k / 271 s; wm1+wm2 193k / 306 s against 227k / 409 s.

**Decision rule (fixed in the freeze commit): not met.** ADD 5 did not ship fewer failures, and shipped
two more; tool calls and time are over 1.3x, tokens are under.

- Both failures are one thing: two of three ADD 5 amb1 runs returned the booking list inside an object,
  the hidden test wants a bare array, and the task text does not say. Likely chance, but it is counted.
- Neither arm failed a security or sequence probe, so these tasks cannot separate the arms on bugs.
- No run could start a subagent, so ADD 5's fresh second reader never ran. That is its main new
  bug-catching step, and it was not tested.
- For the same reason `seal.sh audit` fails in all five ADD 5 workspaces. A team whose agent cannot
  start subagents would have a red CI job on every high-risk task.
- Adherence: every run froze before finishing and recorded a verdict, and ADD 5 runs used `seal.sh`.
  Correction (same day): an earlier version said ws4 wrote no `trust:` line. It did, as list items; it
  wrote no `threat:` tag.
- Changed after seeing results: the first probe file did not reset the app's data file between tests and
  demanded success where a 400 refusal is just as safe. `probes.v1.py.txt` is the frozen one. The data
  reset was fixed in `probes.py`, as was the owner probe. The client-chosen-id probe still reports a
  failure in `results.json` for all four wm runs; each answered 400 (unknown field), counted as a pass.
- Not checked: agent transcripts were not audited for reads outside the workspace. One model, n of 2 to 3.

Lean 4 gates, re-run the same day on 4.33.0 from `claude/loving-knuth-u64g8d`: `test_gate.py` 13 passed;
`proofs/managed-block` builds, its audit and `leanchecker` replay exit 0, vectors match. Gap: the rule that
every non-build-owned file is sealed (so an added `lakefile.lean` is caught) is not enforced by
`seal.sh check`, which only looks at listed files. In ADD 5 it rests on the agent following the prose.
