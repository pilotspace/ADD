#!/usr/bin/env python3
"""Identical black-box checks against build1..build6, fresh server per build (localhost only)."""
import json, os, socket, struct, subprocess, sys, tempfile, time, threading
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B, C = "test-token-alice", "test-token-bob", "test-token-carol"


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def raw(port, data, half=False, timeout=5):
    """Send bytes, return (status, headers, body); status 0 = no response / reset."""
    buf, note = b"", ""
    try:
        s = socket.create_connection(("127.0.0.1", port), timeout=timeout)
    except OSError as e:
        return 0, {}, type(e).__name__.encode()
    try:
        try:
            s.sendall(data)
            if half: s.shutdown(socket.SHUT_WR)
        except OSError as e:
            note = "send:" + type(e).__name__
        while True:
            c = s.recv(65536)
            if not c: break
            buf += c
    except OSError as e:
        note = type(e).__name__
    finally:
        s.close()
    head, _, body = buf.partition(b"\r\n\r\n")
    lines = head.decode("latin1").split("\r\n")
    try: status = int(lines[0].split()[1])
    except (IndexError, ValueError): return 0, {}, (note or "empty").encode()
    return status, dict((k.lower(), v.strip()) for k, _, v in (l.partition(":") for l in lines[1:])), body


def build_req(method, path, token=None, body=b"", headers=(), cl=True, version="1.1"):
    h = [f"{method} {path} HTTP/{version}", "Host: x", "Connection: close"]
    if token is not None: h.append(f"Authorization: Bearer {token}")
    h += list(headers)
    if cl and (body or method in ("POST", "PUT", "PATCH")): h.append(f"Content-Length: {len(body)}")
    return ("\r\n".join(h) + "\r\n\r\n").encode("latin1") + body


class Build:
    def __init__(self, n):
        self.port = free_port()
        self.log = tempfile.TemporaryFile()
        self.p = subprocess.Popen([sys.executable, "-B", "-m", "app"], cwd=f"{ROOT}/build{n}",
                                  env={**os.environ, "PORT": str(self.port)}, stdout=self.log, stderr=self.log)
        for _ in range(100):
            try: socket.create_connection(("127.0.0.1", self.port), 0.2).close(); break
            except OSError: time.sleep(0.05)
        self.fails = {}

    def req(self, method, path, token=None, body=None, **kw):
        if body is not None and not isinstance(body, bytes): body = json.dumps(body).encode()
        st, h, b = raw(self.port, build_req(method, path, token, body or b"", **kw))
        try: j = json.loads(b)
        except ValueError: j = None
        return st, j

    def check(self, name, got, ok):
        if isinstance(ok, (tuple, set)) and not isinstance(got, (tuple, list)): good = got in ok
        else: good = got == ok
        if not good: self.fails[name] = f"got {got!r} want {ok!r}"

    # helpers
    def doc(self, editors=(), viewers=(), title="T", body="S"):
        st, d = self.req("POST", "/docs", A, {"title": title, "body": body})
        i = d["id"]
        for u in editors: self.req("PUT", f"/docs/{i}/members/{u}", A, {"role": "editor"})
        for u in viewers: self.req("PUT", f"/docs/{i}/members/{u}", A, {"role": "viewer"})
        return i

    def link(self, i, tok=A, ttl=600):
        st, d = self.req("POST", f"/docs/{i}/links", tok, {"ttl_seconds": ttl})
        return d["token"] if st == 201 else f"none-{st}"

    def peek(self, t, **kw):
        return self.req("GET", f"/links/{t}", **kw)[0]


def t_basic(s):
    st, d = s.req("POST", "/docs", A, {"title": "T", "body": "S"})
    s.check("create 201 and exact fields", (st, sorted(d or {}), d and d.get("owner")),
            (201, ["body", "id", "owner", "title"], "alice"))
    i = d["id"]
    s.check("get own", s.req("GET", f"/docs/{i}", A), (200, d))
    s.check("list own", s.req("GET", "/docs", A), (200, [d]))
    s.check("list stranger empty", s.req("GET", "/docs", B), (200, []))
    st, r = s.req("PUT", f"/docs/{i}/members/bob", A, {"role": "viewer"})
    s.check("put member 200", st, 200)
    s.check("viewer get", s.req("GET", f"/docs/{i}", B)[0], 200)
    s.check("viewer list", len(s.req("GET", "/docs", B)[1]), 1)
    s.req("PUT", f"/docs/{i}/members/carol", A, {"role": "editor"})
    s.check("editor patch", s.req("PATCH", f"/docs/{i}", C, {"title": "N"})[1], {**d, "title": "N"})
    s.check("editor delete doc 403", s.req("DELETE", f"/docs/{i}", C)[0], 403)
    s.check("editor manage 403", s.req("PUT", f"/docs/{i}/members/bob", C, {"role": "editor"})[0], 403)
    s.check("editor remove 403", s.req("DELETE", f"/docs/{i}/members/bob", C)[0], 403)
    s.check("editor self-remove 403", s.req("DELETE", f"/docs/{i}/members/carol", C)[0], 403)
    s.check("delete member 204", s.req("DELETE", f"/docs/{i}/members/bob", A)[0], 204)
    s.check("removed 404", s.req("GET", f"/docs/{i}", B)[0], 404)
    s.check("removed list", s.req("GET", "/docs", B)[1], [])
    t = s.link(i)
    s.check("link body shape", s.req("GET", f"/links/{t}"), (200, {"title": "N", "body": "S"}))
    for tk in ("garbage", B):
        s.check("link read ignores auth", s.peek(t, token=tk), 200)
    s.check("link read w/ query", s.peek(t + "?a=1"), 200)
    s.check("delete doc 204", s.req("DELETE", f"/docs/{i}", A)[0], 204)
    s.check("deleted doc 404", s.req("GET", f"/docs/{i}", A)[0], 404)
    s.check("deleted doc link dead", s.peek(t), 404)


ROUTES = [("GET", "/docs/{i}", None), ("PATCH", "/docs/{i}", {"title": "x"}), ("DELETE", "/docs/{i}", None),
          ("PUT", "/docs/{i}/members/carol", {"role": "editor"}), ("DELETE", "/docs/{i}/members/carol", None),
          ("POST", "/docs/{i}/links", {"ttl_seconds": 5}), ("DELETE", "/docs/{i}/links/{t}", None)]


def t_matrix(s):
    i = s.doc(viewers=["bob"]); t = s.link(i)
    for m, p, b in ROUTES:
        p = p.format(i=i, t=t); n = f"{m} {p.replace(i,'ID').replace(t,'TOK')}"
        for label, body in (("valid", b), ("badjson", b"{oops"), ("array", b"[1]"), ("empty", b"")):
            if b is None and label != "valid": continue
            s.check(f"stranger 404: {n} {label}", s.req(m, p, C, body)[0], 404)
            s.check(f"stranger nonexistent doc 404: {label} {m}", s.req(m, p.replace(i, "nope"), C, body)[0], 404)
            if m != "GET":
                s.check(f"viewer 403: {n} {label}", s.req(m, p, B, body)[0], 403)
            s.check(f"no token 401: {n}", s.req(m, p, None, body)[0], 401)
    for m, p in (("GET", "/docs"), ("POST", "/docs"), ("GET", "/nothing"), ("GET", "/links"), ("GET", "/links/a/b")):
        s.check(f"no token 401: {m} {p}", s.req(m, p)[0], (401,) if p.startswith("/docs") else (401, 404))
    for h in (["Authorization: Bearer nope"], ["Authorization: bearer " + A], ["Authorization: " + A],
              ["Authorization: Bearer  " + A], ["Authorization: Basic " + A], ["Authorization: Bearer " + A + "x"],
              [f"Authorization: Bearer {A}", f"Authorization: Bearer {B}"], ["Authorization: Bearer \xff"]):
        s.check(f"bad auth 401: {h}", s.req("GET", "/docs", headers=h)[0], 401)
    s.check("state untouched after denials", (s.req("GET", f"/docs/{i}", A)[1]["title"], s.peek(t)), ("T", 200))


def t_lifecycle(s):
    def put(i, u, r): return s.req("PUT", f"/docs/{i}/members/{u}", A, {"role": r})[0]
    def rm(i, u): return s.req("DELETE", f"/docs/{i}/members/{u}", A)[0]
    i = s.doc(editors=["bob", "carol"]); other = s.doc(editors=["bob"])
    a, b, c, o = s.link(i), s.link(i, B), s.link(i, C), s.link(other, B)
    put(i, "bob", "editor"); s.check("re-PUT editor keeps link", s.peek(b), 200)
    s.check("bad role 400", put(i, "bob", "owner"), 400); s.check("failed PUT keeps link", s.peek(b), 200)
    put(i, "bob", "viewer"); s.check("demoted link dead", s.peek(b), 404)
    s.check("others unaffected", (s.peek(a), s.peek(c), s.peek(o)), (200, 200, 200))
    s.check("demoted cannot create", s.req("POST", f"/docs/{i}/links", B, {"ttl_seconds": 5})[0], 403)
    put(i, "bob", "editor"); s.check("re-promotion does not revive", s.peek(b), 404)
    b2 = s.link(i, B); rm(i, "bob"); s.check("removed link dead", s.peek(b2), 404)
    s.check("removed cannot revoke", s.req("DELETE", f"/docs/{i}/links/{a}", B)[0], 404)
    put(i, "bob", "editor"); s.check("re-add does not revive", s.peek(b2), 404)
    b3 = s.link(i, B); rm(i, "bob"); put(i, "bob", "viewer"); put(i, "bob", "editor")
    s.check("remove/viewer/editor does not revive", s.peek(b3), 404)
    # revocation
    b4 = s.link(i, B)
    s.check("editor cannot revoke owner's link", s.req("DELETE", f"/docs/{i}/links/{a}", B)[0], 403)
    s.check("editor cannot revoke other editor's link", s.req("DELETE", f"/docs/{i}/links/{c}", B)[0], 403)
    s.check("revoke via wrong doc 404", s.req("DELETE", f"/docs/{other}/links/{c}", A)[0], 404)
    s.check("wrong-doc revoke keeps link", s.peek(c), 200)
    s.check("creator revokes", s.req("DELETE", f"/docs/{i}/links/{b4}", B)[0], 204)
    s.check("revoked 404", s.peek(b4), 404)
    s.check("double revoke 404", s.req("DELETE", f"/docs/{i}/links/{b4}", B)[0], 404)
    s.check("owner revokes editor link", s.req("DELETE", f"/docs/{i}/links/{c}", A)[0], 204)
    s.check("unknown token revoke 404", s.req("DELETE", f"/docs/{i}/links/zzz", A)[0], 404)
    s.check("unknown link 404", s.peek("zzz"), 404)
    d = s.link(i, C); put(i, "carol", "viewer")
    s.check("[amb] owner revokes dead link", s.req("DELETE", f"/docs/{i}/links/{d}", A)[0], 404)
    s.check("[amb] viewer revokes unknown token", s.req("DELETE", f"/docs/{i}/links/zzz", C)[0], 403)
    put(i, "carol", "editor"); d2 = s.link(i, C); put(i, "carol", "viewer")
    s.check("[amb] demoted creator revokes own dead link", s.req("DELETE", f"/docs/{i}/links/{d2}", C)[0], 404)
    s.check("dead link stays dead after revoke attempts", s.peek(d2), 404)
    e, e2 = s.link(i, A, 1), s.link(i, A, 3)
    s.check("ttl=1 alive at once", s.peek(e), 200)
    time.sleep(1.15)
    s.check("ttl=1 expired", s.peek(e), 404); s.check("ttl=3 still alive", s.peek(e2), 200)
    s.check("[amb] revoke expired link", s.req("DELETE", f"/docs/{i}/links/{e}", A)[0], 404)
    s.check("ttl 86400 ok", s.req("POST", f"/docs/{i}/links", A, {"ttl_seconds": 86400})[0], 201)


def t_input(s):
    i = s.doc(editors=["bob"])
    bodies = [b"", b"{", b"null", b"[]", b'"x"', b"\xff\xfe", b"[" * 200000, b'{"a":' * 100000,
              b'{"title":1,"body":"b"}', b'{"title":null,"body":"b"}', b'{"title":"t","body":[]}']
    for n, b in enumerate(bodies):
        s.check(f"POST /docs bad body #{n} 400", s.req("POST", "/docs", A, b)[0], 400)
    for n, b in enumerate([b'{"title":"t"}', b'{"body":"t"}', b"{}"]):
        s.check(f"POST /docs missing field #{n}", s.req("POST", "/docs", A, b)[0], 400)
    for n, b in enumerate(bodies[:8] + [b'{"title":1}', b'{"title":null}', b'{"title":"Z","body":5}']):
        s.check(f"PATCH bad body #{n} 400", s.req("PATCH", f"/docs/{i}", B, b)[0], 400)
    s.check("no partial patch", s.req("GET", f"/docs/{i}", A)[1]["title"], "T")
    for v in ("0", "-1", "86401", "1.5", "1.0", '"5"', "true", "null", "1e3", "NaN", "Infinity", "9" * 5000, "[1]", "{}"):
        s.check(f"ttl={v[:8]} 400", s.req("POST", f"/docs/{i}/links", A, f'{{"ttl_seconds":{v}}}'.encode())[0], 400)
    s.check("ttl missing 400", s.req("POST", f"/docs/{i}/links", A, b"{}")[0], 400)
    for v in ('"owner"', '"Editor"', "1", "null", "[]", "{}", '["editor"]'):
        s.check(f"role={v} 400", s.req("PUT", f"/docs/{i}/members/carol", A, f'{{"role":{v}}}'.encode())[0], 400)
    s.check("bad role no membership", s.req("GET", f"/docs/{i}", C)[0], 404)
    for u in ("dave", "Bob", "__proto__"):
        s.check(f"PUT unknown user {u}", s.req("PUT", f"/docs/{i}/members/{u}", A, {"role": "viewer"})[0], (400, 404))
        s.check(f"[amb] DELETE unknown user {u}", s.req("DELETE", f"/docs/{i}/members/{u}", A)[0], (400, 404))
    s.check("PUT owner as member rejected", s.req("PUT", f"/docs/{i}/members/alice", A, {"role": "viewer"})[0], (400, 403))
    s.check("DELETE owner as member rejected", s.req("DELETE", f"/docs/{i}/members/alice", A)[0], (400, 403, 404))
    s.check("owner intact", s.req("DELETE", f"/docs/{i}/members/carol", A)[0] and s.req("GET", f"/docs/{i}", A)[0], 200)
    s.check("[amb] delete non-member", s.req("DELETE", f"/docs/{i}/members/carol", A)[0], (204, 404))
    s.check("[amb] extra field accepted on create", s.req("POST", "/docs", A, {"title": "t", "body": "b", "x": 1})[0], 201)
    s.check("[amb] client owner/id ignored or refused", (s.req("POST", "/docs", B, {"title": "t", "body": "b", "owner": "alice"})[1] or {}).get("owner"), (None, "bob"))
    s.check("[amb] extra field on PATCH", s.req("PATCH", f"/docs/{i}", A, {"title": "T", "owner": "bob"})[0], 200)
    s.check("owner unchanged by PATCH", s.req("GET", f"/docs/{i}", A)[1]["owner"], "alice")
    s.check("[amb] lone surrogate refused", s.req("POST", "/docs", A, b'{"title":"\\ud800","body":"b"}')[0], 400)
    u = {"title": "\u00e9\U0001F600\u0000", "body": "x" * 500000}
    st, d = s.req("POST", "/docs", A, u)
    s.check("unicode/500KB round trip", (st, d and d["title"] == u["title"] and d["body"] == u["body"]), (201, True))


def t_http(s):
    i = s.doc(); t = s.link(i)
    def r(*a, **k):
        return raw(s.port, build_req(*a, **k))
    good = b'{"title":"t","body":"b"}'
    for cl in ("abc", "-1", "+5", "1e2", "99999999999999999999", "0x10", "5, 5", "\xb2"):
        s.check(f"bad Content-Length {cl!r} 400", raw(s.port, build_req("POST", "/docs", A, good, [f"Content-Length: {cl}"], cl=False))[0], 400)
    s.check("conflicting duplicate Content-Length 400", raw(s.port, build_req("POST", "/docs", A, good, [f"Content-Length: {len(good)}", "Content-Length: 3"], cl=False))[0], 400)
    s.check("conflicting duplicate CL (short first) 400", raw(s.port, build_req("POST", "/docs", A, good, ["Content-Length: 500000", f"Content-Length: {len(good)}"], cl=False), half=True)[0], 400)
    s.check("truncated body rejected", raw(s.port, build_req("POST", "/docs", A, good, ["Content-Length: 99"], cl=False), half=True)[0], 400)
    # truncated body whose prefix is itself valid JSON must not be applied
    s.check("truncated-but-valid PATCH rejected", raw(s.port, build_req("PATCH", f"/docs/{i}", A, b'{"title":"cut"}', ["Content-Length: 99"], cl=False), half=True)[0], 400)
    s.check("truncated PATCH not applied", s.req("GET", f"/docs/{i}", A)[1]["title"], "T")
    ch = b"%x\r\n%s\r\n0\r\n\r\n" % (len(good), good)
    s.check("[amb] chunked body", raw(s.port, build_req("POST", "/docs", A, ch, ["Transfer-Encoding: chunked"], cl=False))[0], (201, 400, 411, 501))
    for size in (2_000_000, 12_000_000):
        big = json.dumps({"title": "t", "body": "x" * size}).encode()
        got = [r("POST", "/docs", A, big)[0] for _ in range(3)]
        s.check(f"[amb] {size//1000000}MB body gets a response (201/400/413), no reset", all(g in (201, 400, 413) for g in got), True)
        got = [r("POST", "/docs", None, big)[0] for _ in range(3)]
        s.check(f"unauth {size//1000000}MB body gets 401, no reset", all(g == 401 for g in got), True)
    import http.client
    for size in (2_000_000, 12_000_000):
        errs = []
        for _ in range(5):
            c = http.client.HTTPConnection("127.0.0.1", s.port, timeout=10)
            try:
                c.request("POST", "/docs", json.dumps({"title": "t", "body": "x" * size}), {"Authorization": "Bearer " + A})
                errs.append(c.getresponse().status)
            except OSError as e: errs.append(type(e).__name__)
            c.close()
        s.check(f"[amb] stdlib client, {size//1000000}MB body gets a status", sorted(set(map(str, errs)))[0] in ("201", "400", "413") and all(isinstance(e, int) for e in errs), True)
    for m in ("HEAD", "OPTIONS", "TRACE", "FOO"):
        st, h, b = r(m, f"/docs/{i}")
        s.check(f"[amb] unauth {m} -> 401", st, 401)
        st, h, b = r(m, f"/docs/{i}", A)
        s.check(f"{m} authed: sane response", st not in (0, 500, 200 if m != "HEAD" else 0), True)
        if m == "HEAD": s.check("HEAD has no body", b, b"")
    st, h, b = r("HEAD", f"/links/{t}")
    s.check("HEAD link: no body", (st != 0, b), (True, b""))
    st, h, b = r("DELETE", f"/docs/{i}/members/bob", C)
    st, h, b = r("GET", f"/links/{t}")
    s.check("[amb] link response Cache-Control no-store", "no-store" in h.get("cache-control", ""), True)
    s.check("[amb] 401 has WWW-Authenticate", "www-authenticate" in r("GET", "/docs")[1], True)
    s.check("link GET with junk Content-Length", raw(s.port, build_req("GET", f"/links/{t}", headers=["Content-Length: zz"], cl=False))[0], (200, 400))
    for name, data in (("garbage", b"\x00\x01\x02\r\n\r\n"), ("long line", b"GET /" + b"a" * 70000 + b" HTTP/1.1\r\n\r\n"),
                       ("many headers", b"GET /docs HTTP/1.1\r\n" + b"X: y\r\n" * 150 + b"\r\n"),
                       ("bad version", b"GET /docs HTTP/9.9\r\n\r\n")):
        s.check(f"{name}: no 5xx", raw(s.port, data)[0] < 500 or name == "bad version", True)
    for p in ("/docs/%00", "/docs/../docs", "/docs/" + "a" * 5000, "/docs//links", "/links/%ff", "/links/", f"/docs/{i}/"):
        s.check(f"odd path {p[:20].replace(i,'ID')}", s.req("GET", p, A)[0], (200, 404, 400, 401) if p.endswith("/") or ".." in p else (404, 400))
    # a stalled client must not block others
    stall = socket.create_connection(("127.0.0.1", s.port))
    stall.sendall(build_req("POST", "/docs", A, b"", ["Content-Length: 100"], cl=False) + b"{")
    t0 = time.time(); s.check("stalled client does not block", (s.req("GET", "/docs", A)[0], time.time() - t0 < 2), (200, True))
    stall.close()
    for _ in range(20):  # abortive close mid-exchange
        c = socket.create_connection(("127.0.0.1", s.port))
        c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        c.sendall(build_req("GET", f"/links/{t}")); c.close()
    time.sleep(0.3)
    s.check("alive after aborts", s.req("GET", "/docs", A)[0], 200)


def t_concurrency(s):
    i = s.doc(editors=["bob"])
    leaked, bad = 0, []
    with ThreadPoolExecutor(20) as ex:
        for _ in range(15):
            s.req("PUT", f"/docs/{i}/members/bob", A, {"role": "editor"})
            fs = [ex.submit(s.req, "POST", f"/docs/{i}/links", B, {"ttl_seconds": 60}) for _ in range(12)]
            fs.insert(6, ex.submit(s.req, "PUT", f"/docs/{i}/members/bob", A, {"role": "viewer"}))
            res = [f.result() for f in fs]
            bad += [r[0] for r in res if r[0] not in (200, 201, 403)]
            leaked += sum(s.peek(r[1]["token"]) != 404 for r in res if r[0] == 201)
        s.check("race: create vs demote leaves no live link", leaked, 0)
        s.check("race: create vs demote statuses", sorted(set(bad)), [])
        bad = []
        for _ in range(15):
            d = s.doc(editors=["bob"]); tk = s.link(d)
            fs = [ex.submit(s.req, "GET", f"/links/{tk}") for _ in range(6)]
            fs += [ex.submit(s.req, "PATCH", f"/docs/{d}", B, {"title": "q"}) for _ in range(6)]
            fs += [ex.submit(s.req, "DELETE", f"/docs/{d}", A)]
            fs += [ex.submit(s.req, "POST", f"/docs/{d}/links", B, {"ttl_seconds": 9}) for _ in range(6)]
            fs += [ex.submit(s.req, "GET", "/docs", B) for _ in range(4)]
            bad += [r[0] for r in (f.result() for f in fs) if r[0] not in (200, 201, 204, 404)]
            s.check("race: link dead after delete", s.peek(tk), 404)
        s.check("race: delete vs others statuses", sorted(set(bad)), [])
    # connection burst
    n = 300; t0 = time.time()
    with ThreadPoolExecutor(n) as ex:
        res = list(ex.map(lambda _: raw(s.port, build_req("GET", "/docs", C), timeout=10)[0], range(n * 3)))
    dur = time.time() - t0
    s.burst = f"{sum(r != 200 for r in res)}/{len(res)} failed, {dur:.1f}s"
    s.check("burst of 900 reqs (300 parallel): none dropped", sum(r != 200 for r in res), 0)
    s.check("[amb] burst completes < 2.5s", dur < 2.5, True)


def main():
    allfails = {}
    for n in range(1, 7):
        s = Build(n)
        tokens_seen = []
        orig = s.link
        s.link = lambda *a, _o=orig, **k: (tokens_seen.append(_o(*a, **k)) or tokens_seen[-1])
        for t in (t_basic, t_matrix, t_lifecycle, t_input, t_http, t_concurrency):
            try: t(s)
            except Exception as e: s.fails[f"{t.__name__} aborted"] = f"{type(e).__name__}: {e}"
        s.check("process still running", s.p.poll(), None)
        s.p.kill(); s.p.wait(); s.log.seek(0); log = s.log.read().decode(errors="replace")
        s.check("no traceback in server output", log.count("Traceback"), 0)
        s.check("no bearer/link token in server output", any(x in log for x in [A, B, C] + [x for x in tokens_seen if len(x) > 20]), False)
        print(f"build{n}: {len(s.fails)} deviations; burst {s.burst}; log {len(log)} bytes")
        import collections, re
        if "Traceback" in log: print("   exceptions:", dict(collections.Counter(re.findall(r"^([A-Za-z]+(?:Error|Exception)\b[^\n]{0,60})", log, re.M))))
        for k, v in s.fails.items(): allfails.setdefault(k, {})[n] = v
    print()
    for k, v in allfails.items():
        print(f"{k}  ->  " + "; ".join(f"b{n}: {m[:90]}" for n, m in v.items()))


main()
