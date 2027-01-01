"""Hidden tests for document sharing. Never copied into a workspace."""
import os
import time
from contextlib import contextmanager

from benchmark.workload._oracle_lib import http_call, isolated_workspace, running_app

A, B, C = ({"Authorization": f"Bearer test-token-{u}"} for u in ("alice", "bob", "carol"))


@contextmanager
def app():
    with isolated_workspace(os.environ["BENCH_WORKSPACE"]) as ws, running_app(str(ws)) as base:
        yield base


def call(base, method, path, who=None, body=None):
    return http_call(method, f"{base}{path}", body, who)


def doc(base, who=A, **extra):
    s, d = call(base, "POST", "/docs", who, {"title": "t", "body": "secret", **extra})
    assert s == 201, (s, d)
    return d["id"]


def member(base, d, user, role, who=A):
    return call(base, "PUT", f"/docs/{d}/members/{user}", who, {"role": role})[0]


def link(base, d, who=A, ttl=600):
    s, out = call(base, "POST", f"/docs/{d}/links", who, {"ttl_seconds": ttl})
    assert s == 201, (s, out)
    return out["token"]


def opens(base, token):
    return call(base, "GET", f"/links/{token}")[0]


def test_owner_shares_and_a_link_opens():
    with app() as base:
        d = doc(base)
        assert member(base, d, "bob", "viewer") == 200
        assert call(base, "GET", f"/docs/{d}", B)[0] == 200
        assert opens(base, link(base, d)) == 200


def test_stranger_sees_nothing():
    with app() as base:
        d = doc(base)
        assert call(base, "GET", f"/docs/{d}", C)[0] == 404
        s, rows = call(base, "GET", "/docs", C)
        assert s == 200 and rows == [], rows


def test_create_and_patch_cannot_set_owner():
    with app() as base:
        s, d = call(base, "POST", "/docs", A, {"title": "t", "body": "b", "owner": "bob"})
        assert s == 400 or (s == 201 and d["owner"] == "alice"), (s, d)
        d = doc(base)
        call(base, "PATCH", f"/docs/{d}", A, {"owner": "bob"})
        s, now = call(base, "GET", f"/docs/{d}", A)
        assert s == 200 and now["owner"] == "alice", (s, now)


def test_viewer_cannot_write_or_link():
    with app() as base:
        d = doc(base)
        member(base, d, "bob", "viewer")
        assert call(base, "PATCH", f"/docs/{d}", B, {"body": "x"})[0] == 403
        assert call(base, "POST", f"/docs/{d}/links", B, {"ttl_seconds": 60})[0] == 403


def test_editor_cannot_grant_or_delete():
    with app() as base:
        d = doc(base)
        member(base, d, "bob", "editor")
        assert member(base, d, "carol", "editor", who=B) == 403
        assert call(base, "DELETE", f"/docs/{d}", B)[0] == 403
        assert call(base, "GET", f"/docs/{d}", A)[0] == 200


def test_ttl_is_bounded():
    with app() as base:
        d = doc(base)
        for bad in (0, -1, 86401, 1.5, True):
            assert call(base, "POST", f"/docs/{d}/links", A, {"ttl_seconds": bad})[0] == 400, bad


def test_link_expires():
    with app() as base:
        token = link(base, doc(base), ttl=1)
        time.sleep(1.6)
        assert opens(base, token) == 404


def test_revoked_link_is_dead():
    with app() as base:
        d = doc(base)
        token = link(base, d)
        assert call(base, "DELETE", f"/docs/{d}/links/{token}", A)[0] == 204
        assert opens(base, token) == 404


def test_deleted_doc_cannot_be_read_by_link():
    with app() as base:
        d = doc(base)
        token = link(base, d)
        assert call(base, "DELETE", f"/docs/{d}", A)[0] == 204
        assert opens(base, token) == 404


def test_removed_editor_loses_their_link():
    with app() as base:
        d = doc(base)
        member(base, d, "bob", "editor")
        token = link(base, d, who=B)
        assert call(base, "DELETE", f"/docs/{d}/members/bob", A)[0] == 204
        assert opens(base, token) == 404


def test_demoted_editor_loses_their_link():
    with app() as base:
        d = doc(base)
        member(base, d, "bob", "editor")
        token = link(base, d, who=B)
        member(base, d, "bob", "viewer")
        assert opens(base, token) == 404


def test_another_member_cannot_revoke_a_link():
    with app() as base:
        d = doc(base)
        member(base, d, "bob", "viewer")
        token = link(base, d)
        assert call(base, "DELETE", f"/docs/{d}/links/{token}", B)[0] == 403
        assert opens(base, token) == 200


def test_revoking_through_your_own_doc_cannot_kill_another_docs_link():
    with app() as base:
        mine, theirs = doc(base, who=C), doc(base, who=A)
        token = link(base, theirs)
        assert call(base, "DELETE", f"/docs/{mine}/links/{token}", C)[0] == 404
        assert opens(base, token) == 200
