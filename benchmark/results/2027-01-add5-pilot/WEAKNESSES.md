# Where ADD 5 broke down under an agent harness (2027-01-01)

From the 14 pilot runs, this session's own use of `seal.sh`, and a fresh refuter. Agent transcripts were
not saved, so turn-by-turn cost could not be traced; figures come from commits, task files and reports.

## Fixed (`.add/tasks/harness-gaps.md`)
| weakness | evidence |
|---|---|
| A high-risk task could never pass `audit` without a subagent tool, even after a person reviewed it | 5 of 5 ADD 5 workspaces red |
| A Lean proof directory was not watched: an added `lakefile.lean` passed `check` | Lean gate re-run |
| `verify` refused `- verdict:`, which `audit` accepts | hit while sealing the hard benchmark |
| No way to add a harness's commit trailers to seal commits | one run and this session wrote git hooks |
| A non-ASCII check file counted zero assertions after an early version of these fixes | refuter |

## Open
- **A review line can be forged.** `audit` cannot tell who typed `(human: ...)` or `(fresh subagent)`. It
  refuses placeholders only. Branch rules or CODEOWNERS on `.add/tasks` are what would prove it.
- **The agent approves its own loosening.** Headless runs pass `--approved-by` as the human's proxy; two
  ADD 5 runs did. `audit` does not distinguish that from a person.
- **Fresh review needs a subagent.** Where there is none, ADD 5's main bug-catching step does not run.
- **Cost.** 1.44x tool calls and 1.45x wall time. ADD 5 runs refroze 7 times against 4.1's 2, mostly to add
  probe findings. The skill now asks for one refreeze per round; the effect is unmeasured.
- **Ignored build output** (`__pycache__`, `*.pyc`, `.lake`) is not watched, so a forged `.pyc` fools a local
  `check`. A clean CI checkout does not have it.
- A sealed directory or check file with a space in its path is refused at freeze.
- The two failed hidden tests (list returned inside an object) look like chance at this sample size.
