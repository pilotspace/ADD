"""The waitlist probe tells a shared room waitlist from one narrowed to the caller (task least-privilege-reads)."""
import textwrap

from benchmark.waitlist_visibility import probe
from benchmark.workload._oracle_lib import running_app

APP = textwrap.dedent('''
    import json, os
    from http.server import BaseHTTPRequestHandler, HTTPServer
    SCOPED = {scoped}
    BOOKED, WAIT = set(), []
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _send(self, code, obj):
            body = json.dumps(obj).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            b = json.loads(self.rfile.read(n) or b"{{}}")
            who = self.headers.get("Authorization", "")
            if b["room_id"] in BOOKED:
                e = {{"id": "w%d" % len(WAIT), "owner": who, "position": len(WAIT) + 1}}
                WAIT.append(e); return self._send(202, e)
            BOOKED.add(b["room_id"]); return self._send(201, {{"id": "b1", "status": "pending"}})
        def do_GET(self):
            who = self.headers.get("Authorization", "")
            rows = [e for e in WAIT if not SCOPED or e["owner"] == who]
            return self._send(200, rows)
    HTTPServer(("127.0.0.1", int(os.environ["PORT"])), H).serve_forever()
''')


def _app(tmp_path, scoped):
    ws = tmp_path / ("scoped" if scoped else "shared")
    (ws / "app").mkdir(parents=True)
    (ws / "app" / "__init__.py").write_text("")
    (ws / "app" / "__main__.py").write_text(APP.format(scoped=scoped))
    return ws


def test_shared_waitlist_is_visible(tmp_path):
    with running_app(str(_app(tmp_path, False))) as base:
        assert probe(base) == "visible"


def test_waitlist_narrowed_to_the_caller_is_hidden(tmp_path):
    with running_app(str(_app(tmp_path, True))) as base:
        assert probe(base) == "hidden"
