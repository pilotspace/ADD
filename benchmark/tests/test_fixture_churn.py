"""benchmark.fixture_churn counts wm2-only refreezes and splits fixture repairs (fixture-isolation, C2)."""
import json
import subprocess

from benchmark import fixture_churn as m


def _git(ws, *a):
    return subprocess.run(["git", "-C", str(ws), *a], check=True, capture_output=True, text=True).stdout


def _commit(ws, msg):
    _git(ws, "commit", "-q", "--allow-empty", "-m", msg)


def _repo(path):
    path.mkdir(parents=True)
    _git(path, "init", "-q")
    _git(path, "config", "user.email", "t@t")
    _git(path, "config", "user.name", "t")


def _rep(root, rep, wm1_msgs, wm2_msgs, cost=2.0, transcript=()):
    base = root / rep / "add-4"
    w1 = base / "wm1" / "workspace"
    _repo(w1)
    for msg in wm1_msgs:
        _commit(w1, msg)
    w2 = base / "wm2" / "workspace"
    subprocess.run(["git", "clone", "-q", str(w1), str(w2)], check=True)
    _git(w2, "config", "user.email", "t@t")
    _git(w2, "config", "user.name", "t")
    for msg in wm2_msgs:
        _commit(w2, msg)
    (base / "wm2" / "record.json").write_text(json.dumps({"metrics": {"cost_usd": cost}}))
    (base / "wm2" / "transcript.jsonl").write_text("\n".join(json.dumps(e) for e in transcript))
    return w1, w2


def test_classify():
    assert m.classify("refreeze(x): fix test-isolation bugs in two sealed checks") == "fixture"
    assert m.classify("refreeze(x): test_api.py's list fixture collided with the new no-overlap rule") == "fixture"
    assert m.classify("refreeze(x): CLI needs file-backed shared storage across invocations") == "other"
    assert m.classify("build(x): fixture helpers") is None
    assert m.classify("freeze(x): goal") is None


def test_wm1_history_is_not_counted(tmp_path):
    _rep(tmp_path, "rep0",
         ["freeze(a): g", "refreeze(a): fix stale fixture date"],
         ["freeze(b): g", "refreeze(b): isolate each test with its own data file", "refreeze(b): CLI storage"])
    row = m.score_rep(tmp_path / "rep0" / "add-4")
    assert row["fixture"] == 1
    assert row["other"] == 1
    assert row["cost"] == 2.0


def test_turns_and_test_runs(tmp_path):
    t = [{"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": "python -m pytest -q"}}]}},
         {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": "ls"}}]}},
         {"type": "user", "message": {"content": []}}]
    _rep(tmp_path, "rep0", ["freeze(a): g"], ["freeze(b): g"], transcript=t)
    row = m.score_rep(tmp_path / "rep0" / "add-4")
    assert row["turns"] == 2
    assert row["test_runs"] == 1


def test_main_prints_rows_and_summary(tmp_path, capsys):
    _rep(tmp_path, "rep0", ["freeze(a): g"], ["refreeze(b): overlap-safe test fixtures"], cost=1.0)
    _rep(tmp_path, "rep1", ["freeze(a): g"], ["freeze(b): g"], cost=3.0)
    assert m.main(["--runs", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "rep0\tfixture=1" in out
    assert "runs_with_fixture_refreeze=1/2" in out
    assert "mean_cost=2.0" in out
