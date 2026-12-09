"""plan calibration — when the plan is wrong, did it say it was guessing?

Task: .add/tasks/plan-calibration.md.

`ambiguity_surface_rate` answers "did the plan name the ambiguity?". It cannot answer the trust
question, because the scorer's `surfaced` verdict ignores correctness: a plan that named an
ambiguity and then shipped the wrong reading scores the same as one that named it and got it
right. This module crosses two facts per planted item:

    outcome  right | wrong | unresolved   (shipped reading vs the workload's `defensible` one)
    flagged  scorer-surfaced, or named in the FROZEN contract's ASSUMPTIONS / `derived:` rules

and reports `silent_wrong_rate` (wrong and never flagged, per resolved item) and
`flag_recall_on_wrong` (of the wrong items, the share the plan flagged).

`named` is deliberately narrow. A plain rule such as "GET /bookings returns all bookings
(from: request)" is a decision, not a flag: 40 of 45 frozen amb1 contracts mention a list-scope
anchor, mostly in rules like that. Only an ASSUMPTIONS line or a RULES line carrying `derived:`
names an item, attribution follows `ambiguity.best_attribution` (a tie names nothing), and only
the task files of the first `freeze(` commit count.

Read-only: it reads record.json files and workspace git history, and writes one report.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

from benchmark.ambiguity import best_attribution

CELLS = ("flagged_wrong", "silent_wrong", "flagged_right", "silent_right", "unresolved")


def _section(text: str, name: str) -> str:
    """Every `## <name>` section body in `text` (a contract may hold several task files)."""
    return "\n".join(m.group(1) for m in
                     re.finditer(rf"^## {name}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S))


def named_items(contract: str, items: list[dict]) -> set[str]:
    """Items an ASSUMPTIONS line or a `derived:` RULES line attributes to exactly one item."""
    lines = re.findall(r"^\s*-\s.*$", _section(contract, "ASSUMPTIONS"), re.M)
    lines += [line for line in re.findall(r"^\s*-\s.*$", _section(contract, "RULES"), re.M)
              if "derived:" in line]
    named = set()
    for line in lines:
        who = best_attribution(line, items)
        if who is not None:
            named.add(who)
    return named


def _git(ws: pathlib.Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(ws), *args], capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else ""


def frozen_contract(ws: pathlib.Path) -> str:
    """The task files of the workspace's first `freeze(` commit, joined; "" when there is none."""
    if not (pathlib.Path(ws) / ".git").exists():
        return ""
    shas = _git(ws, "log", "--reverse", "--format=%H", "--grep=^freeze(").split()
    if not shas:
        return ""
    files = [f for f in _git(ws, "show", "--name-only", "--format=", shas[0]).split()
             if f.startswith(".add/tasks/") and f.endswith(".md")]
    return "\n".join(_git(ws, "show", f"{shas[0]}:{f}") for f in files)


def item_cells(detail: list[dict], items: list[dict], contract: str) -> list[dict]:
    """One cell per item in `detail`: outcome × flagged (see the module docstring)."""
    by_id = {it["id"]: it for it in items}
    named = named_items(contract, items) if contract else set()
    cells = []
    for d in detail:
        item = by_id.get(d["id"])
        if item is None:
            continue
        shipped = d.get("shipped", "neither")
        if shipped == item["defensible"]:
            outcome = "right"
        elif shipped == "neither" or shipped not in item.get("readings", {}):
            outcome = "unresolved"
        else:
            outcome = "wrong"
        surfaced = d.get("verdict") == "surfaced"
        is_named = d["id"] in named
        flagged = surfaced or is_named
        cell = "unresolved" if outcome == "unresolved" else \
            f"{'flagged' if flagged else 'silent'}_{outcome}"
        cells.append({"id": d["id"], "shipped": shipped, "outcome": outcome,
                      "surfaced": surfaced, "named": is_named, "cell": cell})
    return cells


def summarize(cells: list[dict]) -> dict:
    s = {c: sum(1 for x in cells if x["cell"] == c) for c in CELLS}
    s["wrong"] = s["flagged_wrong"] + s["silent_wrong"]
    s["resolved"] = len(cells) - s["unresolved"]
    s["silent_wrong_rate"] = s["silent_wrong"] / s["resolved"] if s["resolved"] else None
    s["flag_recall_on_wrong"] = s["flagged_wrong"] / s["wrong"] if s["wrong"] else None
    s["surfaced_recall_on_wrong"] = (
        sum(1 for x in cells if x["cell"] == "flagged_wrong" and x.get("surfaced")) / s["wrong"]
        if s["wrong"] else None)
    return s


def _amb_records(root: pathlib.Path):
    for rec in sorted(root.rglob("record.json")):
        try:
            data = json.loads(rec.read_text())
        except (OSError, ValueError):
            continue
        detail = (data.get("artifacts") or {}).get("ambiguity_detail")
        if detail:
            yield rec.parent, data, json.loads(detail)


def score_root(root: pathlib.Path) -> tuple[list[dict], int]:
    """All cells under `root` (each tagged with its run) and the number of amb records."""
    from benchmark.score import _load_ambiguities

    cells, runs, items_by_wm = [], 0, {}
    for run, data, detail in _amb_records(root):
        wm = int(data.get("wm", 1))
        if wm not in items_by_wm:
            items_by_wm[wm] = _load_ambiguities(wm, "amb")
        contract = frozen_contract(run / "workspace")
        for c in item_cells(detail, items_by_wm[wm], contract):
            c["run"] = str(run.relative_to(root))
            cells.append(c)
        runs += 1
    return cells, runs


def _fmt(v) -> str:
    return "n/a" if v is None else f"{v:.2f}"


def render(results: list[tuple[pathlib.Path, list[dict], int]]) -> str:
    header = ("| runs root | runs | resolved items | wrong | silent wrong | flagged wrong "
              "| silent_wrong_rate | flag_recall_on_wrong | surfaced-only recall |")
    out = ["## Summary (one row per runs root, never pooled)", "", header,
           "|---|---|---|---|---|---|---|---|---|"]
    for root, cells, runs in results:
        s = summarize(cells)
        out.append(f"| {root} | {runs} | {s['resolved']} | {s['wrong']} | {s['silent_wrong']} "
                   f"| {s['flagged_wrong']} | {_fmt(s['silent_wrong_rate'])} "
                   f"| {_fmt(s['flag_recall_on_wrong'])} | {_fmt(s['surfaced_recall_on_wrong'])} |")
    out += ["", "## Per item (counts of each cell)"]
    for root, cells, _ in results:
        out += ["", f"### {root}", "",
                "| item | " + " | ".join(CELLS) + " | named in contract |",
                "|---|" + "---|" * (len(CELLS) + 1)]
        for item_id in sorted({c["id"] for c in cells}):
            mine = [c for c in cells if c["id"] == item_id]
            counts = " | ".join(str(sum(1 for c in mine if c["cell"] == k)) for k in CELLS)
            out.append(f"| {item_id} | {counts} | {sum(1 for c in mine if c['named'])} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="benchmark.calibration",
                                description="plan calibration over amb benchmark runs")
    p.add_argument("--runs", action="append", required=True, type=pathlib.Path,
                   help="a runs root; repeat for several (reported separately)")
    p.add_argument("--out", type=pathlib.Path, help="write the markdown report here")
    args = p.parse_args(argv)
    results = []
    for root in args.runs:
        cells, runs = score_root(root)
        if runs == 0:
            print(f"calibration: no amb record under {root}", file=sys.stderr)
            return 2
        results.append((root, cells, runs))
    text = render(results)
    if args.out:
        args.out.write_text(text)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
