import pathlib, sys
sys.path.insert(0, "/home/user/ADD/benchmark/hard")
import run
out = pathlib.Path("/tmp/h")
arms = {"41": "40a6f23a", "5": sys.argv[1]}
src = {k: run.source_of(out, k, v) for k, v in arms.items()}
# order mixed so a workspace name does not give its arm away
plan = [("5","ledger"),("41","ledger"),("41","share"),("5","share"),("41","ledger"),("5","ledger"),
        ("5","share"),("41","share"),("5","ledger"),("41","ledger"),("41","share"),("5","share")]
with open(out / "map.txt", "w") as m:
    for i, (arm, task) in enumerate(plan, 1):
        run.workspace(out, f"w{i}", src[arm], task)
        m.write(f"w{i} {arm} {task}\n")
