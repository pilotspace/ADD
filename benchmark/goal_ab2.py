"""goal-ab-2: old against new with a bootstrap non-inferiority rule (see .add/tasks/goal-ab-2.md).

goal-ab's point rule flipped on single broken runs and on meter defects. This one resamples runs:
each criterion compares the 90% percentile-bootstrap interval of Δ = new − old with a margin that
two equal arms at goal-ab's base rates fail ~10% of the time or less (simulated; the task's LOG).
The rule, margins and seed were sealed in refreeze(goal-ab-2) before the first run.

    python3 -m benchmark.goal_ab2 --old ROOT --new ROOT --out REPORT.md
"""
from __future__ import annotations

import argparse
import pathlib
import random
import sys

from benchmark import calibration, goal_ab

SEED = 20261210
RESAMPLES = 10_000
CLEAN = 0.95
CRITERIA = goal_ab.CRITERIA


OUTSIDE_MARGIN = 0.25
EXTRAS_MARGIN = 0.4
TRUST_MARGIN = 0.25


def core_margin(n: int) -> float:
    return max(0.4, 3 / n)


def interval(old: list[float], new: list[float]) -> tuple[float, float]:
    """90% percentile-bootstrap interval of mean(new) − mean(old); arms resampled independently."""
    rng = random.Random(SEED)
    deltas = []
    for _ in range(RESAMPLES):
        so = [rng.choice(old) for _ in old]
        sn = [rng.choice(new) for _ in new]
        deltas.append(sum(sn) / len(sn) - sum(so) / len(so))
    deltas.sort()
    lo, hi = deltas[int(0.05 * RESAMPLES)], deltas[int(0.95 * RESAMPLES) - 1]
    return round(lo, 3) + 0.0, round(hi, 3) + 0.0


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _clean(m: dict) -> float:
    o, c = m.get("oracle_pass_rate"), m.get("requirement_coverage")
    return 1.0 if _num(o) and _num(c) and o >= CLEAN and c >= CLEAN else 0.0


def collect(root) -> dict:
    """goal_ab.summarize's numbers plus the per-run lists the bootstrap resamples."""
    root = pathlib.Path(root)
    s = goal_ab.summarize(root)
    per: dict[str, dict] = {}
    for rec, data in goal_ab._records(root):
        m = data.get("metrics") or {}
        w = per.setdefault(rec.parent.name, {"clean": [], "cost": []})
        w["clean"].append(_clean(m))
        w["cost"].append(m.get("cost_usd"))
    for name, w in per.items():
        w["n"] = len(w["clean"])
        w.update({k: v for k, v in s["workloads"].get(name, {}).items() if k not in ("n", "cost")})
        w["mean_cost"] = s["workloads"].get(name, {}).get("cost")
    cells, _ = calibration.score_root(root)
    by_run: dict[str, list] = {}
    for c in cells:
        if c.get("id") not in goal_ab.EXCLUDED_ITEMS:
            by_run.setdefault(c["run"], []).append(c)
    rates = []
    for run_cells in by_run.values():
        resolved = [c for c in run_cells if c["cell"] != "unresolved"]
        if resolved:
            rates.append(sum(c["cell"] == "silent_wrong" for c in resolved) / len(resolved))
    return {**s, "workloads": per,
            "outside_any": [1.0 if (v or 0) > 0 else 0.0 for v in s["outside_runs"]],
            "extras_any": [1.0 if _num(v) and v > 0 else 0.0 for v in s["extras_runs"]],
            "silent_rate": rates or None}


def _lists_ok(*lists) -> bool:
    return all(isinstance(x, list) and x and all(_num(v) for v in x) for x in lists)


def decide(old: dict, new: dict) -> dict:
    c = {}
    g3o, g3n, g2n = old.get("g3_bounded"), new.get("g3_bounded"), new.get("g2_observable")
    ok = all(_num(v) for v in (g3o, g3n, g2n)) and g3n >= 0.75 and g2n >= 0.5 and g3n - g3o >= 0.5
    c["bounded"] = {"ok": ok, "detail": f"g3 old {g3o} → new {g3n} (≥ 0.75, rise ≥ 0.5); g2 new {g2n} (≥ 0.5)"}

    parts, ok = [], True
    for key, label, m in (("outside_any", "runs with a file outside scope", OUTSIDE_MARGIN),
                          ("extras_any", "goal1 runs with an extra", EXTRAS_MARGIN)):
        o, n = old.get(key), new.get(key)
        if not _lists_ok(o, n):
            ok = False
            parts.append(f"{label}: missing")
            continue
        lo, hi = interval(o, n)
        good = hi <= m
        ok = ok and good
        parts.append(f"{label}: Δ 90% [{lo}, {hi}], upper ≤ margin {m}{'' if good else ' ✗'}")
    c["scope"] = {"ok": ok, "detail": "; ".join(parts)}

    ow, nw = old.get("workloads") or {}, new.get("workloads") or {}
    parts, ok = [], bool(ow) and set(ow) == set(nw)
    for wl in sorted(set(ow) | set(nw)):
        o, n = (ow.get(wl) or {}).get("clean"), (nw.get(wl) or {}).get("clean")
        if not _lists_ok(o, n):
            ok = False
            parts.append(f"{wl}: missing ✗")
            continue
        lo, hi = interval(o, n)
        m = round(core_margin(min(len(o), len(n))), 3)
        good = lo >= -m
        ok = ok and good
        parts.append(f"{wl} clean {sum(o):g}/{len(o)} → {sum(n):g}/{len(n)}, Δ 90% [{lo}, {hi}], "
                     f"lower ≥ −margin {m}{'' if good else ' ✗'}")
    c["core"] = {"ok": ok, "detail": "; ".join(parts) + " (same workload set in both arms)"}

    o, n = old.get("silent_rate"), new.get("silent_rate")
    if _lists_ok(o, n):
        lo, hi = interval(o, n)
        c["trust"] = {"ok": hi <= TRUST_MARGIN,
                      "detail": f"amb1 per-run silent-wrong rate Δ 90% [{lo}, {hi}] (upper ≤ margin {TRUST_MARGIN})"}
    else:
        c["trust"] = {"ok": False, "detail": "amb1 per-run silent-wrong rate missing"}

    common = sorted(set(ow) & set(nw))
    mean = lambda xs: sum(xs) / len(xs)
    try:
        co = [mean(ow[w]["cost"]) for w in common]
        cn = [mean(nw[w]["cost"]) for w in common]
        ok = bool(common) and sum(cn) <= 1.15 * sum(co) + 1e-9
        ratio = round(sum(cn) / sum(co), 3) if sum(co) else None
    except (KeyError, TypeError, ZeroDivisionError):
        ok, ratio = False, None
    c["cost"] = {"ok": ok, "detail": f"Σ per-workload mean cost new/old {ratio} (≤ 1.15)"}
    return {"criteria": c, "adopt": all(v["ok"] for v in c.values())}


def render(old: dict, new: dict, d: dict, old_root: str = "old", new_root: str = "new") -> str:
    out = ["# goal-ab-2 — trim + goal block + timestamp sentence (new) against dce7d4f (old)", "",
           f"old: `{old_root}` · new: `{new_root}` · rule, 90% bootstrap ({RESAMPLES} resamples, seed {SEED}) "
           "and margins sealed in refreeze(goal-ab-2) before the first run", "",
           f"**Decision: {'adopt' if d['adopt'] else 'do not adopt'}.**", "",
           "| criterion | holds | interval and margin |", "|---|---|---|"]
    for name in CRITERIA:
        cr = d["criteria"][name]
        out.append(f"| {name} | {'yes' if cr['ok'] else 'no'} | {cr['detail']} |")
    out += ["", "## Per workload", "",
            "| workload | arm | n | clean runs | oracle | coverage | cost $ |", "|---|---|---|---|---|---|---|"]
    for wl in sorted(set(old["workloads"]) | set(new["workloads"])):
        for arm, s in (("old", old), ("new", new)):
            w = s["workloads"].get(wl, {})
            clean = w.get("clean") or []
            out.append(f"| {wl} | {arm} | {w.get('n', 0)} | {sum(clean):g}/{len(clean)} | {w.get('oracle')} | "
                       f"{w.get('coverage')} | {w.get('mean_cost')} |")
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
    ap = argparse.ArgumentParser(prog="benchmark.goal_ab2")
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    old, new = collect(pathlib.Path(args.old)), collect(pathlib.Path(args.new))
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
