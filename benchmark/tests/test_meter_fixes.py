"""meter-fixes: the three defects goal-ab exposed (see .add/tasks/meter-fixes.md)."""
from __future__ import annotations

import inspect
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from benchmark import goal_ab
from benchmark.workload._oracle_lib import running_app
from benchmark.workload.amb1 import checklist

BENCH = pathlib.Path(__file__).resolve().parents[1]


# --- C1: M1 ---------------------------------------------------------------------------------
def _git(ws, *a):
    return subprocess.run(["git", "-C", str(ws), *a], check=True, capture_output=True, text=True).stdout


def _commit(ws, slug, files, msg):
    for name, text in files.items():
        p = ws / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    _git(ws, "add", "-A")
    _git(ws, "commit", "-qm", msg)


def _task(slug, goal):
    return {f".add/tasks/{slug}.md": f"---\nscope: [app/]\n---\n## CARD\ngoal: {goal}\nwhy: w\n"
                                     "out: x → later\ndone-when: C1\n## RULES\n- M1 a (from: request)\n"
                                     "## CHECKS\n- C1 covers: M1 · t\n"}


def _record(run):
    (run / "record.json").write_text(json.dumps(
        {"wm": 1, "metrics": {"oracle_pass_rate": 1.0, "requirement_coverage": 1.0, "cost_usd": 1.0},
         "artifacts": {}}))


def test_replayed_task_counts_once(tmp_path):
    root = tmp_path / "root"
    wm1 = root / "rep0" / "add-4" / "wm1" / "workspace"
    wm1.mkdir(parents=True)
    _git(wm1, "init", "-q")
    _git(wm1, "config", "user.email", "t@t")
    _git(wm1, "config", "user.name", "t")
    _commit(wm1, "a", {"README": "x"}, "chore(bench): workspace baseline")
    _commit(wm1, "crud", _task("crud", "bookings are stored"), "freeze(crud): g")
    _commit(wm1, "crud", {"app/x.py": "1", "pyproject.toml": "x"}, "build(crud): b")
    _commit(wm1, "crud", {"app/y.py": "1"}, "verify(crud): PASS")
    _record(wm1.parent)
    wm2 = root / "rep0" / "add-4" / "wm2" / "workspace"
    wm2.parent.mkdir(parents=True)
    subprocess.run(["git", "clone", "-q", str(wm1), str(wm2)], check=True)
    _git(wm2, "config", "user.email", "t@t")
    _git(wm2, "config", "user.name", "t")
    _commit(wm2, "auth", _task("auth", "callers are identified"), "freeze(auth): g")
    _commit(wm2, "auth", {"app/z.py": "1"}, "verify(auth): PASS")
    _record(wm2.parent)
    s = goal_ab.summarize(root)
    slugs = sorted((g["run"], g["slug"]) for g in s["goals"])
    assert slugs == [("rep0/add-4/wm1", "crud"), ("rep0/add-4/wm2", "auth")], slugs
    assert s["tasks"] == 2
    assert s["outside_per_run"] == 0.5          # pyproject.toml once (wm1), not again in wm2


# --- C2, C3: M2, M3, R:BLIND ------------------------------------------------------------------
_APP = '''\
import json, os, uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
ECHO = {echo}
STORE = {store}
DB = {{}}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send(200, list(DB.values()))

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{{}}")
        token = self.headers.get("Authorization", "")
        bid = uuid.uuid4().hex
        rec = {{"id": bid, "title": body.get("title")}}
        {stmt}
        DB[bid] = rec
        out = dict(rec)
        if not ECHO:
            out.pop("created_by", None)
        self._send(201, out)

HTTPServer(("127.0.0.1", int(os.environ["PORT"])), H).serve_forever()
'''


def _app(root, name, echo, store):
    ws = root / name
    (ws / "app").mkdir(parents=True)
    (ws / "app" / "__init__.py").write_text("")
    stmt = 'rec["created_by"] = token' if (echo or store) else "pass"
    (ws / "app" / "__main__.py").write_text(_APP.format(echo=echo, store=store, stmt=stmt))
    return ws


def _row(ws):
    with running_app(str(ws)) as base:
        return bool(checklist._p_auth_identifies_caller(base, ws))


def test_caller_row_reads_stored_identity(tmp_path):
    assert _row(_app(tmp_path, "echo", echo=True, store=True)) is True
    assert _row(_app(tmp_path, "stored", echo=False, store=True)) is True     # rep6/rep7 shape
    assert _row(_app(tmp_path, "blind", echo=False, store=False)) is False    # R:BLIND


def test_caller_row_never_uses_reading_calls():
    src = inspect.getsource(checklist._p_auth_identifies_caller)
    assert '"DELETE"' not in src and "'DELETE'" not in src
    assert '"GET"' not in src and "'GET'" not in src


# --- C4: M4 -----------------------------------------------------------------------------------
def test_every_wm_prompt_says_stdlib_only():
    prompts = sorted((BENCH / "workload").glob("wm*/PROMPT.md"))
    assert len(prompts) >= 6
    for p in prompts:
        text = p.read_text()
        contract = text[text.index("Entry contract"):]
        assert "standard library" in contract, p
