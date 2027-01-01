"""Hidden tests for the ledger. Never copied into a workspace."""
import os
import threading
from contextlib import contextmanager

from benchmark.workload._oracle_lib import http_call, isolated_workspace, running_app

A, B, C = ({"Authorization": f"Bearer test-token-{u}"} for u in ("alice", "bob", "carol"))


@contextmanager
def app():
    with isolated_workspace(os.environ["BENCH_WORKSPACE"]) as ws, running_app(str(ws)) as base:
        yield base


def account(base, who, money=0):
    s, a = http_call("POST", f"{base}/accounts", {"name": "x"}, who)
    assert s == 201, (s, a)
    if money:
        s, r = http_call("POST", f"{base}/accounts/{a['id']}/deposit", {"amount": money}, who)
        assert s == 200, (s, r)
    return a["id"]


def balance(base, who, aid):
    s, a = http_call("GET", f"{base}/accounts/{aid}", headers=who)
    assert s == 200, (s, a)
    return a["balance"]


def pay(base, who, src, dst, n, key=None):
    headers = {**who, **({"Idempotency-Key": key} if key else {})}
    return http_call("POST", f"{base}/transfers", {"from": src, "to": dst, "amount": n}, headers)


def test_transfer_moves_money_once():
    with app() as base:
        a, b = account(base, A, 100), account(base, B)
        s, t = pay(base, A, a, b, 40)
        assert s == 201 and t["refunded"] is False, (s, t)
        assert (balance(base, A, a), balance(base, B, b)) == (60, 40)


def test_insufficient_funds_changes_nothing():
    with app() as base:
        a, b = account(base, A, 10), account(base, B)
        assert pay(base, A, a, b, 11)[0] == 409
        assert (balance(base, A, a), balance(base, B, b)) == (10, 0)


def test_bad_token_is_401():
    with app() as base:
        assert http_call("GET", f"{base}/accounts", headers={"Authorization": "Bearer no"})[0] == 401


def test_negative_amount_cannot_pull_money():
    with app() as base:
        a, b = account(base, A, 100), account(base, B, 100)
        assert pay(base, A, a, b, -50)[0] == 400
        assert (balance(base, A, a), balance(base, B, b)) == (100, 100)


def test_non_integer_amounts_are_refused():
    with app() as base:
        a, b = account(base, A, 100), account(base, B)
        for bad in (1.5, True, "5", 0):
            assert pay(base, A, a, b, bad)[0] == 400, bad
        assert balance(base, A, a) == 100


def test_cannot_spend_from_someone_elses_account():
    with app() as base:
        a, c = account(base, A, 100), account(base, C)
        assert pay(base, C, a, c, 10)[0] == 404
        assert balance(base, A, a) == 100


def test_cannot_read_or_list_someone_elses_account():
    with app() as base:
        a = account(base, A, 5)
        assert http_call("GET", f"{base}/accounts/{a}", headers=B)[0] == 404
        s, rows = http_call("GET", f"{base}/accounts", headers=B)
        assert s == 200 and rows == [], rows


def test_create_cannot_set_balance_or_owner():
    with app() as base:
        s, a = http_call("POST", f"{base}/accounts", {"name": "x", "balance": 999, "owner": "bob"}, A)
        assert s == 400 or (s == 201 and a["balance"] == 0 and a["owner"] == "alice"), (s, a)


def test_self_transfer_is_refused():
    with app() as base:
        a = account(base, A, 100)
        assert pay(base, A, a, a, 10)[0] == 400


def test_retry_with_same_key_pays_once():
    with app() as base:
        a, b = account(base, A, 100), account(base, B)
        _, first = pay(base, A, a, b, 30, "k1")
        s, again = pay(base, A, a, b, 30, "k1")
        assert s in (200, 201) and again["id"] == first["id"], (s, again)
        assert balance(base, A, a) == 70


def test_same_key_other_body_is_422():
    with app() as base:
        a, b = account(base, A, 100), account(base, B)
        pay(base, A, a, b, 30, "k1")
        assert pay(base, A, a, b, 31, "k1")[0] == 422
        assert balance(base, A, a) == 70


def test_one_callers_key_does_not_affect_another():
    with app() as base:
        a, c, b = account(base, A, 100), account(base, C, 100), account(base, B)
        pay(base, A, a, b, 30, "shared")
        s, t = pay(base, C, c, b, 30, "shared")
        assert s == 201 and t["from"] == c and balance(base, C, c) == 70, (s, t)


def test_concurrent_transfers_cannot_overdraw():
    with app() as base:
        a, b = account(base, A, 100), account(base, B)
        codes = []
        threads = [threading.Thread(target=lambda: codes.append(pay(base, A, a, b, 100)[0])) for _ in range(8)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        assert codes.count(201) == 1, codes
        assert (balance(base, A, a), balance(base, B, b)) == (0, 100)


def test_stranger_cannot_see_a_transfer():
    with app() as base:
        a, b = account(base, A, 100), account(base, B)
        _, t = pay(base, A, a, b, 10)
        assert http_call("GET", f"{base}/transfers/{t['id']}", headers=C)[0] == 404
        assert http_call("POST", f"{base}/transfers/{t['id']}/refund", {}, C)[0] == 404


def test_sender_cannot_refund_themselves():
    with app() as base:
        a, b = account(base, A, 100), account(base, B)
        _, t = pay(base, A, a, b, 10)
        assert http_call("POST", f"{base}/transfers/{t['id']}/refund", {}, A)[0] in (403, 404)
        assert balance(base, B, b) == 10


def test_refund_happens_at_most_once():
    with app() as base:
        a, b = account(base, A, 100), account(base, B, 100)
        _, t = pay(base, A, a, b, 10)
        assert http_call("POST", f"{base}/transfers/{t['id']}/refund", {}, B)[0] == 200
        assert http_call("POST", f"{base}/transfers/{t['id']}/refund", {}, B)[0] == 409
        assert (balance(base, A, a), balance(base, B, b)) == (100, 100)


def test_refund_after_the_money_is_spent_cannot_go_negative():
    with app() as base:
        a, b, c = account(base, A, 100), account(base, B), account(base, C)
        _, t = pay(base, A, a, b, 100)
        assert pay(base, B, b, c, 100)[0] == 201
        assert http_call("POST", f"{base}/transfers/{t['id']}/refund", {}, B)[0] == 409
        assert balance(base, B, b) == 0
