# ADD 5 against ADD 4.1.1 on the harder tasks (2027-01-01)

Two tasks (ledger, document sharing), 3 builds per version per task, 12 builds.

## Result
| | ADD 4.1.1 | ADD 5 |
|---|---|---|
| Hidden tests failed (of 90 per version) | 0 | 0 |
| Blind review: medium defects | 1 | 0 |
| Blind review: low defects | 6 | 7 |
| Builds with at least one defect (of 6) | 3 | 2 |
| Tokens | 499,953 | 618,913 (1.24x) |
| Tool calls | 45 | 62 |
| Builder seconds, summed | 805 | 1,011 |

The bar was strictly fewer hidden failures for ADD 5 at no more than 1.3x the tokens. It is
**not met**: both versions failed nothing. The blind review is about a tie and was added after the
hidden scores (see `.add/tasks/measure-hard.md`), so it guides changes and proves nothing.
No high-severity defect in any build. The defects were all at the input boundary: a truncated body
accepted, conflicting `Content-Length`, whitespace in a header defeating idempotency, `-Infinity`
accepted as JSON, a recursion crash on deep nesting, an HTML error page.

## What this cannot tell you
- The tasks are too easy for this model to separate the versions. Small n.
- Builders were subagents with no way to start their own, so the independent second reader never ran
  in any of the 12 builds. All recorded RISK-ACCEPTED or said so in their report.
- No dollar cost, no process isolation from this repository, reviewers started by the orchestrator.

## Files
`setup.py`, `score.py` (paths are this run's), `map.txt`, `blind.txt`, `hidden.json`,
`probe_ledger.py`, `probe_share.py`, `results.json`.
