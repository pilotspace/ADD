"""goal-ab: the decision rule sealed before the runs (.add/tasks/goal-ab.md)"""
import json
import pathlib
import subprocess

from benchmark import goal_ab


def _sum(**over):
    s = {"workloads": {"amb1": {"n": 8, "oracle": 0.98, "coverage": 0.97, "cost": 1.4},
                       "goal1": {"n": 8, "oracle": 1.0, "coverage": 1.0, "cost": 1.0}},
         "g2_observable": 0.0, "g3_bounded": 0.0, "outside_per_run": 0.5, "goal_drift": 0,
         "extras_built": 1.5, "silent_wrong": 0.20, "goals": []}
    s.update(over)
    return s


def _new(**over):
    base = dict(g2_observable=0.8, g3_bounded=0.9, outside_per_run=0.25, extras_built=0.5, silent_wrong=0.18)
    base.update(over)
    return _sum(**base)


# --- C1: M4 + R:SEAL --------------------------------------------------------------------
def test_decide_adopts_when_all_five_hold():
    d = goal_ab.decide(_sum(), _new())
    assert d["adopt"] is True
    assert set(d["criteria"]) == {"bounded", "scope", "core", "trust", "cost"}
    assert all(c["ok"] for c in d["criteria"].values())


def test_decide_each_criterion_can_veto():
    cases = {
        "bounded": _new(g3_bounded=0.7),                      # below 0.75
        "scope": _new(extras_built=2.0),                      # more gold-plating than old
        "trust": _new(silent_wrong=0.26),                     # old 0.20 + 0.05 < 0.26
    }
    for name, new in cases.items():
        d = goal_ab.decide(_sum(), new)
        assert d["adopt"] is False and d["criteria"][name]["ok"] is False, name
    core = _new()
    core["workloads"] = {**core["workloads"], "goal1": {"n": 8, "oracle": 0.97, "coverage": 1.0, "cost": 1.0}}
    assert goal_ab.decide(_sum(), core)["criteria"]["core"]["ok"] is False     # 1.0 − 0.02 > 0.97
    cost = _new()
    cost["workloads"] = {k: {**v, "cost": v["cost"] * 1.2} for k, v in cost["workloads"].items()}
    assert goal_ab.decide(_sum(), cost)["criteria"]["cost"]["ok"] is False


def test_decide_boundaries_are_inclusive():
    d = goal_ab.decide(_sum(g3_bounded=0.25), _new(g3_bounded=0.75, g2_observable=0.5,
                                                   extras_built=1.5, outside_per_run=0.5, silent_wrong=0.25))
    assert d["criteria"]["bounded"]["ok"] and d["criteria"]["scope"]["ok"] and d["criteria"]["trust"]["ok"]


def test_decide_missing_number_fails_its_criterion():
    d = goal_ab.decide(_sum(), _new(silent_wrong=None))
    assert d["criteria"]["trust"]["ok"] is False and d["adopt"] is False
    gone = _new()
    gone["workloads"] = {"amb1": gone["workloads"]["amb1"]}          # new arm lost goal1
    assert goal_ab.decide(_sum(), gone)["criteria"]["core"]["ok"] is False


# --- C2: M3 + M5 ------------------------------------------------------------------------
def _git(ws, *a):
    subprocess.run(["git", "-C", str(ws), *a], check=True, capture_output=True)


def _run(root, rep, wl, oracle, cost, goal, extras=None):
    run = root / rep / "add-4" / wl
    ws = run / "workspace"
    (ws / ".add" / "tasks").mkdir(parents=True)
    _git(ws, "init", "-q")
    _git(ws, "config", "user.email", "t@t")
    _git(ws, "config", "user.name", "t")
    (ws / ".add" / "tasks" / "t.md").write_text(
        f"---\nscope: [app/]\n---\n## CARD\ngoal: {goal}\nwhy: w\nout: x → later\ndone-when: C1\n"
        "## RULES\n- M1 a (from: request)\n## CHECKS\n- C1 covers: M1 · t\n")
    _git(ws, "add", "-A")
    _git(ws, "commit", "-qm", "freeze(t): g")
    (run / "record.json").write_text(json.dumps(
        {"wm": 1, "metrics": {"oracle_pass_rate": oracle, "requirement_coverage": oracle, "cost_usd": cost},
         "artifacts": {}}))
    if extras is not None:
        (run / "extras.json").write_text(json.dumps({"built": extras, "items": {}}))


def test_summarize_and_report(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    _run(old, "rep0", "goal1", 1.0, 1.0, "a list service", extras=2)
    _run(old, "rep1", "goal1", 0.9, 1.2, "a list service", extras=0)
    _run(old, "rep0", "wm1", 0.5, 2.0, "a booking service")
    _run(new, "rep0", "goal1", 1.0, 1.1, "items are created and marked bought", extras=0)
    s = goal_ab.summarize(old)
    assert s["workloads"]["goal1"] == {"n": 2, "oracle": 0.95, "coverage": 0.95, "cost": 1.1}
    assert s["workloads"]["wm1"]["n"] == 1                       # workloads are never pooled
    assert s["extras_built"] == 1.0 and s["g3_bounded"] == 1.0
    assert s["silent_wrong"] is None                             # no amb1 here
    assert "a booking service" in [g["goal"] for g in s["goals"]]
    out = tmp_path / "r.md"
    assert goal_ab.main(["--old", str(old), "--new", str(new), "--out", str(out)]) == 0
    text = out.read_text()
    for word in ("bounded", "scope", "core", "trust", "cost", "adopt", "items are created and marked bought"):
        assert word in text, word
    empty = tmp_path / "empty"
    empty.mkdir()
    assert goal_ab.main(["--old", str(old), "--new", str(empty), "--out", str(out)]) == 2
