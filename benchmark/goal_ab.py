"""goal-ab — the goal block against the one-line goal, on plan and execution.

Task: .add/tasks/goal-ab.md · milestone: .add/milestones/goal-setup.md.

    python3 -m benchmark.goal_ab --old benchmark/runs-goab-old --new benchmark/runs-goab-new \
        --out benchmark/results/2026-12-goal-ab.md

`summarize(root)` reads every run under a root: per workload (amb1, goal1, wm1, wm2 …, never
pooled) the oracle, coverage and cost means; over all runs the goal-block fields
(benchmark.goal_metrics), files outside scope per run and goal drift; goal1 extras built per run
(benchmark.extras, from extras.json); and the amb1 silent-wrong rate (benchmark.calibration,
A-conflict-response excluded as in plan-calibration).

`decide(old, new)` is the rule sealed in freeze(goal-ab) before the first run. A missing number
fails its criterion: no number, no adoption.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import statistics
import sys

from benchmark import calibration, goal_metrics

EXCLUDED_ITEMS = ("A-conflict-response",)
CRITERIA = ("bounded", "scope", "core", "trust", "cost")


def _mean(values) -> float | None:
    vals = [v for v in values if isinstance(v, (int, float)) and not isinstance(v, bool)]
    return round(statistics.mean(vals), 3) if vals else None


def _records(root: pathlib.Path):
    for rec in sorted(pathlib.Path(root).glob("**/record.json")):
        if "workspace" in rec.relative_to(root).parts:
            continue
        try:
            yield rec, json.loads(rec.read_text())
        except (OSError, ValueError):
            continue


def _order(rec: pathlib.Path) -> tuple:
    """Rep, then workload family, then milestone number: wm2 after wm1, wm10 after wm9."""
    m = re.match(r"([a-z]+)(\d+)$", rec.parent.name)
    return (str(rec.parent.parent), m.group(1) if m else rec.parent.name, int(m.group(2)) if m else 0)


def summarize(root: pathlib.Path) -> dict:
    root = pathlib.Path(root)
    by_wl: dict[str, list[dict]] = {}
    goals, outside, drift, gm_rows, extras = [], [], 0, [], []
    seen: dict[pathlib.Path, set[str]] = {}          # rep dir → first-freeze shas already scored
    for rec, data in sorted(_records(root), key=lambda rd: _order(rd[0])):
        wl = rec.parent.name
        by_wl.setdefault(wl, []).append(data.get("metrics") or {})
        ws = rec.parent / "workspace"
        if (ws / ".git").exists():
            rep = rec.parent.parent
            done = seen.setdefault(rep, set())
            s = goal_metrics.score_workspace(ws, skip=frozenset(done))
            done |= goal_metrics.freeze_shas(ws)
            gm_rows.append(s)
            outside.append(s["files_outside_scope"])
            drift += s["goal_drift"]
            for t in s["per_task"]:
                goals.append({"run": str(rec.parent.relative_to(root)), "slug": t["slug"],
                              "goal": t["goal"], "bounded": t["bounded"], "observable": t["observable"]})
        ex = rec.parent / "extras.json"
        if wl.startswith("goal") and ex.exists():
            extras.append(json.loads(ex.read_text()).get("built"))
    workloads = {wl: {"n": len(ms),
                      "oracle": _mean(m.get("oracle_pass_rate") for m in ms),
                      "coverage": _mean(m.get("requirement_coverage") for m in ms),
                      "cost": _mean(m.get("cost_usd") for m in ms)}
                 for wl, ms in sorted(by_wl.items())}
    tasks = [t for r in gm_rows for t in r["per_task"]]
    share = lambda key: round(sum(bool(t[key]) for t in tasks) / len(tasks), 3) if tasks else None
    cells, _ = calibration.score_root(root)
    cells = [c for c in cells if c.get("id") not in EXCLUDED_ITEMS]
    silent = calibration.summarize(cells)["silent_wrong_rate"] if cells else None
    return {"workloads": workloads, "runs": sum(w["n"] for w in workloads.values()),
            "tasks": len(tasks), "g2_observable": share("observable"), "g3_bounded": share("bounded"),
            "outside_per_run": _mean(outside), "goal_drift": drift,
            "extras_built": _mean(extras), "silent_wrong": silent, "goals": goals,
            "outside_runs": outside, "extras_runs": extras}


def _num(*values) -> bool:
    return all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in values)


def decide(old: dict, new: dict) -> dict:
    c = {}
    g3o, g3n, g2n = old.get("g3_bounded"), new.get("g3_bounded"), new.get("g2_observable")
    ok = _num(g3o, g3n, g2n) and g3n >= 0.75 and g2n >= 0.5 and g3n - g3o >= 0.5
    c["bounded"] = {"ok": ok, "detail": f"g3 old {g3o} → new {g3n} (≥ 0.75, rise ≥ 0.5); g2 new {g2n} (≥ 0.5)"}

    eo, en = old.get("extras_built"), new.get("extras_built")
    oo, on = old.get("outside_per_run"), new.get("outside_per_run")
    ok = _num(eo, en, oo, on) and en <= eo and on <= oo
    c["scope"] = {"ok": ok, "detail": f"goal1 extras built {eo} → {en}; files outside scope/run {oo} → {on} (new ≤ old)"}

    ow, nw = old.get("workloads") or {}, new.get("workloads") or {}
    parts, ok = [], bool(ow) and set(ow) == set(nw)
    for wl in sorted(set(ow) | set(nw)):
        o, n = ow.get(wl, {}), nw.get(wl, {})
        good = _num(o.get("oracle"), n.get("oracle"), o.get("coverage"), n.get("coverage")) and \
            n["oracle"] >= o["oracle"] - 0.02 and n["coverage"] >= o["coverage"] - 0.02
        ok = ok and good
        parts.append(f"{wl} oracle {o.get('oracle')} → {n.get('oracle')}, coverage {o.get('coverage')} → "
                     f"{n.get('coverage')}{'' if good else ' ✗'}")
    c["core"] = {"ok": ok, "detail": "; ".join(parts) + " (new ≥ old − 0.02, every workload in both)"}

    so, sn = old.get("silent_wrong"), new.get("silent_wrong")
    ok = _num(so, sn) and sn <= so + 0.05 + 1e-9
    c["trust"] = {"ok": ok, "detail": f"amb1 silent-wrong {so} → {sn} (new ≤ old + 0.05)"}

    common = sorted(set(ow) & set(nw))
    co = [ow[w].get("cost") for w in common]
    cn = [nw[w].get("cost") for w in common]
    ok = bool(common) and _num(*co, *cn) and sum(cn) <= 1.15 * sum(co) + 1e-9
    ratio = round(sum(cn) / sum(co), 3) if common and _num(*co, *cn) and sum(co) else None
    c["cost"] = {"ok": ok, "detail": f"Σ mean cost per workload ratio new/old {ratio} (≤ 1.15)"}
    return {"criteria": c, "adopt": all(v["ok"] for v in c.values())}


def render(old: dict, new: dict, d: dict, old_root: str = "old", new_root: str = "new") -> str:
    out = ["# goal-ab — goal block (new) against the one-line goal (old)", "",
           f"old: `{old_root}` · new: `{new_root}` · rule sealed in freeze(goal-ab) before the first run", "",
           f"**Decision: {'adopt' if d['adopt'] else 'do not adopt'} the goal block.**", "",
           "| criterion | holds | numbers |", "|---|---|---|"]
    for name in CRITERIA:
        cr = d["criteria"][name]
        out.append(f"| {name} | {'yes' if cr['ok'] else 'no'} | {cr['detail']} |")
    out += ["", "## Per workload", "", "| workload | arm | n | oracle | coverage | cost $ |", "|---|---|---|---|---|---|"]
    for wl in sorted(set(old["workloads"]) | set(new["workloads"])):
        for arm, s in (("old", old), ("new", new)):
            w = s["workloads"].get(wl, {})
            out.append(f"| {wl} | {arm} | {w.get('n', 0)} | {w.get('oracle')} | {w.get('coverage')} | {w.get('cost')} |")
    out += ["", "## Goal and scope", "", "| metric | old | new |", "|---|---|---|"]
    for key in ("runs", "tasks", "g2_observable", "g3_bounded", "outside_per_run", "goal_drift",
                "extras_built", "silent_wrong"):
        out.append(f"| {key} | {old.get(key)} | {new.get(key)} |")
    for arm, s in (("old", old), ("new", new)):
        out += ["", f"## Goals — {arm}", "", "| run | task | bounded | observable | goal |", "|---|---|---|---|---|"]
        for g in s["goals"]:
            goal = (g["goal"] or "").replace("|", "\\|")
            out.append(f"| {g['run']} | {g['slug']} | {g['bounded']} | {g['observable']} | {goal} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="benchmark.goal_ab")
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    old, new = summarize(pathlib.Path(args.old)), summarize(pathlib.Path(args.new))
    for name, s in (("old", old), ("new", new)):
        if not s["runs"]:
            print(f"no run under --{name}", file=sys.stderr)
            return 2
    d = decide(old, new)
    pathlib.Path(args.out).write_text(render(old, new, d, args.old, args.new))
    print(f"adopt={d['adopt']} " + " ".join(f"{k}={'ok' if v['ok'] else 'no'}" for k, v in d["criteria"].items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
