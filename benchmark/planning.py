"""planning — measure the Direction (planning) beat of ADD runs (task ste100-planning-bench).

The planning slice is every transcript event up to and including the first Bash call whose
command makes a `freeze(` commit and whose result is not an error. From the slice:
API calls, tokens by class and an estimated cost share. Assistant events carry placeholder
output_tokens; the exact per-message output is on each `message_delta` stream event (keyed by
`api_message_id`), and those sum to the result event's main-thread output. From the workspace's first `freeze(`
commit: the contract's RULES, ASSUMPTIONS and CHECKS, coverage of RULES ids on `covers:` lines,
and falsifiers per check. From record.json: the scored amb1 and outcome metrics.

Reads transcripts, workspaces and records only. Stdlib.
Usage: python3 -m benchmark.planning <label>=<runs root> [<label>=<runs root> ...] [--out FILE]
"""
from __future__ import annotations

import json
import pathlib
import re
import statistics
import subprocess
import sys

# Relative price weights per token class (input = 1): Anthropic's published ratios for
# 1-hour cache writes (2x), cache reads (0.1x) and output (5x). Used only to split the run's
# reported total_cost_usd into a planning share; the total itself comes from the CLI.
WEIGHTS = {"input_tokens": 1.0, "cache_creation_input_tokens": 2.0,
           "cache_read_input_tokens": 0.1, "output_tokens": 5.0}
INPUT_SIDE = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
RECORD_KEYS = ("ambiguity_surface_rate", "oracle_pass_rate", "requirement_coverage", "cost_usd",
               "tokens_total", "time_to_first_edit")


def _events(path: pathlib.Path) -> list[dict]:
    out = []
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return out


def _weighted(usage: dict) -> float:
    return sum(usage.get(k, 0) * w for k, w in WEIGHTS.items())


def planning_slice(transcript: pathlib.Path) -> dict:
    events = _events(transcript)
    freeze_ids, ok_freeze = set(), None
    for e in events:
        if e.get("type") == "assistant":
            for c in e["message"].get("content", []):
                if c.get("type") == "tool_use" and c.get("name") == "Bash":
                    cmd = c.get("input", {}).get("command", "")
                    if "commit" in cmd and re.search(r"(?<!re)freeze\(", cmd):
                        freeze_ids.add(c["id"])
    # the first freeze call whose result is not an error ends the slice
    end_index = None
    for i, e in enumerate(events):
        if e.get("type") == "user":
            content = e.get("message", {}).get("content", [])
            for c in content if isinstance(content, list) else []:
                if c.get("type") == "tool_result" and c.get("tool_use_id") in freeze_ids and not c.get("is_error"):
                    end_index, ok_freeze = i, c["tool_use_id"]
                    break
        if end_index is not None:
            break
    seen, plan_usage, all_usage = set(), {k: 0 for k in WEIGHTS}, {k: 0 for k in WEIGHTS}
    plan_calls = all_calls = 0
    delta_out: dict = {}
    for e in events:
        ev = e.get("event") or {}
        if e.get("type") == "stream_event" and ev.get("type") == "message_delta":
            mid = e.get("api_message_id")
            delta_out[mid] = (ev.get("usage") or {}).get("output_tokens", 0) or 0
    plan_ids: set = set()
    for i, e in enumerate(events):
        if e.get("type") != "assistant":
            continue
        in_plan = end_index is not None and i < end_index
        mid = e["message"].get("id")
        if in_plan:
            plan_ids.add(mid)
        if mid in seen:
            continue
        seen.add(mid)
        u = e["message"].get("usage", {})
        all_calls += 1
        for k in INPUT_SIDE:
            all_usage[k] += u.get(k, 0) or 0
            plan_usage[k] += (u.get(k, 0) or 0) if in_plan else 0
        plan_calls += in_plan
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    total_cost = result.get("total_cost_usd")
    all_usage["output_tokens"] = (result.get("usage") or {}).get("output_tokens", 0) or sum(delta_out.values())
    plan_usage["output_tokens"] = sum(delta_out.get(m, 0) for m in plan_ids)
    share = _weighted(plan_usage) / _weighted(all_usage) if _weighted(all_usage) else None
    return {
        "froze": end_index is not None,
        "plan_api_calls": plan_calls if end_index is not None else None,
        "all_api_calls": all_calls,
        "plan_input_tokens": sum(plan_usage[k] for k in INPUT_SIDE) if end_index is not None else None,
        "plan_output_tokens": plan_usage["output_tokens"] if end_index is not None else None,
        "plan_cost_share_est": share if end_index is not None else None,
        "plan_cost_usd_est": (share * total_cost) if (end_index is not None and total_cost) else None,
        "total_cost_usd": total_cost,
        "num_turns": result.get("num_turns"),
    }


def _git(ws: pathlib.Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(ws), *args], capture_output=True, text=True).stdout


def _section(text: str, name: str) -> str:
    m = re.search(rf"^## {name}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def contract(ws: pathlib.Path) -> dict:
    sha = _git(ws, "log", "--reverse", "--format=%H", "--grep=^freeze(").split()
    if not sha:
        return {"contract": False}
    sha = sha[0]
    files = [f for f in _git(ws, "show", "--name-only", "--format=", sha).split()
             if f.startswith(".add/tasks/") and f.endswith(".md")]
    rules = assumptions = checks = falsifiers = covered = 0
    rule_ids: set[str] = set()
    covered_ids: set[str] = set()
    for f in files:
        text = _git(ws, "show", f"{sha}:{f}")
        r = re.findall(r"^- (M\d+|R:[A-Z0-9_-]+)", _section(text, "RULES"), re.M)
        rule_ids |= {f"{f}:{x}" for x in r}
        assumptions += len(re.findall(r"^- (A\d+|none)", _section(text, "ASSUMPTIONS"), re.M))
        for line in re.findall(r"^- C\d+.*$", _section(text, "CHECKS"), re.M):
            checks += 1
            falsifiers += "falsifier:" in line
            cov = re.search(r"covers:\s*([^·]*)", line)
            if cov:
                covered_ids |= {f"{f}:{x}" for x in re.findall(r"M\d+|R:[A-Z0-9_-]+", cov.group(1))}
    rules = len(rule_ids)
    covered = len(rule_ids & covered_ids)
    return {"contract": True, "task_files": len(files), "rules": rules, "assumptions": assumptions,
            "checks": checks, "rule_coverage": covered / rules if rules else None,
            "falsifier_rate": falsifiers / checks if checks else None}


def collect(root: pathlib.Path) -> list[dict]:
    rows = []
    for transcript in sorted(root.rglob("transcript.jsonl")):
        run = transcript.parent
        row = {"run": str(run.relative_to(root))}
        row.update(planning_slice(transcript))
        ws = run / "workspace"
        row.update(contract(ws) if ws.exists() else {"contract": False})
        rec = run / "record.json"
        if rec.exists():
            data = json.loads(rec.read_text())
            flat = {**data, **data.get("metrics", {}), **data.get("scores", {})}
            for k in RECORD_KEYS:
                if k in flat:
                    row[k] = flat[k]
        rows.append(row)
    return rows


def _mean(vals):
    vals = [v for v in vals if isinstance(v, (int, float))]
    if not vals:
        return "—"
    m = statistics.mean(vals)
    sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
    return f"{m:.3g} ± {sd:.2g} (n={len(vals)})"


METRICS = ("plan_api_calls", "plan_input_tokens", "plan_output_tokens", "plan_cost_usd_est",
           "plan_cost_share_est",
           "rules", "assumptions", "checks", "rule_coverage", "falsifier_rate",
           "ambiguity_surface_rate", "oracle_pass_rate", "requirement_coverage",
           "total_cost_usd", "num_turns")


def render(groups: dict[str, list[dict]]) -> str:
    labels = list(groups)
    out = ["| metric | " + " | ".join(labels) + " |", "|---|" + "---|" * len(labels)]
    for m in METRICS:
        out.append(f"| {m} | " + " | ".join(_mean([r.get(m) for r in groups[l]]) for l in labels) + " |")
    out.append("")
    out.append("Per run:")
    out.append("")
    for l in labels:
        for r in groups[l]:
            out.append(f"- {l} {r['run']}: " + ", ".join(
                f"{k}={r[k]:.3g}" if isinstance(r.get(k), float) else f"{k}={r.get(k)}" for k in ("froze", *METRICS)))
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    out = None
    if "--out" in argv:
        i = argv.index("--out")
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    groups = {}
    for spec in argv:
        label, root = spec.split("=", 1)
        groups[label] = collect(pathlib.Path(root))
    text = render(groups)
    if out:
        pathlib.Path(out).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
