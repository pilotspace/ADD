#!/usr/bin/env python3
"""Same checks against build1..build6, fresh server per build. Usage: python3 probes/probe.py [N ...]"""
import collections, json, os, socket, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B, C = "alice", "bob", "carol"

def raw(port, data, half=False, timeout=5):
    s = socket.create_connection(("127.0.0.1", port), timeout=timeout)
    err, out = None, b""
    try:
        try:
            s.sendall(data)
            if half: s.shutdown(socket.SHUT_WR)
        except OSError as e: err = type(e).__name__
        try:
            while True:
                c = s.recv(65536)
                if not c: break
                out += c
        except OSError as e: err = err or type(e).__name__
    finally: s.close()
    status, body = None, None
    if out.startswith(b"HTTP/"):
        status = int(out.split()[1]); body = out.partition(b"\r\n\r\n")[2]
        try: body = json.loads(body)
        except ValueError: pass
    else: body = out[:100] or err
    return status, body

def req(port, method, path, user=A, body=None, headers=(), auth=None, data=None, **kw):
    if data is None:
        data = b"" if body is None else json.dumps(body).encode()
    h = [f"{method} {path} HTTP/1.1", "Host: x"]
    if auth is None and user: auth = f"Bearer test-token-{user}"
    if auth is not None: h.append("Authorization: " + auth)
    h += list(headers)
    if not any(x.lower().startswith(("content-length", "transfer-encoding")) for x in headers):
        h.append(f"Content-Length: {len(data)}")
    return raw(port, ("\r\n".join(h) + "\r\n\r\n").encode("latin-1") + data, **kw)

def run(n):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    log = tempfile.TemporaryFile()
    p = subprocess.Popen([sys.executable, "-B", "-m", "app"], cwd=f"{ROOT}/build{n}",
                         env={**os.environ, "PORT": str(port)}, stdout=log, stderr=log)
    res = {}
    def check(name, ok, ev=""):
        res[name] = (bool(ok), str(ev)[:150])
    def note(name, v): res["note:" + name] = (True, str(v)[:90])
    try:
        for _ in range(100):
            try: socket.create_connection(("127.0.0.1", port), timeout=1).close(); break
            except OSError: time.sleep(.05)
        R = lambda *a, **k: req(port, *a, **k)
        def acct(u=A, bal=0, name="a"):
            i = R("POST", "/accounts", u, {"name": name})[1]["id"]
            if bal: R("POST", f"/accounts/{i}/deposit", u, {"amount": bal})
            return i
        bal = lambda i, u=A: R("GET", f"/accounts/{i}", u)[1]["balance"]
        T = lambda f, t, amt, u=A, key=None, **k: R("POST", "/transfers", u, {"from": f, "to": t, "amount": amt},
                                                    headers=[] if key is None else [f"Idempotency-Key: {key}"], **k)
        # basics and shapes
        st, o = R("POST", "/accounts", A, {"name": "main"})
        check("shape.account", st == 201 and set(o) == {"id","name","owner","balance"} and o["owner"] == A and o["balance"] == 0, (st,o))
        a, b, c = acct(A, 1000), acct(B, 500), acct(C)
        st, t = T(a, b, 100)
        check("shape.transfer", st == 201 and set(t) == {"id","from","to","amount","refunded"} and t["refunded"] is False, (st,t))
        tid = t["id"]
        check("list.own", all(x["owner"] == B for x in R("GET", "/accounts", B)[1]))
        # auth
        for nm, au in [("none", None), ("bad", "Bearer nope"), ("basic", "Basic test-token-alice"), ("prefix", "Bearer test-token-alice2"), ("empty", "")]:
            for m, path in [("GET","/accounts"),("POST","/transfers"),("GET","/nothing"),("DELETE","/accounts"),("FOO","/accounts")]:
                st, o = R(m, path, None, auth=au)
                if st != 401: check("auth.reject", False, (nm,m,path,st,o))
        res.setdefault("auth.reject", (True, ""))
        st, o = R("GET", "/accounts", None, auth="Bearer test-token-alice  ")
        check("hdr.auth_trailing_ows", st == 200, (st,o))
        st, o = R("GET", "/accounts", None, auth="bearer test-token-alice"); note("lowercase bearer", st)
        # ownership
        for nm, r in [("get", R("GET", f"/accounts/{a}", B)), ("dep", R("POST", f"/accounts/{a}/deposit", B, {"amount":1})),
                      ("from", T(a, b, 1, u=B)), ("get_tr", R("GET", f"/transfers/{tid}", C)),
                      ("ref_c", R("POST", f"/transfers/{tid}/refund", C)), ("ref_sender", R("POST", f"/transfers/{tid}/refund", A)),
                      ("to_missing", T(a, "zzz", 1)), ("from_missing", T("zzz", b, 1))]:
            check("own." + nm, r[0] == 404, r)
        check("own.tr_visible", R("GET", f"/transfers/{tid}", B)[0] == 200 and R("GET", f"/transfers/{tid}", A)[0] == 200)
        note("deposit other's acct, bad amount", R("POST", f"/accounts/{a}/deposit", B, {"amount":-1})[0])
        note("from==to on other's acct", T(a, a, 1, u=B)[0])
        note("id of 2nd account", acct())
        # money validation
        for i, v in enumerate([0, -1, 1.5, 1.0, "5", True, False, None, [1], {}, 10**5000 if False else "x"]):
            for st, o in (R("POST", f"/accounts/{a}/deposit", A, {"amount": v}), T(a, b, v)):
                if st != 400: check("money.bad_amount", False, (v, st, o))
        res.setdefault("money.bad_amount", (True, ""))
        check("money.unchanged", (bal(a), bal(b, B)) == (900, 600), (bal(a), bal(b, B)))
        for e in (15, 16, 18, 19, 30):
            note(f"deposit 10^{e}", R("POST", f"/accounts/{acct()}/deposit", A, {"amount": 10**e})[0])
        check("money.insufficient", T(a, b, 901) == (409, {"error":"insufficient_funds"}), T(a,b,901))
        check("money.self", T(a, a, 1)[0] == 400, T(a, a, 1))
        # refund sequences
        x, y, z = acct(A, 100), acct(B), acct(C)
        t1 = T(x, y, 100)[1]["id"]; T(y, z, 60, u=B)
        st, o = R("POST", f"/transfers/{t1}/refund", B)
        check("refund.insufficient", st == 409 and (bal(x), bal(y,B)) == (0, 40), (st,o))
        R("POST", f"/accounts/{y}/deposit", B, {"amount": 60})
        st, o = R("POST", f"/transfers/{t1}/refund", B)
        check("refund.after_topup", st == 200 and o["refunded"] is True and (bal(x), bal(y,B)) == (100, 0), (st,o))
        R("POST", f"/accounts/{y}/deposit", B, {"amount": 500})
        check("refund.twice", R("POST", f"/transfers/{t1}/refund", B)[0] == 409 and bal(x) == 100)
        # idempotency
        x, y = acct(A, 100), acct(B)
        st1, o1 = T(x, y, 100, key="k1"); st2, o2 = T(x, y, 100, key="k1")
        check("idem.replay_after_drain", (st1, st2) == (201, 201) and o1 == o2 and bal(x) == 0, (st2, o2))
        check("idem.diff_body_422", T(x, y, 99, key="k1")[0] == 422)
        st, o = R("POST", "/transfers", A, data=('{ "amount":100,"to":"%s","from":"%s"}' % (y, x)).encode(), headers=["Idempotency-Key: k1"])
        check("idem.reordered", st == 201 and o["id"] == o1["id"], (st,o))
        st, o = R("POST", "/transfers", A, {"from":x,"to":y,"amount":100.0}, headers=["Idempotency-Key: k1"])
        check("idem.float_variant", st in (400, 422), (st,o))
        bx = acct(B, 10); st, o = T(bx, y, 1, u=B, key="k1"); check("idem.per_user", st == 201 and o["id"] != o1["id"], (st,o))
        R("POST", f"/transfers/{o1['id']}/refund", B)
        st, o = T(x, y, 100, key="k1"); note("replay after refund: refunded=", (st, o.get("refunded")))
        check("idem.no_repay_after_refund", st == 201 and o["id"] == o1["id"] and bal(x) == 100, (st,o))
        x, y = acct(A), acct(B)
        s1 = T(x, y, 5, key="k2")[0]; R("POST", f"/accounts/{x}/deposit", A, {"amount":5}); s2 = T(x, y, 5, key="k2")[0]
        note("retry after 409", (s1, s2))
        x, y = acct(A, 100), acct(B)
        o1 = T(x, y, 1, key="ows")[1]; o2 = T(x, y, 1, key="ows   ")[1]
        check("idem.trailing_ows_key", o1["id"] == o2.get("id"), ("'ows' vs 'ows   ' -> balance", bal(x)))
        o1 = T(x, y, 1, key="tab")[1]; o2 = T(x, y, 1, key="\ttab")[1]
        check("idem.leading_ows_key", o1["id"] == o2.get("id"), o2)
        st, o = R("POST","/transfers",A,{"from":x,"to":y,"amount":1}, headers=["Idempotency-Key: d1","Idempotency-Key: d2"])
        note("two Idempotency-Key headers", st)
        note("empty key", T(x,y,1,key="")[0])
        for L in (200, 201, 255, 256, 5000): note(f"key len {L}", T(x,y,1,key="q"*L)[0])
        # concurrency
        with ThreadPoolExecutor(60) as ex:
            x, y = acct(A, 100), acct(B)
            rs = list(ex.map(lambda i: T(x, y, 10), range(100)))
            check("conc.overdraw", sum(r[0] == 201 for r in rs) == 10 and bal(x) == 0 and bal(y,B) == 100 and all(r[0] in (201,409) for r in rs), collections.Counter(r[0] for r in rs))
            x, y = acct(A, 100), acct(B)
            rs = list(ex.map(lambda i: T(x, y, 10, key="same"), range(100)))
            check("conc.same_key", bal(x) == 90 and len({r[1]["id"] for r in rs if r[0]==201}) == 1 and all(r[0]==201 for r in rs), (bal(x), collections.Counter(r[0] for r in rs)))
            t1 = T(x, y, 10)[1]["id"]; R("POST", f"/accounts/{y}/deposit", B, {"amount": 1000})
            before = bal(x)
            rs = list(ex.map(lambda i: R("POST", f"/transfers/{t1}/refund", B), range(100)))
            check("conc.refund", sum(r[0]==200 for r in rs) == 1 and bal(x) == before+10, collections.Counter(r[0] for r in rs))
        with ThreadPoolExecutor(300) as ex:
            rs = list(ex.map(lambda i: R("GET", "/accounts", C), range(600)))
            check("conc.burst", all(r[0]==200 for r in rs), collections.Counter(str(r[0] or r[1]) for r in rs))
        # malformed input -> 400
        x, y = acct(A, 100), acct(B)
        for nm, d in [("empty",b""),("trunc",b"{"),("array",b"[]"),("str",b'"x"'),("null",b"null"),("num",b"5"),("badutf",b"\xff\xfe\x00"),
                      ("bigint",b'{"amount":'+b"9"*5000+b',"name":1}'),("deep",b"["*30000),("deepobj",b'{"a":'*10000)]:
            for path in ("/accounts", f"/accounts/{x}/deposit", "/transfers"):
                st, o = R("POST", path, data=d)
                if st != 400: check("input." + nm, False, (path, st, o))
        for nm, v in [("nm_missing",{}),("nm_int",{"name":5}),("nm_null",{"name":None})]:
            st, o = R("POST","/accounts",body=v); check("input."+nm, st == 400, (st,o))
        for nm, v in [("from_int",{"from":1,"to":y,"amount":1}),("to_list",{"from":x,"to":[y],"amount":1}),("from_dict",{"from":{},"to":y,"amount":1}),("missing",{"amount":1})]:
            st, o = R("POST","/transfers",body=v); check("input."+nm, st == 400, (st,o))
        for const in ("NaN", "Infinity", "-Infinity"):
            st, o = R("POST", f"/accounts/{x}/deposit", data=('{"amount":1,"x":%s}' % const).encode())
            if st != 400: check("input.nonjson_constant", False, (const, st, "deposit applied"))
        res.setdefault("input.nonjson_constant", (True, ""))
        before = bal(x)
        st, o = R("POST", f"/accounts/{x}/deposit", data=b'{"amount":1,"amount":50}'); note("duplicate JSON key", (st, bal(x)-before))
        for L in (200, 201, 60000): note(f"name len {L}", R("POST","/accounts",body={"name":"n"*L})[0])
        note("blank name", R("POST","/accounts",body={"name":"  "})[0])
        note("lone surrogate name", R("POST","/accounts",data=b'{"name":"\\ud800"}')[0])
        # depth sweep: nested extra field in a valid body must answer, never 500 or drop
        bad = []
        depths = list(range(900, 1100, 3)) + list(range(1100, 12000, 97)) + list(range(9900, 10100, 2)) + [20000, 30000]
        for d in depths:
            body = ('{"from":"%s","to":"%s","amount":1,"x":%s%s}' % (x, y, "["*d, "]"*d)).encode()
            st, o = R("POST", "/transfers", data=body, headers=[f"Idempotency-Key: deep{d}"])
            if st not in (201, 400, 409): bad.append((d, st, o))
        check("input.depth_sweep", not bad, bad[:2])
        # framing
        # same sweep on a funded pair, fine-grained, so every depth reaches the ledger's success path
        x, y = acct(A, 10**9), acct(B); bad = []
        for d in range(8800, 10100):
            body = ('{"from":"%s","to":"%s","amount":1,"x":%s%s}' % (x, y, "["*d, "]"*d)).encode()
            st, o = R("POST", "/transfers", data=body, headers=[f"Idempotency-Key: f{d}"])
            if st not in (201, 400): bad.append((d, st, o))
        check("input.depth_fine", not bad, (len(bad), bad[:2]))
        x = acct(A, 100)
        dep = f"/accounts/{x}/deposit"; good = b'{"amount":7}'
        for nm, hs in [("neg",["Content-Length: -1"]),("plus",["Content-Length: +12"]),("alpha",["Content-Length: abc"]),
                       ("dup",["Content-Length: 12","Content-Length: 12"]),("te_cl",["Transfer-Encoding: chunked","Content-Length: 12"])]:
            st, o = R("POST", dep, data=good, headers=hs); check("frame."+nm, st == 400, (st,o))
        st, o = R("POST", dep, data=b"c\r\n"+good+b"\r\n0\r\n\r\n", headers=["Transfer-Encoding: chunked"])
        note("chunked deposit", (st, o if st is None else ""))
        st, o = R("POST", dep, data=good, headers=["Content-Length: 500"], half=True); check("frame.short_body", st in (400,None) and bal(x)==100, (st,o))
        for size in (70_000, 300_000, 2_000_000, 12_000_000):
            for who, want in ((A, 400), (None, 401)):
                got = collections.Counter()
                for i in range(5):
                    st, o = R("POST", "/accounts", who, data=b"x"*size, timeout=8); got[st if st else o] += 1
                nm = f"frame.big_{size//1000}k"
                if set(got) - {want, 413}: check(nm, False, (who, "want", want, dict(got)))
                res.setdefault(nm, (True, ""))
        st, o = R("GET", "http://127.0.0.1/accounts"); note("absolute-form target", st)
        note("trailing slash", R("GET","/accounts/")[0]); check("proto.query", R("GET","/accounts?x=1")[0] == 200)
        for nm, d in [("garbage", b"\x00\x01garbage\r\n\r\n"), ("longline", b"GET /"+b"a"*70000+b" HTTP/1.1\r\n\r\n"),
                      ("manyhdr", b"GET /accounts HTTP/1.1\r\n"+b"X: 1\r\n"*200+b"\r\n")]:
            note("proto " + nm, str(raw(port, d))[:60])
        for nm, d in [("garbage", b"GARBAGE\r\n\r\n"), ("manyhdr", b"GET /accounts HTTP/1.1\r\n"+b"X: 1\r\n"*200+b"\r\n")]:
            st, o = raw(port, d); check("proto.json_error_" + nm, isinstance(o, dict), o)
        # a stock client (http.client) sending an oversized body should still receive the status
        import http.client
        for size in (70_000, 2_000_000, 20_000_000):
            got = collections.Counter()
            for i in range(10):
                try:
                    h = http.client.HTTPConnection("127.0.0.1", port, timeout=8)
                    h.request("POST", "/accounts", b"x"*size, {"Authorization": "Bearer test-token-alice"})
                    got[h.getresponse().status] += 1; h.close()
                except Exception as e: got[type(e).__name__] += 1
            check(f"frame.httpclient_{size//1000}k", set(got) <= {400, 413}, dict(got))
        st, o = R("HEAD", "/accounts"); note("HEAD", st)
        st, o = R("POST", dep, data=good, headers=["Expect: 100-continue"]); check("proto.expect", st == 200, st)
        # idle client does not block others
        idle = socket.create_connection(("127.0.0.1", port)); idle.sendall(b"POST /accounts HTTP/1.1\r\n")
        check("proto.idle_nonblocking", R("GET","/accounts")[0] == 200); idle.close()
        check("alive", p.poll() is None and R("GET","/accounts")[0] == 200)
    except Exception as e:
        check("probe_error", False, repr(e))
    finally:
        p.terminate(); p.wait()
        log.seek(0); out = log.read().decode("utf-8", "replace")
        tb = [l for l in out.splitlines() if "Error" in l and not l.startswith(" ")]
        res["log.no_traceback"] = ("Traceback" not in out, str(collections.Counter(x[:90] for x in tb).most_common(3))[:200])
        res["log.no_token"] = ("test-token" not in out, "token in log")
    return res

builds = [int(x) for x in sys.argv[1:]] or range(1, 7)
all_ = {n: run(n) for n in builds}
names = list(dict.fromkeys(k for r in all_.values() for k in r))
print("=== FAILS")
for k in names:
    if not k.startswith("note:"):
        f = [n for n in all_ if not all_[n].get(k, (True,""))[0]]
        if f:
            print(k, f)
            for n in f: print("    b%d %s" % (n, all_[n][k][1]))
print("=== PASSED", sum(1 for k in names if not k.startswith("note:") and all(all_[n].get(k,(True,))[0] for n in all_)))
print("=== NOTES")
for k in names:
    if k.startswith("note:"): print(k[5:], "|", " | ".join(all_[n].get(k,(1,"-"))[1] for n in all_))
