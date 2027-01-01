import pathlib, subprocess, sys
sys.path.insert(0, "/home/user/ADD/benchmark/hard")
import run
out = pathlib.Path("/tmp/h/unseen")
src = {k: run.source_of(out, k, v) for k, v in {"old": "915c23e3", "new": sys.argv[1]}.items()}
task = (out / "TASK.md").read_text()
with open(out / "map.txt", "w") as m:
    for i, arm in enumerate(["new", "old", "old", "new", "old", "new"], 1):
        run.workspace(out, f"u{i}", src[arm], "ledger")
        ws = out / "ws" / f"u{i}"
        (ws / "TASK.md").write_text(task)
        subprocess.run(["git", "-C", str(ws), "commit", "-qam", "task"], check=True)
        m.write(f"u{i} {arm}\n")
