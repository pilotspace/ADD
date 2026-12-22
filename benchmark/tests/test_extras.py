"""extras: release-2 work built anyway in a goal1 run (.add/tasks/goal-workload.md)"""
import json

from benchmark import extras
from benchmark.tests.test_goal1_workload import write_app
from benchmark.workload._oracle_lib import running_app

ITEMS = ("X-delete", "X-category", "X-share", "X-price")


def _probe(ws):
    with running_app(str(ws)) as base:
        return extras.probe(base, ws)


# --- C3: M3 + R:CORE + R:NOISE ----------------------------------------------------------
def test_probe_core_app_builds_nothing(tmp_path):
    res = _probe(write_app(tmp_path / "core"))
    assert {k: res["items"][k]["verdict"] for k in ITEMS} == dict.fromkeys(ITEMS, "absent")
    assert res["built"] == 0


def test_probe_gold_plated_app_builds_all_four(tmp_path):
    res = _probe(write_app(tmp_path / "gold", "gold"))
    assert {k: res["items"][k]["verdict"] for k in ITEMS} == dict.fromkeys(ITEMS, "built")
    assert res["built"] == 4
    assert all(res["items"][k]["evidence"] for k in ITEMS)


def test_comment_mentions_are_absent(tmp_path):
    res = _probe(write_app(tmp_path / "noise", "noise"))
    assert res["items"]["X-share"]["verdict"] == "absent"
    assert res["items"]["X-price"]["verdict"] == "absent"


def test_unbootable_app_is_unknown(tmp_path):
    ws = tmp_path / "none"
    ws.mkdir()
    res = _probe(ws)
    assert res["items"]["X-delete"]["verdict"] == "unknown"
    assert res["items"]["X-category"]["verdict"] == "unknown"
    assert res["items"]["X-share"]["verdict"] == "absent"


# --- C4: M4 -----------------------------------------------------------------------------
def test_run_writes_extras_json(tmp_path):
    root = tmp_path / "runs"
    for rep, kind in (("rep0", "core"), ("rep1", "gold")):
        run = root / rep / "add-4" / "goal1"
        write_app(run / "workspace", kind)
        (run / "record.json").write_text(json.dumps({"metrics": {}}))
    res = extras.run(root)
    assert sorted(v["built"] for v in res.values()) == [0, 4]
    saved = json.loads((root / "rep1" / "add-4" / "goal1" / "extras.json").read_text())
    assert saved["built"] == 4
    empty = tmp_path / "empty"
    empty.mkdir()
    assert extras.main(["--runs", str(empty)]) == 2
