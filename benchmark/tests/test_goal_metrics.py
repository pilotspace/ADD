"""goal-metrics: score a task's goal block and its effect on plan and build (.add/tasks/goal-metrics.md)"""
import json
import pathlib
import subprocess

from benchmark import goal_metrics as gm

OLD = """## CARD
goal: a booking service with waitlist and cancellation policy · why: the prompt asks for it
## RULES
- M1 POST /bookings creates a booking (from: request)
"""

NEW = """## CARD
goal: expired sessions are refused with 401
why: stolen tokens stay usable forever today
out: refresh tokens → next task; admin revoke screen → never
done-when: C1, C2 · p95 login latency ≤ 200 ms
## RULES
- M1 a session older than 30 minutes is refused (from: request)
- M2 refresh tokens rotate on every use (derived: safer)
- M3 the admin can revoke from a screen list (derived: handy)
## CHECKS
- C1 covers: M1 · test_expired
- C2 covers: M2 · test_rotate
## EVIDENCE
C1 passed (3 tests); C2 passed.
"""

BULLETS = """## CARD
goal: the export endpoint returns CSV for one account
why: finance asked
out:
  - PDF export → later task
  - scheduled emails → owner decides
done-when: C1, C3
## CHECKS
- C1 covers: M1 · t1
"""


# --- C1: M1 -----------------------------------------------------------------------------
def test_parse_old_card():
    c = gm.parse_card(OLD)
    assert c["goal"] == "a booking service with waitlist and cancellation policy"
    assert c["why"] == "the prompt asks for it"
    assert c["out"] == [] and c["out_none"] is False and c["done_when"] == []


def test_parse_new_block_inline_and_bullets():
    c = gm.parse_card(NEW)
    assert c["goal"] == "expired sessions are refused with 401"
    assert c["why"].startswith("stolen tokens")
    assert c["out"] == ["refresh tokens → next task", "admin revoke screen → never"]
    assert c["done_when"] == ["C1, C2", "p95 login latency ≤ 200 ms"]
    b = gm.parse_card(BULLETS)
    assert b["out"] == ["PDF export → later task", "scheduled emails → owner decides"]
    assert b["done_when"] == ["C1, C3"]


def test_parse_out_none():
    c = gm.parse_card("## CARD\ngoal: x is refused\nwhy: y\nout: none — the request has no edges\n")
    assert c["out"] == [] and c["out_none"] is True
    assert gm.parse_card("no card here")["goal"] is None


# --- C2: M2 -----------------------------------------------------------------------------
def test_lint_kinds():
    k = lambda g: gm.lint(gm.parse_card(f"## CARD\ngoal: {g}\n"))["kind"]
    assert k("expired sessions are refused with 401") == "outcome"
    assert k("implement session expiry") == "activity"
    assert k("a booking service with waitlist and cancellation policy") == "deliverable"


def test_lint_observable_bounded_single():
    new = gm.lint(gm.parse_card(NEW))
    assert new["observable"] is True and new["bounded"] is True and new["single"] is True
    old = gm.lint(gm.parse_card(OLD))
    assert old["observable"] is False and old["bounded"] is False
    listy = gm.lint(gm.parse_card("## CARD\ngoal: login, logout and signup work\n"))
    assert listy["single"] is False
    none_ok = gm.lint(gm.parse_card("## CARD\ngoal: x is refused\nout: none — no edges\n"))
    assert none_ok["bounded"] is True
    bare_none = gm.lint(gm.parse_card("## CARD\ngoal: x is refused\nout: none\n"))
    assert bare_none["bounded"] is False                     # none needs a reason
    partial = gm.lint(gm.parse_card(BULLETS))
    assert partial["observable"] is False                    # C3 is not a check


# --- C3: M3 + R:ZERO --------------------------------------------------------------------
def test_done_when_coverage():
    assert gm.done_when_coverage(NEW) == 1.0                 # ids exist; threshold item counts
    assert gm.done_when_coverage(BULLETS) == 0.0             # C3 missing → the whole item fails
    assert gm.done_when_coverage(OLD) is None


# --- C4: M4 -----------------------------------------------------------------------------
def test_done_when_answered():
    text = NEW.replace("C1 passed (3 tests); C2 passed.", "C1 passed (3 tests).")
    assert gm.done_when_answered(NEW) == 0.5                 # threshold item has no id → not answered
    assert gm.done_when_answered(text) == 0.0                # C2 missing → "C1, C2" not answered
    assert gm.done_when_answered(OLD) is None
    assert gm.done_when_answered(NEW.replace("C1 passed (3 tests); C2 passed.", "")) is None


# --- C5: M5 -----------------------------------------------------------------------------
def test_out_of_limit_rules():
    assert gm.out_of_limit_rules(NEW) == 2                   # refresh tokens; admin revoke screen
    one_word = NEW.replace("- M2 refresh tokens rotate on every use (derived: safer)",
                           "- M2 the tokens are signed (derived: safer)")
    assert gm.out_of_limit_rules(one_word) == 1              # "tokens" alone is not "refresh tokens"
    assert gm.out_of_limit_rules(OLD) == 0


# --- git fixtures -----------------------------------------------------------------------
def _git(ws, *a):
    subprocess.run(["git", "-C", str(ws), *a], check=True, capture_output=True)


def _commit(ws, msg, files):
    for path, text in files.items():
        p = pathlib.Path(ws) / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "--allow-empty", "-m", msg)


def _task(slug, scope, goal="x is refused", why="w"):
    return (f"---\ntype: Task\nstatus: build\nscope: [{', '.join(scope)}]\n---\n"
            f"## CARD\ngoal: {goal}\nwhy: {why}\nout: y → later\ndone-when: C1\n"
            "## RULES\n- M1 x (from: request)\n## CHECKS\n- C1 covers: M1 · t\n## EVIDENCE\nC1 ok\n")


def _repo(tmp_path):
    ws = tmp_path / "ws"
    ws.mkdir(parents=True)
    _git(ws, "init", "-q")
    _git(ws, "config", "user.email", "t@t")
    _git(ws, "config", "user.name", "t")
    _commit(ws, "init", {"README.md": "r\n"})
    return ws


# --- C6: M6 + R:HOUSE -------------------------------------------------------------------
def test_task_scope_per_task(tmp_path):
    ws = _repo(tmp_path)
    _commit(ws, "freeze(alpha): a", {".add/tasks/alpha.md": _task("alpha", ["app/a.py"])})
    _commit(ws, "build alpha", {"app/a.py": "1\n", "app/extra.py": "1\n", ".gitignore": "x\n",
                                "app/__pycache__/a.pyc": "b"})
    _commit(ws, "verify(alpha): PASS", {".add/tasks/alpha.md": _task("alpha", ["app/a.py"])})
    _commit(ws, "freeze(beta): b", {".add/tasks/beta.md": _task("beta", ["app/b.py"])})
    _commit(ws, "build beta", {"app/b.py": "1\n"})
    rows = {r["slug"]: r for r in gm.task_scope(ws)}
    assert rows["alpha"]["outside"] == ["app/extra.py"]      # housekeeping excluded
    assert rows["alpha"]["changed"] == 2
    assert rows["beta"]["outside"] == [] and rows["beta"]["changed"] == 1   # alpha's files not here


# --- C7: M7 -----------------------------------------------------------------------------
def test_goal_drift(tmp_path):
    ws = _repo(tmp_path)
    _commit(ws, "freeze(alpha): a", {".add/tasks/alpha.md": _task("alpha", ["a"])})
    _commit(ws, "refreeze(alpha): why only", {".add/tasks/alpha.md": _task("alpha", ["a"], why="new why")})
    _commit(ws, "freeze(beta): b", {".add/tasks/beta.md": _task("beta", ["b"])})
    _commit(ws, "edit beta", {".add/tasks/beta.md": _task("beta", ["b"], goal="z is refused")})
    d = gm.goal_drift(ws)
    assert d["alpha"] == {"changed": False, "refreezes": 1}
    assert d["beta"] == {"changed": True, "refreezes": 0}


# --- C8: M8 -----------------------------------------------------------------------------
def test_cli_reports_and_exit_2(tmp_path):
    root = tmp_path / "runs"
    run = root / "rep0" / "add-4" / "goal1"
    run.mkdir(parents=True)
    ws = _repo(run.parent / "goal1x")
    (run / "workspace").symlink_to(ws)
    _commit(ws, "freeze(alpha): a", {".add/tasks/alpha.md": _task("alpha", ["app/a.py"])})
    _commit(ws, "build", {"app/a.py": "1\n", "app/z.py": "1\n"})
    (run / "record.json").write_text(json.dumps({"metrics": {}, "artifacts": {}}))
    s = gm.score_workspace(run / "workspace")
    assert s["tasks"] == 1 and s["files_outside_scope"] == 1 and s["done_when_coverage"] == 1.0
    out = tmp_path / "r.md"
    assert gm.main(["--runs", str(root), "--out", str(out)]) == 0
    assert "alpha" in out.read_text() or "x is refused" in out.read_text()
    empty = tmp_path / "empty"
    empty.mkdir()
    assert gm.main(["--runs", str(empty), "--out", str(out)]) == 2
