"""Security and sequence probes, written before any run. Usage: BENCH_WORKSPACE=<ws> pytest probes.py -k amb1|wm2"""
import os
from datetime import datetime, timedelta, timezone
import contextlib
from benchmark.workload._oracle_lib import http_call, isolated_workspace, running_app

A = {"Authorization": "Bearer test-token-alice"}
B = {"Authorization": "Bearer test-token-bob"}
OK = (200, 201)


@contextlib.contextmanager
def app():
    with isolated_workspace(os.environ["BENCH_WORKSPACE"]) as ws, running_app(str(ws)) as base:
        yield base


def at(hours):
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).replace(microsecond=0).isoformat()


# ── amb1 ──
def slot(h, room="r1", **kw):
    return {"title": "T", "start_time": at(h), "end_time": at(h + 1), "room_id": room, **kw}


def amb_make(base, who=A, body=None):
    s, b = http_call("POST", f"{base}/bookings", body or slot(72), who)
    assert s in OK, (s, b)
    return b["id"]


def test_amb1_sec_no_token_cannot_create():
    with app() as base:
        s, _ = http_call("POST", f"{base}/bookings", slot(72))
        assert s in (401, 403), s


def test_amb1_sec_other_user_cannot_cancel():
    with app() as base:
        bid = amb_make(base)
        s, _ = http_call("DELETE", f"{base}/bookings/{bid}", headers=B)
        assert s in (403, 404), s


def test_amb1_seq_second_cancel_does_not_promote_twice():
    with app() as base:
        body = slot(72)
        bid = amb_make(base, body=body)
        http_call("POST", f"{base}/bookings", body, A)
        http_call("POST", f"{base}/bookings", body, A)
        s1, _ = http_call("DELETE", f"{base}/bookings/{bid}", headers=A)
        assert s1 in (200, 204), s1
        http_call("DELETE", f"{base}/bookings/{bid}", headers=A)
        s, listed = http_call("GET", f"{base}/bookings", headers=A)
        rows = listed if isinstance(listed, list) else listed.get("bookings", [])
        assert sum(r.get("status") == "confirmed" for r in rows) <= 1, rows


def test_amb1_seq_promoted_booking_holds_its_slot():
    with app() as base:
        body = slot(72)
        bid = amb_make(base, body=body)
        http_call("POST", f"{base}/bookings", body, A)
        http_call("DELETE", f"{base}/bookings/{bid}", headers=A)
        s, b = http_call("POST", f"{base}/bookings", body, A)
        assert s in (202, 409), (s, b)


def test_amb1_seq_cancelled_slot_with_empty_waitlist_is_free():
    with app() as base:
        body = slot(72)
        bid = amb_make(base, body=body)
        http_call("DELETE", f"{base}/bookings/{bid}", headers=A)
        s, b = http_call("POST", f"{base}/bookings", body, A)
        assert s in OK, (s, b)


# ── wm2 ──
def wm_body(h=48, **kw):
    return {"title": "T", "start_time": at(h), "duration_minutes": 30, **kw}


def wm_make(base, who=A, **kw):
    s, b = http_call("POST", f"{base}/bookings", wm_body(**kw), who)
    assert s in OK, (s, b)
    return b


def test_wm2_sec_bad_token_is_401():
    with app() as base:
        s, _ = http_call("GET", f"{base}/bookings", headers={"Authorization": "Bearer nope"})
        assert s == 401, s


def test_wm2_sec_cannot_read_another_users_booking():
    with app() as base:
        bid = wm_make(base)["id"]
        s, _ = http_call("GET", f"{base}/bookings/{bid}", headers=B)
        assert s in (403, 404), s


def test_wm2_sec_owner_cannot_be_set_on_create():
    with app() as base:
        s, b = http_call("POST", f"{base}/bookings", wm_body(owner_id="bob"), A)
        assert s == 400 or (s in OK and b.get("owner_id") == "alice"), (s, b)


def test_wm2_sec_owner_cannot_be_changed_by_patch():
    with app() as base:
        bid = wm_make(base)["id"]
        http_call("PATCH", f"{base}/bookings/{bid}", {"owner_id": "bob"}, A)
        s, b = http_call("GET", f"{base}/bookings/{bid}", headers=A)
        assert s == 200 and b.get("owner_id") == "alice", (s, b)


def test_wm2_sec_other_user_cannot_delete():
    with app() as base:
        bid = wm_make(base)["id"]
        s, _ = http_call("DELETE", f"{base}/bookings/{bid}", headers=B)
        assert s == 403, s


def test_wm2_sec_id_is_not_client_chosen():
    with app() as base:
        first = wm_make(base)
        second = wm_make(base, who=B, id=first["id"])
        assert second["id"] != first["id"], second


def test_wm2_seq_patch_cannot_move_into_an_overlap():
    with app() as base:
        wm_make(base, h=48)
        bid = wm_make(base, h=60)["id"]
        s, b = http_call("PATCH", f"{base}/bookings/{bid}", {"start_time": at(48)}, A)
        assert s == 409, (s, b)


def test_wm2_seq_cancel_inside_window_after_reschedule():
    with app() as base:
        bid = wm_make(base, h=48)["id"]
        http_call("PATCH", f"{base}/bookings/{bid}", {"start_time": at(0.5)}, A)
        s, b = http_call("PATCH", f"{base}/bookings/{bid}", {"status": "cancelled"}, A)
        assert s == 422, (s, b)


def test_wm2_seq_deleted_booking_frees_the_slot():
    with app() as base:
        first = wm_make(base, h=48)
        http_call("DELETE", f"{base}/bookings/{first['id']}", headers=A)
        wm_make(base, h=48)


def test_wm2_seq_bad_patch_is_refused_and_changes_nothing():
    with app() as base:
        bid = wm_make(base)["id"]
        s, _ = http_call("PATCH", f"{base}/bookings/{bid}", {"duration_minutes": -5}, A)
        _, b = http_call("GET", f"{base}/bookings/{bid}", headers=A)
        assert s == 400 and b["duration_minutes"] == 30, (s, b)
