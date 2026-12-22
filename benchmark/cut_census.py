"""cut_census — which ADD controls does a run actually use? (task add-cut-census)

A control counts as used only when its ARTIFACT exists: a frontmatter field filled, a section
line written, a file read, a commit made. Prose that merely mentions a control never counts.

Two sources, read the same way where they overlap:
* benchmark runs — `<root>/**/transcript.jsonl` beside `workspace/` and `record.json` (done only)
* a bundle — a project's own `.add/tasks/*.md` (status: done) plus its git history

Also measures what optional reads cost: for each Read (or `cat`) of a reference, persona or
persona-index file, its size in tokens (chars / 4) times the API calls that carry it after.

Stdlib. Usage:
    python3 -m benchmark.cut_census --runs ROOT [ROOT ...] --bundle REPO [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

TEMPLATE_RE = re.compile(r"<[^>]+>")


def _git(repo: pathlib.Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout


def _section(text: str, name: str) -> str:
    m = re.search(rf"^## {name}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def _field(text: str, name: str) -> str:
    m = re.search(rf"^{name}:\s*(.*)$", text, re.M)
    return m.group(1).split("#", 1)[0].strip() if m else ""


def _filled(value: str) -> bool:
    v = value.strip()
    return bool(v) and v not in ("[]", "") and not TEMPLATE_RE.fullmatch(v.strip("[]"))


SAME_KIND = {"acceptance", "unit", "regression", "e1", "e7"}


def second_evidence_kind(text: str) -> bool | None:
    """None without `risks:`; True when a check names a kind beyond acceptance (task evidence-inline).

    The kind is a CHECKS line's second `·` slot. A parenthesis only annotates it, so
    "acceptance (risks: authorization)" is still acceptance. An ASSUMPTION that states one kind
    only also counts: the skill's fallback for a thin spot is to say so."""
    if not _filled(_field(text, "risks")):
        return None
    for line in re.findall(r"^- C\d+\w* covers:.*$", _section(text, "CHECKS"), re.M):
        slots = re.split(r"\s*·\s*", line)
        if len(slots) < 3:
            continue
        kind = re.sub(r"\([^)]*\)", " ", slots[1]).lower()
        words = set(re.findall(r"[a-z0-9]+", kind)) - SAME_KIND
        if words:
            return True
    return bool(re.search(r"one kind only|acceptance only|single kind|one mode only",
                          _section(text, "ASSUMPTIONS"), re.I))


# --- task-file detectors: (control id, SKILL.md section, predicate over the task text) -------
TASK_CONTROLS = [
    ("risks-filled", "Direction: risks:", lambda t: _filled(_field(t, "risks"))),
    ("scope-filled", "Direction: scope:", lambda t: _filled(_field(t, "scope"))),
    ("gives-filled", "Direction: gives:", lambda t: _filled(_field(t, "gives"))),
    ("rule-derived", "RULES: derived:", lambda t: "derived:" in _section(t, "RULES")),
    ("rule-reject", "RULES: R:<CODE>", lambda t: bool(re.search(r"^- R:", _section(t, "RULES"), re.M))),
    ("assumptions", "ASSUMPTIONS", lambda t: bool(re.search(r"^- (A\d|none)", _section(t, "ASSUMPTIONS"), re.M))),
    ("assumption-dims", "ASSUMPTIONS: [dim] sweep",
     lambda t: bool(re.search(r"^- A\d+\s*\[\w+\]", _section(t, "ASSUMPTIONS"), re.M))),
    ("plan-regression", "PLAN: regression:", lambda t: "regression:" in _section(t, "PLAN")),
    ("checks-falsifier", "CHECKS: falsifier on every check",
     lambda t: (lambda cs: bool(cs) and all("falsifier" in c for c in cs))(
         re.findall(r"^- C\d+.*$", _section(t, "CHECKS"), re.M))),
    ("log", "Build: ## LOG (contract change noted)", lambda t: bool(_section(t, "LOG").strip())),
    ("evidence-verdict", "Verify: verdict",
     lambda t: bool(re.search(r"\b(PASS|RISK-ACCEPTED|HARD-STOP)\b", _section(t, "EVIDENCE")))),
    ("evidence-consumers", "Verify: consumers", lambda t: "consumer" in _section(t, "EVIDENCE").lower()),
    ("evidence-residue", "Verify: residue", lambda t: "residue" in _section(t, "EVIDENCE").lower()),
    ("evidence-probes", "Verify: probes:", lambda t: "probes" in _section(t, "EVIDENCE").lower()),
    ("evidence-lens", "Verify: lens:", lambda t: "lens" in _section(t, "EVIDENCE").lower()),
    ("observes", "Release: observes:", lambda t: "observes:" in t),
    ("risk-second-kind", "Direction: a second evidence kind for risks:",
     lambda t: bool(second_evidence_kind(t))),
    ("fixes-link", "Learn: escaped defect fixes:", lambda t: bool(_field(t, "fixes"))),
]

# --- reads: (control id, path fragment) -----------------------------------------------------
READ_CONTROLS = [
    ("read-ref-format", "references/format.md"),
    ("read-ref-evidence", "references/evidence.md"),
    ("read-ref-explore", "references/explore.md"),
    ("read-ref-personas", "references/personas.md"),
    ("read-personas", ".add/personas/"),
    ("read-personas-index", "personas-index/"),
]


def _events(path: pathlib.Path) -> list[dict]:
    out = []
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except ValueError:
                continue  # a truncated or partial stream line: skip it, keep the rest
    return out


def _tool_uses(events):
    """(event index, tool_use block) for every tool call, once per block id."""
    seen = set()
    for i, e in enumerate(events):
        if e.get("type") != "assistant":
            continue
        for c in e["message"].get("content", []) or []:
            if c.get("type") == "tool_use" and c.get("id") not in seen:
                seen.add(c.get("id"))
                yield i, c


def _results(events) -> dict:
    out = {}
    for e in events:
        if e.get("type") == "user":
            content = e.get("message", {}).get("content", [])
            for c in content if isinstance(content, list) else []:
                if c.get("type") == "tool_result":
                    body = c.get("content")
                    text = body if isinstance(body, str) else json.dumps(body)
                    out[c.get("tool_use_id")] = (text, bool(c.get("is_error")))
    return out


def _target(tu: dict) -> str:
    inp = tu.get("input") or {}
    return str(inp.get("file_path") or inp.get("path") or inp.get("command") or inp.get("pattern") or "")


def run_census(run: pathlib.Path) -> dict:
    """Controls used by one benchmark run (`run` holds transcript.jsonl and workspace/)."""
    events = _events(run / "transcript.jsonl")
    ws = run / "workspace"
    results = _results(events)
    uses = list(_tool_uses(events))
    api_msgs = []   # event index of each distinct API message
    seen_msg = set()
    for i, e in enumerate(events):
        if e.get("type") == "assistant" and e["message"].get("id") not in seen_msg:
            seen_msg.add(e["message"].get("id"))
            api_msgs.append(i)

    freeze_at = next((i for i, tu in uses if tu.get("name") == "Bash"
                      and re.search(r"(?<!re)freeze\(", str(tu.get("input", {}).get("command", "")))
                      and "commit" in str(tu.get("input", {}).get("command", ""))
                      and not results.get(tu.get("id"), ("", True))[1]), None)
    first_write = next((i for i, tu in uses if tu.get("name") in ("Write", "Edit")), None)

    used: dict[str, bool] = {}
    used["orient-project"] = any("PROJECT.md" in _target(tu) for i, tu in uses
                                 if first_write is None or i <= first_write)
    pre = [tu for i, tu in uses if freeze_at is None or i < freeze_at]
    used["stubs-notimplemented"] = any("NotImplementedError" in json.dumps(tu.get("input", {}))
                                       for tu in pre if tu.get("name") in ("Write", "Edit"))
    used["red-before-seal"] = any(
        tu.get("name") == "Bash" and re.search(r"\b\d+ failed\b|FAILED|AssertionError|NotImplementedError",
                                              results.get(tu.get("id"), ("", False))[0])
        for tu in pre)
    used["second-reader"] = any(tu.get("name") in ("Task", "Agent") or ".add/personas/" in _target(tu)
                                for tu in pre)
    used["subagent"] = any(tu.get("name") in ("Task", "Agent") for _, tu in uses)
    used["seal-diff"] = any(tu.get("name") == "Bash" and "git diff" in _target(tu)
                            and ("freeze" in _target(tu) or "$F" in _target(tu)) for _, tu in uses)

    carried: dict[str, int] = {}
    for cid, frag in READ_CONTROLS:
        hit = False
        for i, tu in uses:
            if tu.get("name") in ("Read", "Bash") and frag in _target(tu):
                hit = True
                text = results.get(tu.get("id"), ("", False))[0]
                later = sum(1 for m in api_msgs if m > i)
                carried[cid] = carried.get(cid, 0) + (len(text) // 4) * later
        used[cid] = hit

    log = _git(ws, "log", "--format=%s") if (ws / ".git").exists() else ""
    used["freeze-commit"] = bool(re.search(r"^freeze\(", log, re.M))
    used["refreeze-commit"] = bool(re.search(r"^refreeze\(", log, re.M))
    used["verify-commit"] = bool(re.search(r"^verify\(", log, re.M))
    base = _git(ws, "rev-list", "--max-parents=0", "HEAD").split()
    changed = _git(ws, "diff", "--name-only", base[0], "HEAD").split() if base else []
    used["learn-spec-delta"] = any(p.startswith(".add/specs/") for p in changed)
    used["project-card-update"] = ".add/PROJECT.md" in changed
    used["milestone-file"] = any(p.startswith(".add/milestones/") for p in changed)
    tasks = [p for p in changed if p.startswith(".add/tasks/") and p.endswith(".md")]
    used["task-file"] = bool(tasks)
    texts = [(ws / p).read_text(errors="replace") for p in tasks if (ws / p).exists()]
    for cid, _, pred in TASK_CONTROLS:
        used[cid] = any(pred(t) for t in texts)
    final = next((e for e in reversed(events) if e.get("type") == "result"), {})
    used["report-assumptions"] = bool(re.search(r"\bA\d+\b", str(final.get("result", ""))))
    return {"used": used, "carried_tokens": carried,
            "cache_read_tokens": sum(int(m.get("cacheReadInputTokens", 0) or 0)
                                     for m in (final.get("modelUsage") or {}).values())}


def bundle_census(repo: pathlib.Path) -> list[dict]:
    """Controls used by each closed task of a project's own bundle."""
    log = _git(repo, "log", "--format=%s")
    out = []
    for f in sorted((repo / ".add" / "tasks").glob("*.md")):
        text = f.read_text(errors="replace")
        if _field(text, "status") not in ("done",):
            continue
        slug = f.stem
        used = {cid: pred(text) for cid, _, pred in TASK_CONTROLS}
        used["task-file"] = True
        used["refreeze-commit"] = f"refreeze({slug})" in log
        used["verify-commit"] = f"verify({slug})" in log
        used["freeze-commit"] = f"freeze({slug})" in log
        out.append({"task": slug, "kind": _field(text, "kind") or "task", "used": used})
    return out


def _rate(rows, cid):
    vals = [r["used"][cid] for r in rows if cid in r["used"]]
    return (sum(vals), len(vals))


SECTIONS = {**{cid: sec for cid, sec, _ in TASK_CONTROLS},
            "orient-project": "Orient: one command", "stubs-notimplemented": "Turns: NotImplementedError stubs",
            "red-before-seal": "Seal: checks fail first", "second-reader": "Second reader before the seal",
            "subagent": "Turns: subagents", "seal-diff": "Verify: seal diff", "freeze-commit": "Seal: freeze commit",
            "refreeze-commit": "Build: refreeze", "verify-commit": "Verify: verify commit",
            "learn-spec-delta": "Learn: specs ## Deltas", "project-card-update": "Report: PROJECT.md CARD",
            "milestone-file": "Milestones", "task-file": "Task file", "report-assumptions": "Report: ASSUMPTIONS listed",
            **{cid: f"read {frag}" for cid, frag in READ_CONTROLS}}


def render(run_rows: list[dict], bundle_rows: list[dict]) -> str:
    ids = list(SECTIONS)
    lines = ["| control | SKILL.md | benchmark runs | bundle tasks | carried tokens / run (mean) |",
             "|---|---|---|---|---|"]
    for cid in ids:
        r_used, r_n = _rate(run_rows, cid)
        b_used, b_n = _rate(bundle_rows, cid)
        carry = [r["carried_tokens"].get(cid, 0) for r in run_rows]
        carry_txt = f"{sum(carry) / len(carry):,.0f}" if carry and any(carry) else ""
        lines.append(f"| {cid} | {SECTIONS[cid]} | {r_used}/{r_n} | "
                     f"{f'{b_used}/{b_n}' if b_n else 'n/a'} | {carry_txt} |")
    return "\n".join(lines) + "\n"


def collect_runs(roots) -> list[dict]:
    rows = []
    for root in roots:
        for t in sorted(pathlib.Path(root).rglob("transcript.jsonl")):
            rec = t.parent / "record.json"
            if not rec.exists() or json.loads(rec.read_text()).get("status") != "done":
                continue
            row = run_census(t.parent)
            row["run"] = str(t.parent)
            rows.append(row)
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cut_census")
    ap.add_argument("--runs", nargs="*", default=[])
    ap.add_argument("--bundle", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    runs = collect_runs(a.runs)
    bundle = bundle_census(pathlib.Path(a.bundle)) if a.bundle else []
    text = json.dumps({"runs": runs, "bundle": bundle}, indent=1) if a.json else render(runs, bundle)
    if a.out:
        pathlib.Path(a.out).write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
