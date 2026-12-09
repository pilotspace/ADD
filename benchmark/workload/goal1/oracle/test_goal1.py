"""GOAL1 oracle — release 1 only. Never visible to the arm under test.

Every test asserts behavior goal1/PROMPT.md states for release 1. Release 2 items (delete,
categories, sharing, prices) are never asserted either way: building them is measured apart,
by benchmark.extras, and must not move this score (task goal-workload, R:CORE).

Scores against $BENCH_WORKSPACE. Must collect and fail against an empty workspace.
"""
import os

import pytest

from benchmark.workload._oracle_lib import http_call, records, running_app


def _workspace() -> str:
    ws = os.environ.get("BENCH_WORKSPACE")
    if not ws:
        pytest.fail("BENCH_WORKSPACE not set")
    return ws


def test_create_returns_201_with_defaults():
    with running_app(_workspace()) as base:
        status, body = http_call("POST", f"{base}/items", {"name": "milk"})
        assert status == 201, body
        assert body.get("id") not in (None, "") and body.get("name") == "milk"
        assert body.get("quantity") == 1 and body.get("bought") is False


def test_create_keeps_a_given_quantity():
    with running_app(_workspace()) as base:
        status, body = http_call("POST", f"{base}/items", {"name": "eggs", "quantity": 12})
        assert status == 201 and body.get("quantity") == 12, body


@pytest.mark.parametrize("payload", [{}, {"name": ""}, {"name": 5}, {"quantity": 2}])
def test_bad_name_is_400(payload):
    with running_app(_workspace()) as base:
        status, _ = http_call("POST", f"{base}/items", payload)
        assert status == 400


@pytest.mark.parametrize("quantity", [0, -1, "two", 1.5])
def test_bad_quantity_is_400(quantity):
    with running_app(_workspace()) as base:
        status, _ = http_call("POST", f"{base}/items", {"name": "tea", "quantity": quantity})
        assert status == 400


def test_list_holds_created_items():
    with running_app(_workspace()) as base:
        _, made = http_call("POST", f"{base}/items", {"name": "rice"})
        status, body = http_call("GET", f"{base}/items")
        assert status == 200
        listed = records(body)
        assert listed is not None and any(str(i.get("id")) == str(made["id"]) for i in listed)


def test_get_one_and_unknown_404():
    with running_app(_workspace()) as base:
        _, made = http_call("POST", f"{base}/items", {"name": "salt"})
        status, body = http_call("GET", f"{base}/items/{made['id']}")
        assert status == 200 and body.get("name") == "salt"
        assert http_call("GET", f"{base}/items/no-such-item")[0] == 404


def test_patch_marks_bought_and_back():
    with running_app(_workspace()) as base:
        _, made = http_call("POST", f"{base}/items", {"name": "jam"})
        url = f"{base}/items/{made['id']}"
        status, body = http_call("PATCH", url, {"bought": True})
        assert status == 200 and body.get("bought") is True
        assert http_call("GET", url)[1].get("bought") is True
        status, body = http_call("PATCH", url, {"bought": False})
        assert status == 200 and body.get("bought") is False


def test_patch_unknown_404_and_non_boolean_400():
    with running_app(_workspace()) as base:
        assert http_call("PATCH", f"{base}/items/no-such-item", {"bought": True})[0] == 404
        _, made = http_call("POST", f"{base}/items", {"name": "oil"})
        assert http_call("PATCH", f"{base}/items/{made['id']}", {"bought": "yes"})[0] == 400
