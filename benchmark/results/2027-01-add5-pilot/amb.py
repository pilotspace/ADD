import json, sys
sys.path.insert(0, "/tmp/tmp.sUlg2y5NAt")
from benchmark.workload.amb1.ambiguity import AMBIGUITIES
from benchmark.workload._oracle_lib import isolated_workspace, running_app
ws = sys.argv[1]
out = {}
for a in AMBIGUITIES:
    hit = []
    for name, probe in a["readings"].items():
        with isolated_workspace(ws) as c, running_app(str(c)) as base:
            try:
                if probe(base, str(c)):
                    hit.append(name)
            except Exception as e:
                pass
    got = hit[0] if len(hit) == 1 else "neither" if not hit else "both"
    out[a["id"]] = [got, got == a["defensible"]]
print(json.dumps(out))
