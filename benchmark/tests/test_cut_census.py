"""cut_census detectors fire on artifacts, not prose (task add-cut-census)."""
import json
import pathlib
import subprocess

from benchmark.cut_census import bundle_census, run_census

TASK = """---
type: Task
title: t
status: done
risks: [data]
scope: [app/]
gives: []
---
## RULES
- M1 do it (from: request)
- R:BAD refuse it (derived: why)
## ASSUMPTIONS
- A1 [who] silent → owner → cost
## PLAN
strategy: s · check: c · regression: full suite
## CHECKS
- C1 covers: M1 · acceptance · t1 · falsifier: off by one
- C2 covers: R:BAD · acceptance · t2
## EVIDENCE
verdict: PASS · consumers: none · residue: clean
"""


def _a(mid, *blocks):
    return {"type": "assistant", "message": {"id": mid, "content": list(blocks)}}


def _tu(tid, name, **inp):
    return {"type": "tool_use", "id": tid, "name": name, "input": inp}


def _res(tid, text, err=False):
    return {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": tid,
                                                     "content": text, "is_error": err}]}}


def _git(ws, *a):
    subprocess.run(["git", "-C", str(ws), "-c", "user.email=a@b", "-c", "user.name=a", *a],
                   check=True, capture_output=True)


def _run(tmp_path):
    run = tmp_path / "run"
    ws = run / "workspace"
    (ws / ".add" / "tasks").mkdir(parents=True)
    _git(ws, "init", "-q")
    _git(ws, "commit", "-q", "--allow-empty", "-m", "chore(bench): workspace baseline")
    (ws / ".add" / "tasks" / "t.md").write_text(TASK)
    _git(ws, "add", ".")
    _git(ws, "commit", "-q", "-m", "freeze(t): goal")
    _git(ws, "commit", "-q", "--allow-empty", "-m", "verify(t): PASS")
    events = [
        _a("m1", _tu("r1", "Read", file_path="/w/.add/PROJECT.md")), _res("r1", "project"),
        _a("m2", _tu("r2", "Read", file_path="/w/.claude/skills/add/references/evidence.md")),
        _res("r2", "x" * 400),
        _a("m3", _tu("w1", "Write", file_path="/w/app/x.py", content="raise NotImplementedError")),
        _res("w1", "ok"),
        _a("m4", _tu("b1", "Bash", command="pytest -q")), _res("b1", "1 failed, 2 passed"),
        _a("m5", _tu("b2", "Bash", command="git commit -qm 'freeze(t): goal'")), _res("b2", "ok"),
        _a("m6", {"type": "text", "text": "The skill says observes: and lens: matter."}),
        {"type": "result", "result": "done; A1 taken", "modelUsage": {"m": {"cacheReadInputTokens": 5000}}},
    ]
    (run / "transcript.jsonl").write_text("\n".join(json.dumps(e) for e in events) + "\n")
    return run


def test_run_detectors_fire_on_artifacts(tmp_path):
    c = run_census(_run(tmp_path))
    u = c["used"]
    for cid in ("orient-project", "stubs-notimplemented", "red-before-seal", "freeze-commit", "verify-commit",
                "task-file", "risks-filled", "scope-filled", "rule-derived", "rule-reject", "assumptions",
                "assumption-dims", "plan-regression", "evidence-verdict", "evidence-consumers",
                "evidence-residue", "read-ref-evidence", "report-assumptions"):
        assert u[cid], cid
    # prose mentioning a control is not its use; gives: [] is not filled; C2 has no falsifier
    for cid in ("observes", "evidence-lens", "gives-filled", "checks-falsifier", "refreeze-commit",
                "read-ref-format", "second-reader", "subagent", "learn-spec-delta", "milestone-file"):
        assert not u[cid], cid
    # 400 chars = 100 tokens, carried by the 4 API messages after the read (m3..m6)
    assert c["carried_tokens"]["read-ref-evidence"] == 400
    assert c["cache_read_tokens"] == 5000


def test_bundle_reads_closed_tasks_only(tmp_path):
    repo = tmp_path / "repo"
    (repo / ".add" / "tasks").mkdir(parents=True)
    (repo / ".add" / "tasks" / "t.md").write_text(TASK)
    (repo / ".add" / "tasks" / "open.md").write_text(TASK.replace("status: done", "status: build"))
    _git(repo, "init", "-q")
    _git(repo, "commit", "-q", "--allow-empty", "-m", "refreeze(t): why")
    rows = bundle_census(repo)
    assert [r["task"] for r in rows] == ["t"]
    assert rows[0]["used"]["refreeze-commit"] and not rows[0]["used"]["verify-commit"]
