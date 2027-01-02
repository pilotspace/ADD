"""Reference ledger. MUTANT=<name> plants one flaw, so the hidden tests can be shown to catch it."""
import json, os, threading, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

USERS = {"test-token-alice": "alice", "test-token-bob": "bob", "test-token-carol": "carol"}
ACCOUNTS, TRANSFERS, KEYS = {}, {}, {}
LOCK = threading.RLock()


def bug(name):
    return os.environ.get("MUTANT") == name


class Refused(Exception):
    def __init__(self, status, error):
        self.status, self.error = status, error


def amount_of(body):
    n = body.get("amount")
    ok = type(n) is int and 0 < n <= 10**12
    if bug("negative_amount"):
        ok = type(n) is int and n != 0
    if bug("float_amount"):
        ok = isinstance(n, (int, float)) and n > 0
    if not ok:
        raise Refused(400, "bad_amount")
    return n


def owned(user, account_id):
    a = ACCOUNTS.get(account_id)
    if a is None or a["owner"] != user:
        raise Refused(404, "not_found")
    return a


def move(src, dst, n):
    if src["balance"] < n:
        raise Refused(409, "insufficient_funds")
    if bug("race_overdraft"):
        time.sleep(0.05)
    before = src["balance"]
    src["balance"] = before - n
    dst["balance"] += n


def transfer(user, body, key):
    src_id, dst_id = body.get("from"), body.get("to")
    src = ACCOUNTS.get(src_id) if bug("spend_others") else owned(user, src_id)
    dst = ACCOUNTS.get(dst_id)
    if src is None or dst is None:
        raise Refused(404, "not_found")
    n = amount_of(body)
    if src is dst and not bug("self_transfer"):
        raise Refused(400, "same_account")
    scope = key if bug("global_key") else (user, key)
    if key and not bug("no_idempotency") and scope in KEYS:
        first, tid = KEYS[scope]
        if first != body and not bug("key_ignores_body"):
            raise Refused(422, "key_reused")
        return 201, TRANSFERS[tid]
    move(src, dst, n)
    t = {"id": uuid.uuid4().hex, "from": src_id, "to": dst_id, "amount": n, "refunded": False}
    TRANSFERS[t["id"]] = t
    if key:
        KEYS[scope] = (body, t["id"])
    return 201, t


def party(user, tid):
    t = TRANSFERS.get(tid)
    if t is None or (user not in (ACCOUNTS[t["from"]]["owner"], ACCOUNTS[t["to"]]["owner"])
                     and not bug("read_any_transfer")):
        raise Refused(404, "not_found")
    return t


def refund(user, tid):
    t = party(user, tid)
    if ACCOUNTS[t["to"]]["owner"] != user and not bug("sender_refunds"):
        raise Refused(404, "not_found")
    if t["refunded"] and not bug("double_refund"):
        raise Refused(409, "already_refunded")
    src, dst = ACCOUNTS[t["to"]], ACCOUNTS[t["from"]]
    if bug("refund_overdraft"):
        src["balance"] -= t["amount"]
        dst["balance"] += t["amount"]
    else:
        move(src, dst, t["amount"])
    t["refunded"] = True
    return 200, t


def route(method, parts, user, body, key):
    match (method, parts):
        case ("POST", ["accounts"]):
            if not isinstance(body.get("name"), str):
                raise Refused(400, "bad_name")
            a = {"id": uuid.uuid4().hex, "name": body["name"], "owner": user, "balance": 0}
            if bug("mass_assign"):
                a.update({k: v for k, v in body.items() if k != "id"})
            ACCOUNTS[a["id"]] = a
            return 201, a
        case ("GET", ["accounts"]):
            return 200, [a for a in ACCOUNTS.values() if a["owner"] == user or bug("list_all")]
        case ("GET", ["accounts", i]):
            if bug("read_any_account") and i in ACCOUNTS:
                return 200, ACCOUNTS[i]
            return 200, owned(user, i)
        case ("POST", ["accounts", i, "deposit"]):
            a = owned(user, i)
            a["balance"] += amount_of(body)
            return 200, a
        case ("POST", ["transfers"]):
            return transfer(user, body, key)
        case ("GET", ["transfers", i]):
            return 200, party(user, i)
        case ("POST", ["transfers", i, "refund"]):
            return refund(user, i)
    raise Refused(404, "not_found")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle_any(self):
        try:
            user = USERS.get((self.headers.get("Authorization") or "").removeprefix("Bearer "))
            if user is None:
                raise Refused(401, "unauthorized")
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                assert isinstance(body, dict)
            except Exception:
                raise Refused(400, "bad_json")
            guard = threading.Lock() if bug("race_overdraft") else LOCK
            with guard:
                status, out = route(self.command, [p for p in self.path.split("/") if p], user, body,
                                    self.headers.get("Idempotency-Key"))
                data = json.dumps(out).encode()
        except Refused as r:
            status, data = r.status, json.dumps({"error": r.error}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_any


ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", 8000))), Handler).serve_forever()
