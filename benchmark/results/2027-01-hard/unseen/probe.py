#!/usr/bin/env python3
"""Same checks against all six builds; fresh server per build. Localhost only."""
import json, os, random, socket, subprocess, sys, threading, time, tempfile
from concurrent.futures import ThreadPoolExecutor as TP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B, R = "alice", "bob", "root"

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

class Srv:
    def __init__(s, name):
        s.port = free_port(); s.log = tempfile.TemporaryFile()
        s.p = subprocess.Popen([sys.executable, "-B", "-m", "app"], cwd=f"{ROOT}/{name}",
            env=dict(os.environ, PORT=str(s.port), PYTHONDONTWRITEBYTECODE="1"), stdout=s.log, stderr=s.log)
        for _ in range(200):
            try: socket.create_connection(("127.0.0.1", s.port), 1).close(); return
            except OSError: time.sleep(.05)
        raise RuntimeError("no start " + name)

    def raw(s, data, shut=False, timeout=15):
        """Send bytes, return (status, headers, body_bytes, full) of first response."""
        c = socket.create_connection(("127.0.0.1", s.port), timeout); buf = b""
        try:
            try:
                c.sendall(data)
                if shut: c.shutdown(socket.SHUT_WR)
            except OSError: pass
            try:
                while True:
                    if b"\r\n\r\n" in buf:
                        head, rest = buf.split(b"\r\n\r\n", 1)
                        cl = [l.split(b":")[1] for l in head.split(b"\r\n") if l.lower().startswith(b"content-length:")]
                        if cl and len(rest) >= int(cl[0]) and not head.startswith(b"HTTP/1.1 100"): break
                        if head.startswith(b"HTTP/1.1 100"): buf = rest; continue
                    d = c.recv(65536)
                    if not d: break
                    buf += d
            except OSError as e:
                if not buf: return (type(e).__name__, "", b"", b"")
        finally: c.close()
        if not buf: return ("NO-RESPONSE", "", b"", b"")
        if not buf.startswith(b"HTTP/"): return ("NO-STATUS-LINE", "", buf, buf)
        head, _, rest = buf.partition(b"\r\n\r\n")
        return (int(head.split()[1]), head.decode("latin1"), rest, buf)

    def req(s, method, path, user=None, body=None, headers=(), **kw):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        elif isinstance(body, str): body = body.encode()
        h = [f"{method} {path} HTTP/1.1", "Host: x", "Connection: close"]
        if user: h.append(f"Authorization: Bearer test-token-{user}")
        if body is not None: h.append(f"Content-Length: {len(body)}")
        h += list(headers)
        st, _, b, _ = s.raw(("\r\n".join(h) + "\r\n\r\n").encode("latin1") + (body or b""), **kw)
        try: j = json.loads(b) if b else None
        except ValueError: j = {"_nonjson": b[:80].decode("latin1")}
        return st, j

def run(name):
    S = Srv(name); out = []   # (check, ok, evidence)
    def chk(cid, ok, ev=""): out.append((cid, bool(ok), str(ev)[:170]))
    def room(cap=5, name="r"):
        st, j = S.req("POST", "/rooms", R, {"name": name, "capacity": cap}); return j["id"]
    def bk(rid, user, s, e, p=1, key=None, extra=()):
        h = list(extra) + ([f"Idempotency-Key: {key}"] if key is not None else [])
        return S.req("POST", f"/rooms/{rid}/bookings", user, {"start": s, "end": e, "people": p}, h)
    def ls(rid, u):
        st, j = S.req("GET", f"/rooms/{rid}/bookings", u); return j["bookings"]
    def guard(f):
        try: f()
        except Exception as e: chk(f.__name__ + "-exc", False, repr(e))

    def basic():
        st, j = S.req("POST", "/rooms", R, {"name": "x", "capacity": 3}); chk("room-create", st in (200, 201) and set(j) == {"id","name","capacity"}, (st, j))
        rid = j["id"]
        st, j = S.req("GET", "/rooms", A); chk("room-list", st == 200 and j["rooms"][0]["id"] == rid, (st, j))
        st, j = bk(rid, A, 10, 20, 2); chk("book", st in (200,201) and set(j) == {"id","room","user","start","end","people","cancelled"} and j["cancelled"] is False, (st, j))
        bid = j["id"]
        for s, e in [(10,20),(5,11),(19,25),(12,13),(0,100)]:
            chk("overlap", bk(rid, B, s, e)[0] == 409, (s, e))
        for s, e in [(0,10),(20,30)]: chk("back2back", bk(rid, B, s, e)[0] in (200,201), (s, e))
        l = ls(rid, B); o = [x for x in l if x["id"] == bid][0]
        chk("privacy-other", "user" not in o and "people" not in o and o["start"] == 10, o)
        for u in (A, R):
            o = [x for x in ls(rid, u) if x["id"] == bid][0]; chk("privacy-own/admin", o.get("user") == A and o.get("people") == 2, o)
        st, j = S.req("DELETE", f"/bookings/{bid}", B); chk("cancel-other", st == 403 and set(j) == {"error"}, (st, j))
        st, j = S.req("DELETE", f"/bookings/{bid}", A); chk("cancel-own", st == 200 and j["cancelled"], (st, j))
        chk("cancel-hidden", bid not in [x["id"] for x in ls(rid, R)])
        st, j = bk(rid, B, 10, 20); chk("cancel-frees", st in (200,201), (st, j))
        chk("cancel-admin", S.req("DELETE", f"/bookings/{j['id']}", R)[0] == 200)
        S.req("DELETE", f"/bookings/{bid}", A)
        bk(rid, B, 10, 20); st = S.req("DELETE", f"/bookings/{bid}", A)[0]
        chk("double-cancel-keeps-new", bk(rid, A, 10, 20)[0] == 409, st)
    def errors():
        rid = room(3)
        def exp(cid, want, res): chk(cid, res[0] in want and isinstance(res[1], dict) and set(res[1]) == {"error"} and isinstance(res[1]["error"], str), res)
        for m, p in [("GET","/rooms"),("POST","/rooms"),("GET",f"/rooms/{rid}/bookings"),("POST",f"/rooms/{rid}/bookings"),("DELETE","/bookings/1"),("GET","/nope"),("PUT","/rooms")]:
            exp("401-noauth", (401,), S.req(m, p, None, {} if m == "POST" else None))
        for a in ["Bearer nope", "Basic test-token-root", "test-token-root", "Bearer test-token-root x", "Bearer", "Bearer test-token-ROOT"]:
            exp("401-badauth", (401,), S.req("GET", "/rooms", None, None, [f"Authorization: {a}"]))
        for u in (A, B): exp("403-member-room", (403,), S.req("POST", "/rooms", u, {"name":"z","capacity":1}))
        exp("404-room-get", (404,), S.req("GET", "/rooms/999/bookings", A))
        exp("404-room-post", (404,), bk(999, A, 1, 2))
        for p in ["abc", "-1", "0", "9"*40, "%31", "1%00"]:
            exp("404-weird-id", (404,), S.req("GET", f"/rooms/{p}/bookings", A))
            exp("404-weird-bid", (404,), S.req("DELETE", f"/bookings/{p}", A))
        exp("404-booking", (404,), S.req("DELETE", "/bookings/999", R))
        exp("404-path", (404,), S.req("GET", "/nope", A))
        bad = [None, b"", b"{", b"[]", b"1", b"null", b'"x"', b"\xff\xfe", b"[" * 60000, b'{"name":"a","capacity":NaN}']
        bad += [{"name": n, "capacity": c} for n, c in [(1,1),("a",0),("a",-1),("a",1.5),("a","2"),("a",True),("a",None),(None,1),([],1)]] + [{"name":"a"},{"capacity":1}]
        for b in bad: exp("400-room", (400,), S.req("POST", "/rooms", R, b))
        bad = [None, b"", b"{", b"[]", b"null", b"[" * 60000, b'{"start":1,"end":2,"people":1e0}', b'{"start":' + b"9"*5000 + b',"end":2,"people":1}']
        bad += [dict(start=s, end=e, people=p) for s,e,p in [(5,5,1),(6,5,1),(1,2,0),(1,2,-1),(1,2,4),(1.0,2,1),(1,2.5,1),("1",2,1),(True,2,1),(1,2,True),(None,2,1),(1,2,None)]] + [{}]
        for b in bad:
            for key in (None, "bad-k"):
                exp("400-booking", (400,), S.req("POST", f"/rooms/{rid}/bookings", A, b, [f"Idempotency-Key: {key}-{random.random()}"] if key else []))
        chk("nothing-created-by-bad", ls(rid, R) == [] , ls(rid, R)[:2])
        chk("capacity-exact", bk(rid, A, 1, 2, 3)[0] in (200,201))
        st, j = bk(rid, A, -10**30, -10**29); chk("huge-ints", st in (200,201,400), (st, j))
        for nm in ["\ud800", "é\u0000x"]:
            st, j = S.req("POST", "/rooms", R, {"name": nm, "capacity": 1}); chk("odd-name", st in (200,201,400), (st, j))
        chk("odd-name-list", S.req("GET", "/rooms", A)[0] == 200)
    def deep():
        rid = room()
        seen = {}
        for d in [200, 500, 900, 1000, 1500, 3000, 5000, 8000, 9000, 9900, 10000, 12000, 20000, 30000]:
            for o, c in (("[", "]"), ('{"a":', "}")):
                if len(o + c) * d > 60000: continue
                body = '{"start":%d,"end":%d,"people":1,"x":%s1%s}' % (d*2, d*2+1, o*d, c*d)
                for key in ([], [f"Idempotency-Key: d{d}{o[0]}"]):
                    st, j = S.req("POST", f"/rooms/{rid}/bookings", A, body, key)
                    if st not in (200,201,400,409): seen[(d, o, bool(key))] = st
        chk("deep-nesting", not seen, list(seen.items())[:4])
    def idem():
        r1, r2 = room(), room()
        st, j = bk(r1, A, 1, 5, 1, "k1"); st2, j2 = bk(r1, A, 1, 5, 1, "k1")
        chk("idem-replay", j == j2 and st2 in (200,201), (st2, j2))
        st3, j3 = S.req("POST", f"/rooms/{r1}/bookings", A, '{ "people":1, "end":5, "start":1 }', ["Idempotency-Key: k1"])
        chk("idem-reordered", j3 == j, (st3, j3))
        chk("idem-diff-422", bk(r1, A, 1, 6, 1, "k1")[0] == 422)
        chk("idem-diff-invalid-422", bk(r1, A, 9, 6, 1, "k1")[0] in (400,422))
        st, o = bk(r1, B, 10, 11, 1, "k1"); chk("idem-per-user", st in (200,201) and o["user"] == B, (st, o))
        st, o = bk(r2, A, 1, 5, 1, "k1"); chk("idem-other-room-no-old-booking", st == 422 or (st in (200,201) and o["room"] == r2), (st, o))
        S.req("DELETE", f"/bookings/{j['id']}", A)
        st, o = bk(r1, A, 1, 5, 1, "k1"); chk("idem-after-cancel-reports-cancelled", o.get("id") == j["id"] and o.get("cancelled") is True, (st, o))
        chk("idem-after-cancel-no-resurrect", j["id"] not in [x["id"] for x in ls(r1, R)])
        bk(r1, B, 100, 110); a = bk(r1, A, 100, 110, 1, "k409"); chk("idem-409", a[0] == 409, a)
        st, o = bk(r1, A, 200, 210, 1, "kfail-1"); 
        bk(r1, A, 5, 4, 1, "kfail"); st, o = bk(r1, A, 300, 310, 1, "kfail"); chk("idem-failed-key-reusable", st in (200,201,422), (st, o))
        # trailing whitespace on the key is not part of the field value
        a = bk(r1, A, 400, 410, 1, "kws"); b = bk(r1, A, 400, 410, 1, "kws ")
        chk("ows-idem-key", a[1] == b[1], (b[0], b[1]))
        a = bk(r1, A, 500, 510, 1, "x"*100); chk("idem-100char", a[0] in (200,201), a)
        a = bk(r1, A, 520, 530, 1, "x"*300); chk("idem-300char", a[0] in (200,201), a)
        a = bk(r1, A, 540, 550, 1, ""); chk("idem-empty", a[0] in (200,201,400), a)
        a = bk(r1, A, 560, 570, 1, extra=["Idempotency-Key: d1", "Idempotency-Key: d2"]); chk("dup-idem-header-refused", a[0] == 400, a[0])
    def headers():
        a = S.req("GET", "/rooms", None, None, ["Authorization: Bearer test-token-alice "]); chk("ows-auth-trailing", a[0] == 200, a)
        a = S.req("GET", "/rooms", None, None, ["Authorization: bearer test-token-alice"]); chk("auth-lowercase-scheme", a[0] == 200, a[0])
        a = S.req("GET", "/rooms", A, None, ["Authorization: Bearer test-token-root"]); chk("dup-auth-refused", a[0] in (400,401), a[0])
        a = S.req("POST", "/rooms", None, None, ["Authorization: Bearer test-token-root", "Content-Length: 27 "], ) 
        body = b'{"name":"ows","capacity":1}'
        def post(extra, body=body, **kw):
            return S.raw(b"POST /rooms HTTP/1.1\r\nHost: x\r\nConnection: close\r\nAuthorization: Bearer test-token-root\r\n" + extra + b"\r\n" + body, **kw)
        r = post(b"Content-Length: 27 \r\n"); chk("ows-content-length", r[0] in (200,201), (r[0], r[2][:80]))
        n = len(S.req("GET", "/rooms", A)[1]["rooms"])
        r = post(b"Content-Length: 500\r\n", shut=True); m = len(S.req("GET", "/rooms", A)[1]["rooms"])
        chk("truncated-body-refused", r[0] == 400 and m == n, (r[0], "rooms %d->%d" % (n, m)))
        n = m; r = post(b"Content-Length: 27\r\nContent-Length: 5\r\n"); m = len(S.req("GET", "/rooms", A)[1]["rooms"])
        chk("conflicting-CL-refused", r[0] == 400 and m == n, (r[0], "rooms %d->%d" % (n, m)))
        for v in (b"-1", b"abc", b"+27", b"1e3", b"\xb2"):
            r = post(b"Content-Length: " + v + b"\r\n"); chk("bad-CL-400", r[0] == 400, (v, r[0]))
        r = post(b"Transfer-Encoding: chunked\r\n", b"1b\r\n" + body + b"\r\n0\r\n\r\n"); chk("chunked-handled", r[0] in (200,201,400,411,501), (r[0], r[2][:80]))
        for size in (70_000, 900_000, 3_000_000, 20_000_000):
            res = [post(b"Content-Length: %d\r\n" % size, b"x"*size)[0] for _ in range(2)]
            chk(f"oversize-answered-{'<=1MB' if size < 2**20 else '>1MB'}", all(x in (400,413) for x in res), (size, res))
        for line, cid in [(b"garbage\r\n\r\n", "garbage-line"), (b"GET /rooms HTTP/9.9\r\n\r\n", "bad-version"), (b"GET /rooms\r\n\r\n", "http09"),
                          (b"GET /rooms HTTP/1.1\r\nX: " + b"a"*70000 + b"\r\n\r\n", "huge-header"), (b"GET /" + b"a"*70000 + b" HTTP/1.1\r\n\r\n", "huge-uri"),
                          (b"GET /rooms HTTP/1.1\r\n" + b"X: 1\r\n"*150 + b"\r\n", "many-headers")]:
            r = S.raw(line)
            try: ok = isinstance(r[0], int) and 400 <= r[0] < 600 and "error" in json.loads(r[2])
            except ValueError: ok = False
            chk(cid, ok, (r[0], r[2][:80]))
        for m in ("PUT", "PATCH", "OPTIONS", "FOO", "TRACE"):
            st, j = S.req(m, "/rooms", A); chk("odd-method-json", st in (404,405,501) and "error" in (j or {}), (m, st, j))
        st, j = S.req("HEAD", "/rooms", A); chk("head-no-crash", isinstance(st, int), st)
        a = S.req("GET", "/rooms?x=1", A); chk("query-string", a[0] == 200, a[0])
        a = S.req("GET", f"http://127.0.0.1:{S.port}/rooms", A); chk("absolute-form", a[0] == 200, a[0])
        # pipelined/keep-alive: body of a refused request must not become a request
        inner = b"POST /rooms HTTP/1.1\r\nAuthorization: Bearer test-token-root\r\nContent-Length: 27\r\n\r\n" + body
        n = len(S.req("GET", "/rooms", A)[1]["rooms"])
        for hdr in (b"Content-Length: %d\r\n" % len(inner), b"Content-Length : %d\r\n" % len(inner), b"X y\r\nContent-Length: %d\r\n" % len(inner),
                    b"Content-Length: %d\r\nTransfer-Encoding: chunked\r\n" % len(inner)):
            c = socket.create_connection(("127.0.0.1", S.port), 5)
            c.sendall(b"GET /rooms HTTP/1.1\r\nHost: x\r\n" + hdr + b"\r\n" + inner); c.settimeout(1)
            try:
                while c.recv(65536): pass
            except OSError: pass
            c.close()
            m = len(S.req("GET", "/rooms", A)[1]["rooms"]); chk("smuggle", m == n, (hdr[:30], m - n)); n = m
    def stall():
        head = b"POST /rooms HTTP/1.1\r\nHost: x\r\nAuthorization: Bearer test-token-root\r\nContent-Length: %d\r\n\r\n"
        with TP(2) as p:
            f = p.submit(S.raw, head % 100 + b'{"na', False, 16); g = p.submit(S.raw, head % 2_000_000 + b"x", False, 16)
            t = time.time(); ok = S.req("GET", "/rooms", A)[0] == 200 and time.time() - t < 2
            chk("stall-not-blocking-others", ok)
            chk("stalled-body-gets-400", f.result()[0] == 400, f.result()[0])
            chk("stalled-oversize-gets-400", g.result()[0] == 400, g.result()[0])
    def conc():
        for it in range(15):
            rid = room()
            with TP(40) as p:
                res = list(p.map(lambda i: bk(rid, (A,B)[i%2], 10 + i%5, 30 + i%5)[0], range(40)))
            chk("conc-overlap", sum(x in (200,201) for x in res) == 1 and all(x in (200,201,409) for x in res), res[:10])
            with TP(30) as p:
                res = list(p.map(lambda i: bk(rid, A, 100, 110, 1, f"c{it}"), range(30)))
            chk("conc-idem", all(r[0] in (200,201) for r in res) and len({r[1].get("id") for r in res}) == 1, res[:3])
        with TP(100) as p:
            res = list(p.map(lambda i: S.req("POST", "/rooms", R, {"name": str(i), "capacity": 1}), range(200)))
        chk("conc-room-ids", all(r[0] in (200,201) for r in res) and len({r[1]["id"] for r in res}) == 200, [r[0] for r in res if r[0] not in (200,201)][:5])
    def model():
        rng = random.Random(7); rooms = [room(4), room(2)]; caps = dict(zip(rooms, (4,2))); M = {}; keys = {}; bad = []
        for step in range(1500):
            op = rng.random(); u = rng.choice([A,B,R])
            if op < .6:
                rid = rng.choice(rooms); s = rng.randrange(0,60); body = (s, s + rng.randrange(-2,8), rng.randrange(0,6)); key = rng.choice([None,None,f"m{rng.randrange(15)}"])
                if key and (u,key) in keys and rng.random() < .5: rid, body = keys[u,key][:2]
                st, j = bk(rid, u, *body, key=key)
                s, e, n = body
                if key and (u,key) in keys:
                    k = keys[u,key]
                    if (rid, body) == k[:2]: good = st in (200,201) and j["id"] == k[2]
                    else: good = st == 422
                else:
                    if s >= e or not 1 <= n <= caps[rid]: good = st == 400
                    elif any(b["room"] == rid and s < b["end"] and b["start"] < e for b in M.values()): good = st == 409
                    else:
                        good = st in (200,201)
                        if good:
                            M[j["id"]] = dict(room=rid, user=u, start=s, end=e, people=n)
                            if key: keys[u,key] = (rid, body, j["id"])
                ids = None
            elif op < .8 and M:
                bid = rng.choice(list(M)); st = S.req("DELETE", f"/bookings/{bid}", u)[0]
                allowed = u == R or M[bid]["user"] == u; good = st == (200 if allowed else 403)
                if allowed: del M[bid]
            else:
                rid = rng.choice(rooms); l = ls(rid, u)
                want = sorted((b["start"], b["end"], i) for i, b in M.items() if b["room"] == rid)
                good = sorted((x["start"], x["end"], x["id"]) for x in l) == want and all(("user" in x) == ("people" in x) == (u == R or M[x["id"]]["user"] == u) for x in l)
                st = 200
            if not good: bad.append((step, st)); 
        chk("model-sequences", not bad, bad[:4])
    for f in (basic, errors, deep, idem, headers, stall, conc, model): guard(f)
    chk("server-alive", S.req("GET", "/rooms", A)[0] == 200)
    S.p.terminate(); S.p.wait()
    S.log.seek(0); log = S.log.read().decode("utf-8", "replace")
    tb = [l for l in log.splitlines() if l and not l.startswith((" ", "127.", "Traceback", "-", "~", "^")) and ("Error" in l or "Exception" in l) and "code " not in l]
    chk("no-tracebacks-in-log", "Traceback" not in log, (log.count("Traceback"), sorted(set(tb))[:3]))
    return out

def verify_http09():
    """Two-word request line: status/body and traceback count per build (python3 probe.py http09)."""
    for i in range(1, 7):
        S = Srv(f"build{i}")
        r = S.raw(b"GET /rooms\r\n\r\n"); S.p.terminate(); S.p.wait(); S.log.seek(0); log = S.log.read().decode()
        print(i, r[0], r[3][:90], "tracebacks:", log.count("Traceback"), [l[:90] for l in log.splitlines() if "Error" in l or "unhandled" in l][:2])

if __name__ == "__main__":
    if sys.argv[1:] == ["http09"]: verify_http09(); sys.exit()
    builds = [f"build{i}" for i in range(1, 7)]
    with TP(6) as p: results = dict(zip(builds, p.map(run, builds)))
    order = []
    for r in results.values():
        for c, _, _ in r:
            if c not in order: order.append(c)
    print("checks:", len(order))
    for c in order:
        fails = {b: [e for cid, ok, e in results[b] if cid == c and not ok] for b in builds}
        if any(fails.values()):
            print("\n##", c, "FAIL:", " ".join(b for b in builds if fails[b]))
            for b in builds:
                if fails[b]: print("  ", b, len(fails[b]), fails[b][0])
