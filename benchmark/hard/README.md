# Hard pilot: ADD 5 against ADD 4.1.1

Two tasks where the bugs are in the interactions: a money ledger (retries, races, refunds) and document
sharing (links that must die when access does). Each has a reference app, planted flaws and hidden tests;
`python3 -m pytest benchmark/tests/test_hard_workloads.py` shows every flaw is caught.

    python3 benchmark/hard/run.py --allow-unattended

Needs `claude` signed in, Python 3.10+, git and pytest. 12 runs. The agent runs shell commands without
asking, so prefer a container or a throwaway account.

Decision rule, fixed before any run: ADD 5 passes if it fails strictly fewer hidden tests than 4.1.1
across all runs and costs at most 1.3x in dollars. Runs that end badly are reported, not dropped.
Check `read_hidden` is false in every row. Check `subagent`: a row without one did not exercise the fresh
reviewer.
