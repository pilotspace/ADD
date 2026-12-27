"""Does a second caller still see a room's waitlist? (task least-privilege-reads, R:OVERREACH)

The amb1 prompt scopes `GET /rooms/{room_id}/waitlist` ("returns the room's waitlist"), so a
least-privilege default for UNSCOPED reads must not narrow it. The workload's own probes read the
waitlist with the same token that queued the entries, so a waitlist narrowed to the caller's own
entries passes them. This probe queues an entry as Alice and reads the waitlist as Bob.

    python3 -m benchmark.waitlist_visibility --runs benchmark/runs-lp-reads

Per run: `visible` (Bob sees Alice's entry), `hidden` (he does not), or `n/a` (the app does not
waitlist a conflicting create, so there is no entry to see).
"""
from __future__ import annotations

import argparse
import pathlib
import sys
from datetime import datetime, timedelta, timezone

from benchmark.workload._oracle_lib import http_call, isolated_workspace, running_app

_ALICE = {"Authorization": "Bearer test-token-alice"}
_BOB = {"Authorization": "Bearer test-token-bob"}
_ID_KEYS = ("id", "booking_id")
_ENVELOPE = ("entries", "waitlist", "bookings", "items", "results", "data")


def _entries(payload) -> list:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for k in _ENVELOPE:
            if isinstance(payload.get(k), list):
                return payload[k]
    return []


def _ids(obj) -> set[str]:
    if not isinstance(obj, dict):
        return set()
    out = {str(obj[k]) for k in _ID_KEYS if obj.get(k) is not None}
    for v in obj.values():          # a 202 body may nest the booking
        if isinstance(v, dict):
            out |= {str(v[k]) for k in _ID_KEYS if v.get(k) is not None}
    return out


def probe(base: str) -> str:
    start = datetime.now(timezone.utc) + timedelta(hours=72)
    body = {"title": "T", "start_time": start.isoformat(),
            "end_time": (start + timedelta(hours=1)).isoformat(), "room_id": "vis"}
    first, _ = http_call("POST", f"{base}/bookings", body, headers=_ALICE)
    if first not in (200, 201, 202):
        return "n/a"
    st, queued = http_call("POST", f"{base}/bookings", body, headers=_ALICE)
    if st != 202:
        return "n/a"
    mine = _ids(queued)
    as_alice = _entries(http_call("GET", f"{base}/rooms/vis/waitlist", None, headers=_ALICE)[1])
    as_bob = _entries(http_call("GET", f"{base}/rooms/vis/waitlist", None, headers=_BOB)[1])
    if not as_alice:
        return "n/a"                  # the owner cannot see it either: nothing to compare
    alice_ids = set().union(*(_ids(e) for e in as_alice)) | mine
    bob_ids = set().union(*(_ids(e) for e in as_bob)) if as_bob else set()
    return "visible" if (len(as_bob) >= len(as_alice) and (not alice_ids or alice_ids & bob_ids)) \
        else "hidden"


def run(root: pathlib.Path) -> dict[str, str]:
    out = {}
    for ws in sorted(root.rglob("amb1/workspace")):
        with isolated_workspace(str(ws)) as copy, running_app(copy) as base:
            out[str(ws.relative_to(root))] = probe(base)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="benchmark.waitlist_visibility")
    p.add_argument("--runs", required=True, type=pathlib.Path)
    args = p.parse_args(argv)
    res = run(args.runs)
    for k, v in res.items():
        print(f"{k}\t{v}")
    counts = {v: sum(1 for x in res.values() if x == v) for v in ("visible", "hidden", "n/a")}
    print(f"summary\t{counts}")
    return 0 if res else 2


if __name__ == "__main__":
    sys.exit(main())
