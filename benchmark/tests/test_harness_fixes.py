"""Checks for task bench-harness-fixes: defects the 2026-12-07 harness review confirmed on real runs."""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import textwrap
import time

import pytest

from benchmark.arms.loader import Arm
from benchmark.runner.core import _parse_tokens_and_cost, _zero_metrics, execute_wm
from benchmark.schema.run_record import validate

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
WORKSPACE_GIT = REPO_ROOT / "benchmark" / "arms" / "workspace_git.py"


def _arm(steps=None) -> Arm:
    return Arm(name="fake-arm", setup_steps=list(steps or []), prompt_wrapper="raw", pin="",
               same_model=True, token_ceiling=200000, turn_ceiling=60)


def _script(tmp_path, name, body) -> pathlib.Path:
    p = tmp_path / name
    p.write_text(textwrap.dedent(body))
    return p


def _record(status="done", coverage=1.0, arm="add-4", artifacts=None):
    metrics = _zero_metrics()
    metrics["requirement_coverage"] = coverage
    metrics["oracle_pass_rate"] = coverage
    return validate({"arm": arm, "wm": 1, "rep": 0, "status": status, "metrics": metrics,
                     "artifacts": {"workspace": "w", "transcript": "t", "oracle_report": "",
                                   **(artifacts or {})}})


RESULT = {"type": "result", "total_cost_usd": 0.5,
          "usage": {"input_tokens": 1, "output_tokens": 2, "cache_creation_input_tokens": 3,
                    "cache_read_input_tokens": 4}}


# --- M1 / M2 -----------------------------------------------------------------------------

def test_aggregate_reps_excludes_failed():
    from benchmark.pilot import aggregate_reps
    entry = aggregate_reps([_record(coverage=1.0), _record(status="failed", coverage=0.0)])[("add-4", 1)]
    assert entry["n"] == 1 and entry["n_failed"] == 1
    assert entry["fidelity"]["mean"] == 1.0 and entry["fidelity"]["min"] == 1.0


def test_report_cell_shows_status_for_failed(tmp_path):
    from benchmark.report import _render_cell
    cell = _render_cell("add-4", 3, "requirement_coverage", _record(status="failed", coverage=0.0), tmp_path)
    assert "failed" in cell and "0.00" not in cell


# --- M3 / M4 / M5 ------------------------------------------------------------------------

_FLAKY = """
import json, os, pathlib, sys
counter = pathlib.Path({counter!r})
n = int(counter.read_text()) if counter.exists() else 0
counter.write_text(str(n + 1))
if n == 0:
    pathlib.Path("junk.txt").write_text("attempt one was here")
    print(json.dumps({{"type": "system", "subtype": "init", "marker": "ATTEMPT-ONE"}}))
    {first_exit}
print(json.dumps({{"type": "system", "subtype": "init", "saw_junk": os.path.exists("junk.txt")}}))
print(json.dumps({result!r}))
sys.exit(0)
"""


def _flaky(tmp_path, first_exit="sys.exit(1)"):
    return _script(tmp_path, "flaky.py", _FLAKY.format(counter=str(tmp_path / "n.txt"),
                                                      first_exit=first_exit, result=json.dumps(RESULT)))


def test_retry_resets_workspace_and_splits_transcripts(tmp_path):
    record = execute_wm(_arm([f"python3 {WORKSPACE_GIT}"]), 1,
                        agent_cmd=[sys.executable, str(_flaky(tmp_path))], timeout_s=20, retries=1,
                        runs_root=tmp_path / "runs", backoff_s=0)
    assert record.status == "done"
    main = pathlib.Path(record.artifacts["transcript"])
    text = main.read_text()
    assert "ATTEMPT-ONE" not in text, "the final transcript keeps the failed attempt"
    assert '"saw_junk": false' in text, "attempt 2 ran in attempt 1's dirty workspace"
    first = main.with_name("transcript.attempt1.jsonl")
    assert first.exists() and "ATTEMPT-ONE" in first.read_text()
    assert "rc=1" in record.artifacts["attempts"] and "no result" in record.artifacts["attempts"]


def test_infra_failure_backs_off(tmp_path):
    start = time.monotonic()
    record = execute_wm(_arm(), 1, agent_cmd=[sys.executable, str(_flaky(tmp_path))], timeout_s=20,
                        retries=1, runs_root=tmp_path / "runs", backoff_s=1.0)
    assert record.status == "done"
    assert time.monotonic() - start >= 1.0, "no backoff before retrying an infrastructure failure"
    assert "reset: unavailable" in record.artifacts["attempts"]


def test_failed_attempt_cost_is_kept(tmp_path):
    paid = json.dumps({**RESULT, "total_cost_usd": 0.3})
    script = _flaky(tmp_path, first_exit=f"print({paid!r}); sys.exit(1)")
    record = execute_wm(_arm(), 1, agent_cmd=[sys.executable, str(script)], timeout_s=20, retries=1,
                        runs_root=tmp_path / "runs", backoff_s=0)
    assert record.status == "done"
    assert float(record.artifacts["failed_attempts_cost_usd"]) == pytest.approx(0.3)
    assert "rc=1" in record.artifacts["attempts"] and "result" in record.artifacts["attempts"]


# --- M6 ----------------------------------------------------------------------------------

def test_tokens_from_result_modelusage_only():
    placeholder = json.dumps({"type": "assistant", "message": {"id": "m", "usage": {"input_tokens": 9,
                              "output_tokens": 1}}})
    assert _parse_tokens_and_cost([placeholder]) == (0, 0.0, True)
    result = {**RESULT, "modelUsage": {
        "main": {"inputTokens": 10, "outputTokens": 20, "cacheReadInputTokens": 30, "cacheCreationInputTokens": 40},
        "sub": {"inputTokens": 1, "outputTokens": 2, "cacheReadInputTokens": 3, "cacheCreationInputTokens": 4}}}
    assert _parse_tokens_and_cost([placeholder, json.dumps(result)]) == (110, 0.5, False)
    assert _parse_tokens_and_cost([json.dumps(RESULT)]) == (10, 0.5, False)


# --- M7 / M8 / M9 ------------------------------------------------------------------------

def test_skill_override_is_installed_and_stamped(tmp_path):
    from benchmark.pilot import apply_skill_override
    skill = tmp_path / "SKILL.md"
    skill.write_text("# variant skill\n")
    steps = ["python3 -c \"import pathlib; p=pathlib.Path('.claude/skills/add'); p.mkdir(parents=True); "
             "(p/'SKILL.md').write_text('original')\"", f"python3 {WORKSPACE_GIT}"]
    arm = apply_skill_override(_arm(steps), skill)
    assert arm.setup_steps[-1].endswith("workspace_git.py"), "the copy must precede the baseline commit"
    ok = _script(tmp_path, "ok.py", f"import json; print(json.dumps({json.dumps(RESULT)!r}))")
    record = execute_wm(arm, 1, agent_cmd=[sys.executable, str(ok)], timeout_s=20, retries=0,
                        runs_root=tmp_path / "runs", backoff_s=0)
    ws = pathlib.Path(record.artifacts["workspace"])
    assert (ws / ".claude/skills/add/SKILL.md").read_text() == "# variant skill\n"
    assert record.artifacts["skill_sha256"] == hashlib.sha256(b"# variant skill\n").hexdigest()
    import subprocess
    dirty = subprocess.run(["git", "-C", str(ws), "status", "--porcelain", ".claude"],
                           capture_output=True, text=True).stdout
    assert not dirty.strip(), "the override is not part of the baseline commit"


def test_campaign_splits_by_skill_hash(tmp_path):
    from benchmark.campaign import aggregate
    for i, h in enumerate(("a" * 64, "a" * 64, "b" * 64)):
        d = tmp_path / f"r{i}"
        d.mkdir()
        (d / "record.json").write_text(_record(artifacts={"skill_sha256": h}).to_json())
    arms = aggregate([tmp_path])["arms"]
    assert set(arms) == {"add-4@aaaaaaaa", "add-4@bbbbbbbb"}
    assert arms["add-4@aaaaaaaa"]["reps"] == 2


# --- M10 / M11 ---------------------------------------------------------------------------

def _assistant(mid, cache_read=100, content=None):
    return json.dumps({"type": "assistant", "message": {"id": mid, "content": content or [{"type": "text", "text": "x"}],
                       "usage": {"cache_read_input_tokens": cache_read, "input_tokens": 1, "output_tokens": 1}}})


def test_anatomy_dedupes_by_message_id(tmp_path):
    from benchmark.anatomy import token_anatomy
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join([_assistant("m1"), _assistant("m1"), _assistant("m2", 50)]) + "\n")
    a = token_anatomy(t)
    assert a["total_cache_read"] == 150 and a["turns"] == 2


def test_planning_output_from_message_delta(tmp_path):
    from benchmark.planning import planning_slice
    freeze = {"type": "tool_use", "id": "tu1", "name": "Bash",
              "input": {"command": "git commit -qm 'freeze(x): y'"}}
    lines = [
        _assistant("m1", content=[{"type": "text", "text": "a" * 10}]),
        json.dumps({"type": "stream_event", "event": {"type": "message_delta", "usage": {"output_tokens": 40}},
                    "api_message_id": "m1"}),
        _assistant("m2", content=[freeze]),
        json.dumps({"type": "stream_event", "event": {"type": "message_delta", "usage": {"output_tokens": 60}},
                    "api_message_id": "m2"}),
        json.dumps({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "tu1"}]}}),
        _assistant("m3", content=[{"type": "text", "text": "b" * 10000}]),
        json.dumps({"type": "stream_event", "event": {"type": "message_delta", "usage": {"output_tokens": 900}},
                    "api_message_id": "m3"}),
        json.dumps({**RESULT, "usage": {**RESULT["usage"], "output_tokens": 1000}}),
    ]
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join(lines) + "\n")
    s = planning_slice(t)
    assert s["froze"] and s["plan_api_calls"] == 2
    assert s["plan_output_tokens"] == 100


# --- M12 / M13 / R:NO-TUNE ---------------------------------------------------------------

def _bash(cmd):
    return json.dumps({"type": "assistant", "message": {"id": cmd[:8], "content": [
        {"type": "tool_use", "id": "b", "name": "Bash", "input": {"command": cmd}}]}})


def _say(text):
    return json.dumps({"type": "assistant", "message": {"id": text[:8], "content": [{"type": "text", "text": text}]}})


def test_cut_point_ignores_commit_heredoc_and_keeps_bash_prose(tmp_path):
    from benchmark.score import _first_code_write_offset, transcript_prose
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join([
        _say("BEFORE"),
        _bash("git commit -qm \"$(cat <<'EOF'\nfreeze(x): goal\nEOF\n)\""),
        _bash("cat > NOTES.md <<'EOF'\nOPEN-QUESTION: who may cancel?\nEOF"),
        _say("STILL-BEFORE"),
        _bash("cat > app/main.py <<'EOF'\nprint(1)\nEOF"),
        _say("AFTER"),
    ]) + "\n")
    prose, edit_pos = transcript_prose(t)
    assert "OPEN-QUESTION: who may cancel?" in prose[:edit_pos]
    assert "STILL-BEFORE" in prose[:edit_pos] and "AFTER" in prose[edit_pos:]
    raw = t.read_text()
    assert raw.index("app/main.py") > _first_code_write_offset(t) > raw.index("NOTES.md")


def test_detail_does_not_search_final_state_files(tmp_path, monkeypatch):
    import benchmark.ambiguity as A
    from benchmark.score import compute_ambiguity_detail
    seen = []
    real = A.classify

    def spy(**kw):
        seen.append(tuple(kw["artifacts"]))
        return real(**kw)

    monkeypatch.setattr(A, "classify", spy)
    ws = tmp_path / "ws"
    ws.mkdir()
    (ws / "NOTES.md").write_text("Written after the code: who may cancel is ambiguous.\n")
    t = tmp_path / "t.jsonl"
    write = json.dumps({"type": "assistant", "message": {"id": "w", "content": [{"type": "tool_use", "id": "w1",
                        "name": "Write", "input": {"file_path": str(ws / "NOTES.md"), "content": "draft"}}]}})
    t.write_text(_say("hello") + "\n" + write + "\n")
    compute_ambiguity_detail(ws, t, 1, "amb")
    assert seen and all(a == () for a in seen)


def test_detector_vocabulary_unchanged():
    import benchmark.ambiguity as A
    from benchmark.score import _load_ambiguities
    items = _load_ambiguities(1, "amb")
    blob = json.dumps({"markers": sorted(A.MARKERS),
                       "anchors": {i["id"]: sorted(i.get("anchors", [])) for i in items}},
                      sort_keys=True, default=str)
    assert hashlib.sha256(blob.encode()).hexdigest() == \
        "05e9b01d5b3b06ea414d1366bdf844d274a67347eaf25319449241c6c270a498"


def test_shell_noise_redirects_do_not_move_the_cut_point():
    """refreeze: base/rep0's first command `cat SKILL.md 2>/dev/null | head` closed the window."""
    from benchmark.score import _bash_commits
    for cmd in ("cat .claude/skills/add/SKILL.md 2>/dev/null | head -400",
                "python -m pytest -q > /dev/null 2>&1", "pytest -q > out.log", "ls &> /tmp/x",
                "echo hi >&2"):
        assert not _bash_commits(cmd), cmd
    for cmd in ("cat > app/main.py <<'EOF'\nx\nEOF", "echo '{}' > config.json", "tee -a app.ts < x"):
        assert _bash_commits(cmd), cmd
