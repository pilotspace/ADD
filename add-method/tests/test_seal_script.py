"""seal.sh: the seal as commands. Each test builds a throwaway git repo and drives the script."""
import pathlib
import subprocess

import pytest

SEAL = pathlib.Path(__file__).resolve().parents[1] / "skill" / "add" / "scripts" / "seal.sh"
CHECK = "python3 check_c.py"

TASK = """---
type: Task
title: f returns one
kind: feature
status: direction
risks: []
scope: [calc.py, check_c.py]
gives: []
---
## CARD
goal: f returns one
## RULES
- M1 f() is 1 (from: request)
## CHECKS
- C1 covers: M1 · acceptance · check_c.py · falsifier: f returns 0
## EVIDENCE
"""


def sh(repo, *args, ok=True):
    r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
    if ok:
        assert r.returncode == 0, r.stdout + r.stderr
    return r


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout


def write(repo, name, text):
    p = repo / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.email", "t@example.com")
    git(tmp_path, "config", "user.name", "t")
    write(tmp_path, "README", "x\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "base")
    write(tmp_path, ".add/tasks/one.md", TASK)
    write(tmp_path, "calc.py", "def f():\n    raise NotImplementedError\n")
    write(tmp_path, "check_c.py", "from calc import f\nassert f() == 1\n")
    return tmp_path


def frozen(repo):
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    return repo


def test_freeze_refuses_a_green_check(repo):
    write(repo, "calc.py", "def f():\n    return 1\n")
    r = sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py", ok=False)
    assert r.returncode == 2 and "pass" in r.stderr
    assert "freeze(" not in git(repo, "log", "--format=%s")


def test_freeze_refuses_red_on_an_import_error(repo):
    write(repo, "check_c.py", "from nowhere import f\nassert f() == 1\n")
    r = sh(repo, "freeze", "one", CHECK, "check_c.py", ok=False)
    assert r.returncode == 2 and "import" in r.stderr


def test_freeze_commits_stubs_sets_build_and_tags(repo):
    frozen(repo)
    files = git(repo, "show", "--name-only", "--format=", "HEAD").split()
    assert {"calc.py", "check_c.py", ".add/tasks/one.md", ".add/tasks/one.red", ".add/tasks/one.seal"} <= set(files)
    assert "status: build" in (repo / ".add/tasks/one.md").read_text()
    assert git(repo, "tag", "-l").split() == ["add/one/freeze"]
    assert "NotImplementedError" in (repo / ".add/tasks/one.red").read_text()
    assert "calc.py" not in (repo / ".add/tasks/one.seal").read_text().split()
    sh(repo, "check", "one")


def test_a_check_edited_outside_a_refreeze_breaks_the_seal(repo):
    frozen(repo)
    write(repo, "calc.py", "def f():\n    return 1\n")                       # building is free
    write(repo, "check_c.py", "from calc import f\nassert f() in (0, 1)\n")    # loosening is not
    git(repo, "commit", "-qam", "build(one): code")
    r = sh(repo, "check", "one", ok=False)
    assert r.returncode == 3 and "CHANGED check_c.py" in r.stdout


def test_build_and_evidence_do_not_break_the_seal(repo):
    frozen(repo)
    write(repo, "calc.py", "def f():\n    return 1\n")
    t = (repo / ".add/tasks/one.md").read_text().replace("## EVIDENCE\n", "## EVIDENCE\nverdict: PASS\n")
    write(repo, ".add/tasks/one.md", t)
    git(repo, "commit", "-qam", "build(one): code")
    sh(repo, "check", "one")


def test_a_stronger_refreeze_is_listed(repo):
    frozen(repo)
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\nassert f() is not None\n")
    sh(repo, "refreeze", "one", CHECK, "also not None", "check_c.py")
    assert "add/one/refreeze-1" in git(repo, "tag", "-l")
    out = sh(repo, "check", "one").stdout
    assert "REFREEZE add/one/refreeze-1: refreeze(one): also not None" in out
    assert "### refreeze" in (repo / ".add/tasks/one.red").read_text()


def test_a_loosening_refreeze_needs_a_human_name(repo):
    frozen(repo)
    write(repo, "check_c.py", "from calc import f\nf()\n")
    r = sh(repo, "refreeze", "one", CHECK, "drop the value check", "check_c.py", ok=False)
    assert r.returncode == 2 and "approved-by" in r.stderr
    assert "refreeze(" not in git(repo, "log", "--format=%s")
    sh(repo, "refreeze", "one", CHECK, "drop the value check", "check_c.py", "--approved-by", "Dana")
    out = sh(repo, "check", "one").stdout
    assert "Loosened: assertions 1 → 0" in out and "Approved-by: Dana" in out


def test_a_refreeze_whose_checks_pass_before_the_build_is_refused(repo):
    frozen(repo)
    write(repo, "check_c.py", "from calc import f\nassert callable(f)\n")
    r = sh(repo, "refreeze", "one", CHECK, "weaker", "check_c.py", "--approved-by", "Dana", ok=False)
    assert r.returncode == 2 and "pre-build" in r.stderr


def _verified(repo, verdict):
    frozen(repo)
    write(repo, "calc.py", "def f():\n    return 1\n")
    git(repo, "commit", "-qam", "build(one): code")
    t = (repo / ".add/tasks/one.md").read_text().replace("## EVIDENCE\n", f"## EVIDENCE\nverdict: {verdict}\nprobes: none — not floor\n")
    write(repo, ".add/tasks/one.md", t)
    sh(repo, "verify", "one", verdict)
    return (repo / ".add/tasks/one.md").read_text()


def test_pass_sets_done_and_risk_accepted_waits_for_review(repo):
    assert "status: done" in _verified(repo, "PASS")


def test_risk_accepted_needs_a_human_accept(repo):
    assert "status: review" in _verified(repo, "RISK-ACCEPTED")
    assert "ok one (review)" in sh(repo, "audit").stdout
    sh(repo, "accept", "one", "Dana")
    assert "status: done" in (repo / ".add/tasks/one.md").read_text()
    assert "ok one (done)" in sh(repo, "audit").stdout


def test_audit_flags_an_accept_the_agent_made(repo):
    _verified(repo, "RISK-ACCEPTED")
    t = (repo / ".add/tasks/one.md").read_text().replace("status: review", "status: done")
    write(repo, ".add/tasks/one.md", t)
    git(repo, "commit", "-qam", "accept(one): me\n\nCo-Authored-By: Claude <noreply@anthropic.com>")
    r = sh(repo, "audit", ok=False)
    assert "made by the agent" in r.stdout


def test_the_seal_survives_a_squash_merge(repo):
    _verified(repo, "PASS")
    base = git(repo, "rev-list", "--max-parents=0", "HEAD").strip()
    git(repo, "reset", "-q", "--soft", base)
    git(repo, "commit", "-qm", "one squashed commit")
    assert "freeze(" not in git(repo, "log", "--format=%s")
    sh(repo, "check", "one")


def test_audit_holds_high_risk_tasks_to_a_fresh_subagent_and_probes(repo):
    write(repo, ".add/tasks/one.md", TASK.replace("risks: []", "risks: [authorization]").replace(
        "## EVIDENCE", "## LOG\n- second reader (self): ok\n## EVIDENCE"))
    _verified(repo, "PASS")
    r = sh(repo, "audit", ok=False)
    assert "without a fresh subagent" in r.stdout and "refute probes" in r.stdout


def test_audit_accepts_an_annotated_fresh_second_reader(repo):
    write(repo, ".add/tasks/one.md", TASK.replace("risks: []", "risks: [authorization]").replace(
        "## EVIDENCE", "## LOG\n- second reader (fresh subagent, security lens, given only the request): ok\n## EVIDENCE"))
    frozen(repo)
    write(repo, "calc.py", "def f():\n    return 1\n")
    git(repo, "commit", "-qam", "build(one): code")
    t = (repo / ".add/tasks/one.md").read_text().replace("## EVIDENCE\n", "## EVIDENCE\nverdict: PASS\nprobes: p1 exit 0\n")
    write(repo, ".add/tasks/one.md", t)
    sh(repo, "verify", "one", "PASS")
    assert "ok one (done)" in sh(repo, "audit").stdout


@pytest.mark.parametrize("risk,log,ok", [
    ("authorization", "- second reader (self): ok\nrefuter (fresh subagent, security lens): 0 found", True),
    ("authorization", "- second reader (self): ok\nlens: build=self · refute=general-purpose (fresh subagent): 0", True),
    ("data loss", "- second reader (self): ok", False),
    ("authorization", "- second reader (self): ok\nrefuter (no fresh subagent was used)", False),
    ("authorization", "- second reader (self): ok, so a fresh subagent was skipped", False),
    ("data", "- second reader (self): ok", True),
])
def test_high_risk_needs_one_fresh_subagent_at_either_beat(repo, risk, log, ok):
    write(repo, ".add/tasks/one.md", TASK.replace("risks: []", f"risks: [{risk}]").replace(
        "## EVIDENCE", f"rollback: revert\n## LOG\n{log}\n## EVIDENCE"))
    frozen(repo)
    write(repo, "calc.py", "def f():\n    return 1\n")
    git(repo, "commit", "-qam", "build(one): code")
    t = (repo / ".add/tasks/one.md").read_text().replace("## EVIDENCE\n", "## EVIDENCE\nverdict: PASS\nprobes: p1 exit 0\n")
    write(repo, ".add/tasks/one.md", t)
    sh(repo, "verify", "one", "PASS")
    r = sh(repo, "audit", ok=ok)
    assert (r.returncode == 0) is ok, r.stdout


def test_a_plain_floor_task_may_reread_itself(repo):
    write(repo, ".add/PROJECT.md", "---\nfloor_paths: [calc.py]\n---\n")
    line = "## LOG\n- second reader (self): ok\n"
    write(repo, ".add/tasks/one.md", TASK.replace("## EVIDENCE", line + "## EVIDENCE"))
    _verified(repo, "PASS")
    assert "ok one (done)" in sh(repo, "audit").stdout
    write(repo, ".add/tasks/one.md", (repo / ".add/tasks/one.md").read_text().replace(line, ""))
    git(repo, "commit", "-qam", "log(one): line dropped")
    r = sh(repo, "audit", ok=False)
    assert "without a second reader" in r.stdout and "refute probes" not in r.stdout


@pytest.mark.parametrize("old,new,project", [
    ("risks: []", "risks: [authorization]", ""),
    ("risks: []", "risks: [data]", ""),
    ("gives: []", "gives: [S1 f() -> int]", ""),
    ("gives: []", "gives:\n  - S1 f() -> int", ""),
    ("risks: []", "risks: []", "---\nfloor_paths: [lib/*, calc*]  # core\n---\n"),
])
def test_freeze_refuses_a_floor_task_without_a_second_reader(repo, old, new, project):
    write(repo, ".add/PROJECT.md", project)
    task = TASK.replace(old, new)
    write(repo, ".add/tasks/one.md", task)
    r = sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py", ok=False)
    assert r.returncode == 2 and "second reader (self)" in r.stderr
    assert "freeze(" not in git(repo, "log", "--format=%s") and not (repo / ".add/tasks/one.red").exists()
    write(repo, ".add/tasks/one.md", task.replace("## EVIDENCE", "## LOG\n- second reader (self): ok\n## EVIDENCE"))
    frozen(repo)


def test_a_floor_path_matches_a_file_that_does_not_exist_yet(repo):
    write(repo, ".add/PROJECT.md", "---\nfloor_paths: [auth/*]\n---\n")
    write(repo, "auth/old.py", "")
    write(repo, ".add/tasks/one.md", TASK.replace("scope: [calc.py", "scope: [auth/new.py, calc.py"))
    assert sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py", ok=False).returncode == 2


def test_comments_on_risks_and_gives_do_not_make_a_floor_task(repo):
    write(repo, ".add/tasks/one.md", TASK.replace("risks: []", "risks: []  # no data, no auth").replace(
        "gives: []", "gives: []  # nothing"))
    frozen(repo)


def test_a_later_task_may_change_a_verified_tasks_checks(repo):
    _verified(repo, "PASS")
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\nassert f() + 1 == 2\n")
    git(repo, "commit", "-qam", "freeze(two): reuses calc")
    assert "seal intact" in sh(repo, "check", "one").stdout


def test_a_check_edited_after_a_hard_stop_still_breaks_the_seal(repo):
    _verified(repo, "HARD-STOP")
    write(repo, "check_c.py", "from calc import f\nassert True\n")
    git(repo, "commit", "-qam", "build(one): loosen")
    assert sh(repo, "check", "one", ok=False).returncode == 3


def test_a_bare_call_prints_usage_without_reading_the_script(repo):
    r = sh(repo, ok=False)
    assert r.returncode == 1 and "freeze" in r.stdout and "audit" in r.stdout and len(r.stdout.splitlines()) <= 14


def test_audit_skips_legacy_tasks(repo):
    write(repo, ".add/tasks/old.md", TASK.replace("status: direction", "status: done"))
    assert "LEGACY old" in sh(repo, "audit").stdout


def test_dropping_a_check_id_needs_a_human_name(repo):
    t = (repo / ".add/tasks/one.md").read_text().replace(
        "## EVIDENCE", "- C2 covers: M1 · acceptance · check_c.py · falsifier: f returns None\n## EVIDENCE")
    write(repo, ".add/tasks/one.md", t)
    frozen(repo)
    t = (repo / ".add/tasks/one.md").read_text()
    write(repo, ".add/tasks/one.md", "\n".join(l for l in t.splitlines() if not l.startswith("- C2")) + "\n")
    write(repo, "check_c.py", "from calc import f\nassert f() == 1  # C1\nassert f() == 1\n")
    r = sh(repo, "refreeze", "one", CHECK, "C2 duplicates C1", "check_c.py", ok=False)
    assert r.returncode == 2 and "checks removed: C2" in r.stderr


def test_freeze_sets_build_even_with_a_comment_on_status(repo):
    t = (repo / ".add/tasks/one.md").read_text().replace("status: direction", "status: direction   # → build at the seal")
    write(repo, ".add/tasks/one.md", t)
    frozen(repo)
    assert "status: build" in (repo / ".add/tasks/one.md").read_text()


def test_check_without_tags_still_honours_refreezes(repo):
    """CI that does not fetch tags falls back to commit subjects, refreezes included."""
    frozen(repo)
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\nassert f() is not None\n")
    sh(repo, "refreeze", "one", CHECK, "also not None", "check_c.py")
    for tag in git(repo, "tag", "-l").split():
        git(repo, "tag", "-d", tag)
    out = sh(repo, "check", "one").stdout
    assert "seal intact" in out and "refreeze(one): also not None" in out


def test_freeze_refuses_a_missing_file_before_touching_anything(repo):
    r = sh(repo, "freeze", "one", CHECK, "nope.py", ok=False)
    assert r.returncode == 1 and "nope.py not found" in r.stderr
    assert "status: direction" in (repo / ".add/tasks/one.md").read_text()
