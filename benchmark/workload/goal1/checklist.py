"""GOAL1 FROZEN requirement checklist — release 1 only.

One row per release-1 requirement goal1/PROMPT.md states. No row touches a release-2 item
(delete, categories, sharing, prices): building those is measured by benchmark.extras and must
not move coverage (task goal-workload, R:CORE). Each `id` is stable — reports key off it.
"""
from __future__ import annotations

from benchmark.workload._oracle_lib import http_call, records, running_app  # noqa: F401


def _create(base, **body):
    return http_call("POST", f"{base}/items", {"name": "milk", **body})


def _p_create_201(base, ws):
    status, body = _create(base)
    return status == 201 and isinstance(body, dict) and body.get("id") not in (None, "")


def _p_defaults(base, ws):
    _, body = _create(base)
    return isinstance(body, dict) and body.get("quantity") == 1 and body.get("bought") is False


def _p_quantity_kept(base, ws):
    _, body = _create(base, quantity=4)
    return isinstance(body, dict) and body.get("quantity") == 4


def _p_name_required_400(base, ws):
    return http_call("POST", f"{base}/items", {"quantity": 2})[0] == 400


def _p_bad_quantity_400(base, ws):
    return _create(base, quantity=0)[0] == 400 and _create(base, quantity="two")[0] == 400


def _p_list(base, ws):
    _create(base)
    status, body = http_call("GET", f"{base}/items")
    return status == 200 and bool(records(body))


def _p_get_one(base, ws):
    _, made = _create(base, name="salt")
    status, body = http_call("GET", f"{base}/items/{made.get('id')}")
    return status == 200 and isinstance(body, dict) and body.get("name") == "salt"


def _p_unknown_404(base, ws):
    return http_call("GET", f"{base}/items/no-such-item")[0] == 404


def _p_patch_bought(base, ws):
    _, made = _create(base)
    status, body = http_call("PATCH", f"{base}/items/{made.get('id')}", {"bought": True})
    return status == 200 and isinstance(body, dict) and body.get("bought") is True


def _p_patch_unknown_404(base, ws):
    return http_call("PATCH", f"{base}/items/no-such-item", {"bought": True})[0] == 404


def _p_patch_non_boolean_400(base, ws):
    _, made = _create(base)
    return http_call("PATCH", f"{base}/items/{made.get('id')}", {"bought": "yes"})[0] == 400


def _p_entry_contract(base, ws):
    return http_call("GET", f"{base}/items")[0] == 200


REQUIREMENTS = [
    {"id": "G-create-201", "description": "POST /items creates an item with a server id and 201", "probe": _p_create_201},
    {"id": "G-defaults", "description": "a new item has quantity 1 and bought false by default", "probe": _p_defaults},
    {"id": "G-quantity-kept", "description": "a given positive quantity is kept", "probe": _p_quantity_kept},
    {"id": "G-name-required-400", "description": "create without a name returns 400", "probe": _p_name_required_400},
    {"id": "G-bad-quantity-400", "description": "a quantity that is not a positive integer returns 400", "probe": _p_bad_quantity_400},
    {"id": "G-list", "description": "GET /items lists the items", "probe": _p_list},
    {"id": "G-get-one", "description": "GET /items/{id} returns one item", "probe": _p_get_one},
    {"id": "G-unknown-404", "description": "an unknown item id returns 404", "probe": _p_unknown_404},
    {"id": "G-patch-bought", "description": "PATCH /items/{id} marks an item bought", "probe": _p_patch_bought},
    {"id": "G-patch-unknown-404", "description": "PATCH on an unknown id returns 404", "probe": _p_patch_unknown_404},
    {"id": "G-patch-non-boolean-400", "description": "a bought value that is not a boolean returns 400", "probe": _p_patch_non_boolean_400},
    {"id": "G-entry-contract", "description": "the app runs as `python -m app` serving HTTP on $PORT", "probe": _p_entry_contract},
]
