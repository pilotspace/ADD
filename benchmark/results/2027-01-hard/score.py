import json, pathlib, shutil, subprocess, sys
sys.path.insert(0, "/home/user/ADD/benchmark/hard")
import run
H = pathlib.Path("/tmp/h"); tag = sys.argv[1]
rows = {}
for line in open(H / "map.txt"):
    w, arm, task = line.split()
    rev = subprocess.run(["git", "-C", str(H/"ws"/w), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    d = H / f"score-{tag}" / w; d.mkdir(parents=True)
    subprocess.run(f"git -C {H}/ws/{w} archive {rev} | tar -x -C {d}", shell=True, check=True)
    passed, failed = run.score(d, task)
    rows[w] = {"arm": arm, "task": task, "rev": rev[:8], "passed": passed, "failed": failed}
    print(w, arm, task, passed, failed, flush=True)
(H / f"score-{tag}" / "results.json").write_text(json.dumps(rows, indent=1))
