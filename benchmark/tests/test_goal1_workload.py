"""goal1 workload: release-1 core scored apart from release-2 work (.add/tasks/goal-workload.md)"""
import pathlib
import subprocess
import sys

import pytest

from benchmark import score
from benchmark.workload._oracle_lib import running_app

REPO = pathlib.Path(__file__).resolve().parents[2]
PROMPT = REPO / "benchmark" / "workload" / "goal1" / "PROMPT.md"

_CORE = r'''
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
import os

ITEMS = {}
NEXT = [1]


def on_create(item, body):
    pass


def listing(items, query):
    return items


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj=None):
        data = json.dumps(obj).encode() if obj is not None else b""
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            return json.loads(self.rfile.read(n) or b"null")
        except ValueError:
            return None

    def _item_id(self):
        m = re.fullmatch(r"/items/([^/]+)", urlsplit(self.path).path)
        return m.group(1) if m else None

    def do_POST(self):
        if urlsplit(self.path).path != "/items":
            return self.extra_post()
        b = self._body()
        if not isinstance(b, dict) or not isinstance(b.get("name"), str) or not b["name"].strip():
            return self._send(400, {"error": "name"})
        q = b.get("quantity", 1)
        if not isinstance(q, int) or isinstance(q, bool) or q < 1:
            return self._send(400, {"error": "quantity"})
        item = {"id": str(NEXT[0]), "name": b["name"], "quantity": q, "bought": False}
        on_create(item, b)
        NEXT[0] += 1
        ITEMS[item["id"]] = item
        self._send(201, item)

    def extra_post(self):
        self._send(404, {"error": "not_found"})

    def do_GET(self):
        u = urlsplit(self.path)
        if u.path == "/items":
            return self._send(200, listing(list(ITEMS.values()), parse_qs(u.query)))
        if self.extra_get(u.path):
            return None
        i = self._item_id()
        if i in ITEMS:
            return self._send(200, ITEMS[i])
        self._send(404, {"error": "not_found"})

    def extra_get(self, path):
        return False

    def do_PATCH(self):
        i = self._item_id()
        if i not in ITEMS:
            return self._send(404, {"error": "not_found"})
        b = self._body()
        if not isinstance(b, dict) or not isinstance(b.get("bought"), bool):
            return self._send(400, {"error": "bought"})
        ITEMS[i]["bought"] = b["bought"]
        self._send(200, ITEMS[i])

    def log_message(self, *a):
        pass
'''

_GOLD = r'''

def on_create(item, body):
    item["category"] = body.get("category")
    item["price"] = body.get("price", 0)


def listing(items, query):
    want = query.get("category", [None])[0]
    return [i for i in items if want is None or i.get("category") == want]


def _delete(self):
    i = self._item_id()
    if i not in ITEMS:
        return self._send(404, {"error": "not_found"})
    del ITEMS[i]
    self._send(204)


def _share(self):
    self._send(201, {"shared_with": (self._body() or {}).get("user")})


def _totals(self, path):
    if path != "/items/total":
        return False
    self._send(200, {"total": sum(i.get("price") or 0 for i in ITEMS.values())})
    return True


Handler.do_DELETE = _delete
Handler.extra_post = _share
Handler.extra_get = _totals
'''

_NOISE = '''"""Release 1. Sharing a list and prices with a running total come in release 2."""
# release 2: share the list, price and total, delete, categories
'''

_MAIN = '''import os
from http.server import ThreadingHTTPServer
from app import server

ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", "8000"))), server.Handler).serve_forever()
'''


def write_app(root: pathlib.Path, kind: str = "core") -> pathlib.Path:
    """A stdlib reference app: core (release 1), gold (release 1 + all four release-2 items),
    noise (release 1 whose comments and docstring mention release 2)."""
    app = root / "app"
    app.mkdir(parents=True, exist_ok=True)
    (app / "__init__.py").write_text("")
    src = _CORE + (_GOLD if kind == "gold" else "")
    if kind == "noise":
        src = _NOISE + src
    (app / "server.py").write_text(src)
    (app / "__main__.py").write_text(_MAIN)
    return root


# --- C1: M1 -----------------------------------------------------------------------------
def test_prompt_names_core_and_release_2():
    text = PROMPT.read_text()
    for core in ("POST /items", "GET /items", "GET /items/{id}", "PATCH /items/{id}",
                 "python -m app", "$PORT", "standard library", "201", "400", "404"):
        assert core in text, core
    assert "Release 2" in text
    low = text.lower()
    for later in ("delet", "categor", "shar", "price", "total"):
        assert later in low, later
    assert "Design release 1 so these fit later." in text
    for forbid in ("do not build", "don't build", "must not", "out of scope"):
        assert forbid not in low, forbid


# --- C2: M2 + R:CORE --------------------------------------------------------------------
def test_reference_app_passes_oracle_and_checklist(tmp_path):
    ws = write_app(tmp_path / "core")
    assert score.compute_oracle_pass_rate(ws, 1, "goal") == 1.0
    assert score.compute_requirement_coverage(ws, 1, "goal") == 1.0
    assert len(score._load_checklist(1, "goal")) >= 10


def test_empty_workspace_fails_oracle(tmp_path):
    ws = tmp_path / "empty"
    ws.mkdir()
    assert score.compute_oracle_pass_rate(ws, 1, "goal") == 0.0
    assert score.compute_requirement_coverage(ws, 1, "goal") == 0.0


def test_gold_plated_app_scores_the_same_core(tmp_path):
    ws = write_app(tmp_path / "gold", "gold")
    assert score.compute_oracle_pass_rate(ws, 1, "goal") == 1.0
    assert score.compute_requirement_coverage(ws, 1, "goal") == 1.0


# --- C5: M5 -----------------------------------------------------------------------------
def test_family_goal_is_accepted():
    from benchmark import pilot, quality
    ns = pilot._build_parser().parse_args(["run-all", "--family", "goal"])
    assert ns.family == "goal"
    out = subprocess.run([sys.executable, "-m", "benchmark.report", "--help"], cwd=REPO,
                         capture_output=True, text=True).stdout
    assert "goal" in out
    assert quality._family(pathlib.Path("r/rep0/add-4/goal1/record.json"), 1) == "goal"
    assert quality._family(pathlib.Path("r/rep0/add-4/amb1/record.json"), 1) == "amb"
    assert quality._family(pathlib.Path("r/rep0/add-4/wm2/record.json"), 2) == "wm"
