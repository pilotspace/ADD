# Did the optimized loop cost less? (2027-01-01)

Same five task runs, prompt, model and hidden tests as the ADD 5 pilot runs, with the skill as of `e9a04f45`.
Bar fixed first (`.add/tasks/measure-optimized.md`): tool calls and wall time at least 20% lower, no more
hidden failures.

| five task runs | ADD 5 pilot | optimized | change | 4.1.1 pilot |
|---|---|---|---|---|
| reported tokens | 789,338 | 778,071 | -1% | 666,484 |
| tool calls | 82 | 91 | +11% | 57 |
| wall time, summed | 1,634 s | 1,428 s | -13% | 1,125 s |
| task record characters | 68,550 | 58,839 | -14% | 54,880 |
| refreezes | 7 | 3 | | 2 |
| hidden tests failed, of 179 | 2 | 0 | | 0 |
| security and sequence probes failed, of 35 | 0 | 0 | | 0 |

**Bar not met.** Every run used `prove`, records got shorter and refreezes fell, but tokens did not move and
tool calls rose. Wall time is still 1.27x that of 4.1.1. n is 5, the runs are hours apart, and one run spent
extra calls on a fault in `seal.sh` (a sealed `__pycache__`, now fixed), so none of the small changes is
solid. Transcripts were not available to show where calls go.

What is left that costs and was kept on purpose: freeze, second read and verify per task, refute probes on
high-risk work, and reading the skill. Cutting further means weakening one of them.
