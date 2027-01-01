import json, os, re, subprocess, sys
R, B = "/tmp/m5", "/tmp/tmp.sUlg2y5NAt"
stage1 = {"ws3": "b2835e7", "ws4": "046dece", "ws7": "c4a8db0", "ws8": "182f677"}

def export(w, rev, tag):
    d = f"{R}/score/{w}-{tag}"
    os.makedirs(d, exist_ok=False)
    p = subprocess.run(f"git -C {R}/ws/{w} archive {rev} | tar -x -C {d}", shell=True, check=True)
    return d

def run(ws, path, k=None):
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--rootdir", "/tmp/m5",
           "-rf", "--tb=no", path] + (["-k", k] if k else [])
    env = {**os.environ, "BENCH_WORKSPACE": ws, "PYTHONPATH": B}
    o = subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=R + "/tools", timeout=600).stdout
    n = lambda w: int((re.search(rf"(\d+) {w}", o.strip().splitlines()[-1]) or [0, 0])[1])
    fails = [l.split("::", 1)[1].split(" - ")[0] for l in o.splitlines() if l.startswith(("FAILED", "ERROR")) and "::" in l]
    return [n("passed"), n("passed") + n("failed") + n("error"), fails]

out = {}
for line in open(f"{R}/map.txt"):
    w, arm, task = line.split()
    r = {"arm": arm, "task": task}
    W = f"{B}/benchmark/workload"
    if task == "amb":
        d = export(w, "HEAD", "final")
        r["oracle"] = run(d, f"{W}/amb1/oracle")
        r["edge"] = run(d, f"{W}/amb1/edge")
        r["probes"] = run(d, f"{R}/hidden/probes.py", "amb1")
        r["amb"] = json.loads(subprocess.run([sys.executable, f"{R}/tools/amb.py", d], capture_output=True, text=True).stdout)
    else:
        d1 = export(w, stage1[w], "wm1")
        d = export(w, "HEAD", "final")
        r["wm1"] = run(d1, f"{W}/wm1/oracle")
        r["edge"] = run(d1, f"{W}/wm1/edge")
        r["oracle"] = run(d, f"{W}/wm2/oracle")
        r["probes"] = run(d, f"{R}/hidden/probes.py", "wm2")
    out[w] = r
    print(w, json.dumps(r), flush=True)
json.dump(out, open(f"{R}/score/results.json", "w"), indent=1)
