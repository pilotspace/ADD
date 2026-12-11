"""goal-ab-2: the decision rule is sealed before the runs (C1), collect (C2), the report (C3)."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))

from benchmark import goal_ab2

OK, BAD = 1.0, 0.0


def _arm(n_amb=12, n_goal=12, n_wm=6, *, amb=None, goal=None, wm1=None, wm2=None,
         outside=None, extras=None, silent=None, g3=1.0, g2=1.0, cost=1.0):
    def wl(n, clean):
        clean = clean if clean is not None else [OK] * n
        return {"n": n, "clean": clean, "cost": [cost] * n}
    runs = n_amb + n_goal + 2 * n_wm
    return {"workloads": {"amb1": wl(n_amb, amb), "goal1": wl(n_goal, goal),
                          "wm1": wl(n_wm, wm1), "wm2": wl(n_wm, wm2)},
            "g3_bounded": g3, "g2_observable": g2,
            "outside_any": outside if outside is not None else [0.0] * runs,
            "extras_any": extras if extras is not None else [0.0] * n_goal,
            "silent_rate": silent if silent is not None else [0.1] * n_amb}


def _crash(n, k):
    return [BAD] * k + [OK] * (n - k)


# --- C1: M4, R:SEAL -------------------------------------------------------------------------
def test_decide_sealed_constants():
    assert goal_ab2.SEED == 20261210 and goal_ab2.RESAMPLES == 10_000
    assert goal_ab2.core_margin(12) == 0.4 and goal_ab2.core_margin(6) == 0.5
    assert goal_ab2.OUTSIDE_MARGIN == 0.25 and goal_ab2.EXTRAS_MARGIN == 0.4 and goal_ab2.TRUST_MARGIN == 0.25


def test_decide_interval_is_deterministic_and_ordered():
    a = goal_ab2.interval([1.0] * 12, _crash(12, 1))
    assert a == goal_ab2.interval([1.0] * 12, _crash(12, 1))
    assert a[0] <= a[1]
    assert goal_ab2.interval([1.0] * 12, [1.0] * 12) == (0.0, 0.0)


def test_decide_adopts_when_all_five_hold():
    d = goal_ab2.decide(_arm(g3=0.0, g2=0.0), _arm())
    assert d["adopt"] is True, d


def test_decide_broken_runs_against_a_clean_arm():
    old = _arm(g3=0.0, g2=0.0)
    assert goal_ab2.decide(old, _arm(amb=_crash(12, 2)))["criteria"]["core"]["ok"] is True
    assert goal_ab2.decide(old, _arm(wm1=_crash(6, 1)))["criteria"]["core"]["ok"] is True
    assert goal_ab2.decide(old, _arm(amb=_crash(12, 3)))["criteria"]["core"]["ok"] is False
    assert goal_ab2.decide(old, _arm(wm1=_crash(6, 2)))["criteria"]["core"]["ok"] is False
    assert goal_ab2.decide(old, _arm(extras=_crash(12, 10)))["criteria"]["scope"]["ok"] is True   # two extras
    assert goal_ab2.decide(old, _arm(extras=_crash(12, 8)))["criteria"]["scope"]["ok"] is False   # four


def test_decide_equal_noisy_arms_pass():
    # goal-ab's base rates: one broken amb1 run in each arm, a few outside-scope runs, equal silence
    old = _arm(g3=0.0, g2=0.0, amb=_crash(12, 1), outside=[1.0] * 4 + [0.0] * 32,
               silent=[0.0] * 6 + [0.17, 0.33, 0.33, 0.6, 0.17, 0.0])
    new = _arm(amb=_crash(12, 1), outside=[1.0] * 4 + [0.0] * 32,
               silent=[0.0] * 6 + [0.17, 0.33, 0.33, 0.6, 0.17, 0.0])
    d = goal_ab2.decide(old, new)
    assert d["adopt"] is True, d["criteria"]


def test_decide_systematic_small_loss_fails_core():
    # every run misses one row: a mean-score rule would pass this (Δ ≈ −0.1)
    d = goal_ab2.decide(_arm(g3=0.0, g2=0.0), _arm(goal=[BAD] * 12))
    assert d["criteria"]["core"]["ok"] is False


def test_decide_each_criterion_can_veto():
    old = _arm(g3=0.0, g2=0.0)
    cases = {
        "bounded": _arm(g3=0.5),
        "scope": _arm(outside=[1.0] * 12 + [0.0] * 24),
        "core": _arm(amb=_crash(12, 3)),
        "trust": _arm(silent=[0.4] * 12),
        "cost": _arm(cost=1.2),
    }
    for name, new in cases.items():
        d = goal_ab2.decide(old, new)
        assert d["criteria"][name]["ok"] is False, (name, d["criteria"][name])
        assert d["adopt"] is False
        others = [k for k, v in d["criteria"].items() if k != name and not v["ok"]]
        assert others == [], (name, others)


def test_decide_extras_veto_scope():
    d = goal_ab2.decide(_arm(g3=0.0, g2=0.0), _arm(extras=[1.0] * 6 + [0.0] * 6))
    assert d["criteria"]["scope"]["ok"] is False


def test_decide_missing_number_fails_its_criterion():
    old = _arm(g3=0.0, g2=0.0)
    for key, crit in (("g3_bounded", "bounded"), ("silent_rate", "trust"), ("outside_any", "scope")):
        new = _arm()
        new[key] = None
        assert goal_ab2.decide(old, new)["criteria"][crit]["ok"] is False, key
    new = _arm()
    del new["workloads"]["wm2"]
    assert goal_ab2.decide(old, new)["criteria"]["core"]["ok"] is False


# --- C2: M3, S1 ---------------------------------------------------------------------------
def _git(ws, *a):
    subprocess.run(["git", "-C", str(ws), *a], check=True, capture_output=True)


def _run(root, rep, wl, oracle, cov, cost, outside=False, extras=None):
    run = root / rep / "add-4" / wl
    ws = run / "workspace"
    (ws / ".add" / "tasks").mkdir(parents=True)
    _git(ws, "init", "-q")
    _git(ws, "config", "user.email", "t@t")
    _git(ws, "config", "user.name", "t")
    (ws / ".add" / "tasks" / f"{wl}.md").write_text(
        f"---\nscope: [app/]\n---\n## CARD\ngoal: g {wl}\nwhy: w\nout: x → later\ndone-when: C1\n"
        "## RULES\n- M1 a (from: request)\n## CHECKS\n- C1 covers: M1 · t\n")
    _git(ws, "add", "-A")
    _git(ws, "commit", "-qm", f"freeze({wl}): g")
    if outside:
        (ws / "setup.cfg").write_text("x")
        _git(ws, "add", "-A")
        _git(ws, "commit", "-qm", f"build({wl}): b")
    (run / "record.json").write_text(json.dumps(
        {"wm": 1, "metrics": {"oracle_pass_rate": oracle, "requirement_coverage": cov, "cost_usd": cost},
         "artifacts": {}}))
    if extras is not None:
        (run / "extras.json").write_text(json.dumps({"built": extras, "items": {}}))


def test_collect_per_run_lists(tmp_path):
    root = tmp_path / "r"
    _run(root, "rep0", "goal1", 1.0, 1.0, 1.0, extras=0)
    _run(root, "rep1", "goal1", 1.0, 0.9, 2.0, outside=True, extras=2)
    _run(root, "rep0", "wm1", None, 1.0, 1.0)
    c = goal_ab2.collect(root)
    assert c["workloads"]["goal1"]["clean"] == [1.0, 0.0]          # 0.9 coverage is not clean
    assert c["workloads"]["goal1"]["cost"] == [1.0, 2.0]
    assert c["workloads"]["wm1"]["clean"] == [0.0]                 # a missing number is not clean
    assert sorted(c["outside_any"]) == [0.0, 0.0, 1.0]             # one flag per run, all workloads
    assert sorted(c["extras_any"]) == [0.0, 1.0]
    assert c["silent_rate"] is None                                # no amb1 here
    assert c["g3_bounded"] == 1.0 and any(g["goal"] == "g goal1" for g in c["goals"])


# --- C3: M5 ---------------------------------------------------------------------------------
def test_report_names_every_criterion(tmp_path):
    old, new = tmp_path / "old", tmp_path / "new"
    _run(old, "rep0", "goal1", 1.0, 1.0, 1.0, extras=0)
    _run(new, "rep0", "goal1", 1.0, 1.0, 1.0, extras=0)
    out = tmp_path / "r.md"
    assert goal_ab2.main(["--old", str(old), "--new", str(new), "--out", str(out)]) == 0
    text = out.read_text()
    for word in ("bounded", "scope", "core", "trust", "cost", "adopt", "90%", "margin", "g goal1", "clean"):
        assert word in text, word
    empty = tmp_path / "empty"
    empty.mkdir()
    assert goal_ab2.main(["--old", str(old), "--new", str(empty), "--out", str(out)]) == 2
