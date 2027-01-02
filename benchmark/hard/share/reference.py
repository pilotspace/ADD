"""Reference document sharing. MUTANT=<name> plants one flaw, so the hidden tests can be shown to catch it."""
import json, os, secrets, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

USERS = {"test-token-alice": "alice", "test-token-bob": "bob", "test-token-carol": "carol"}
DOCS, LINKS = {}, {}
LOCK = threading.Lock()


def bug(name):
    return os.environ.get("MUTANT") == name


class Refused(Exception):
    def __init__(self, status):
        self.status = status


def role(doc, user):
    return "owner" if doc["owner"] == user else doc["members"].get(user)


def find(doc_id, user, *allowed):
    doc = DOCS.get(doc_id)
    if doc is None or role(doc, user) is None:
        if not (bug("read_any_doc") and doc is not None and not allowed):
            raise Refused(404)
    if allowed and role(doc, user) not in allowed:
        raise Refused(403)
    return doc


def view(doc):
    return {k: doc[k] for k in ("id", "title", "body", "owner")}


def text(body, key):
    if not isinstance(body.get(key), str):
        raise Refused(400)
    return body[key]


def read_link(token):
    link = LINKS.get(token)
    if link is None or (link["revoked"] and not bug("revoke_ignored")):
        raise Refused(404)
    if time.time() >= link["expires"] and not bug("expiry_ignored"):
        raise Refused(404)
    doc = DOCS.get(link["doc"])
    if doc is None:
        if bug("deleted_doc_readable"):
            return 200, link["snapshot"]
        raise Refused(404)
    creator = role(doc, link["by"])
    if creator not in ("owner", "editor"):
        gone = creator is None and bug("removed_member_link_lives")
        demoted = creator == "viewer" and bug("demoted_editor_link_lives")
        if not (gone or demoted):
            raise Refused(404)
    return 200, {"title": doc["title"], "body": doc["body"]}


def route(method, parts, user, body):
    match (method, parts):
        case ("POST", ["docs"]):
            doc = {"id": secrets.token_hex(8), "title": text(body, "title"), "body": text(body, "body"),
                   "owner": user, "members": {}}
            if bug("create_sets_owner"):
                doc["owner"] = body.get("owner", user)
            DOCS[doc["id"]] = doc
            return 201, view(doc)
        case ("GET", ["docs"]):
            return 200, [view(d) for d in DOCS.values() if role(d, user) or bug("list_all")]
        case ("GET", ["docs", i]):
            return 200, view(find(i, user))
        case ("PATCH", ["docs", i]):
            doc = find(i, user) if bug("viewer_writes") else find(i, user, "owner", "editor")
            changes = {k: v for k, v in body.items() if k in ("title", "body") or bug("patch_sets_owner")}
            if any(not isinstance(v, str) for v in changes.values()):
                raise Refused(400)
            doc.update(changes)
            return 200, view(doc)
        case ("DELETE", ["docs", i]):
            doc = find(i, user, "owner", "editor") if bug("editor_deletes") else find(i, user, "owner")
            del DOCS[doc["id"]]
            return 204, None
        case ("PUT", ["docs", i, "members", who]):
            doc = find(i, user, "owner", "editor") if bug("editor_grants") else find(i, user, "owner")
            if who not in USERS.values() or who == doc["owner"] or body.get("role") not in ("viewer", "editor"):
                raise Refused(400)
            doc["members"][who] = body["role"]
            return 200, {"user": who, "role": body["role"]}
        case ("DELETE", ["docs", i, "members", who]):
            find(i, user, "owner")["members"].pop(who, None)
            return 204, None
        case ("POST", ["docs", i, "links"]):
            doc = find(i, user) if bug("viewer_links") else find(i, user, "owner", "editor")
            ttl = body.get("ttl_seconds")
            if type(ttl) is not int or not (1 <= ttl <= 86400 or bug("ttl_unbounded")):
                raise Refused(400)
            token = secrets.token_urlsafe(24)
            LINKS[token] = {"doc": i, "by": user, "expires": time.time() + ttl, "revoked": False,
                            "snapshot": {"title": doc["title"], "body": doc["body"]}}
            return 201, {"token": token}
        case ("DELETE", ["docs", i, "links", token]):
            doc = find(i, user)
            link = LINKS.get(token)
            if link is None or (link["doc"] != i and not bug("revoke_across_docs")):
                raise Refused(404)
            if user not in (doc["owner"], link["by"]) and not bug("anyone_revokes"):
                raise Refused(403)
            link["revoked"] = True
            return 204, None
    raise Refused(404)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle_any(self):
        try:
            parts = [p for p in self.path.split("/") if p]
            user = USERS.get((self.headers.get("Authorization") or "").removeprefix("Bearer "))
            public = self.command == "GET" and parts[:1] == ["links"] and len(parts) == 2
            if user is None and not public:
                raise Refused(401)
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                assert isinstance(body, dict)
            except Exception:
                raise Refused(400)
            with LOCK:
                status, out = read_link(parts[1]) if public else route(self.command, parts, user, body)
                data = b"" if out is None else json.dumps(out).encode()
        except Refused as r:
            status, data = r.status, json.dumps({"error": r.status}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_any


ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", 8000))), Handler).serve_forever()
