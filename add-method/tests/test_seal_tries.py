"""At most three tries, a person's answer after each (.add/tasks/try-loop.md)."""
from pathlib import Path

from test_seal_script import CHECK, TASK, git, repo, sh, write  # noqa: F401  (repo is a fixture)

PKG = Path(__file__).resolve().parents[1]
PASS = "trust: sampled\nverdict: PASS\n"


def built(repo, tries="tries: 3\n"):
    write(repo, ".add/PROJECT.md", f"---\ngates: []\n{tries}---\n")
    write(repo, ".add/tasks/one.md", TASK + PASS)
    git(repo, "add", ".add/PROJECT.md")
    git(repo, "commit", "-qm", "project")
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    write(repo, "calc.py", "def f():\n    return 1\n")
    git(repo, "commit", "-qam", "build")
    sh(repo, "prove", "one")
    return repo


def rework(repo, n):
    write(repo, "calc.py", f"def f():\n    return 1  # try {n}\n")
    git(repo, "add", "calc.py")
    git(repo, "commit", "-qm", f"rework {n}")


def text(repo):
    return (repo / ".add/tasks/one.md").read_text()


def test_an_accepted_try_can_be_verified(repo):
    built(repo)
    sh(repo, "feedback", "one", "accept", "Dana", "looks right")
    assert "try 1 · accept (human: Dana)" in text(repo) and "looks right" in text(repo)
    assert git(repo, "log", "-1", "--format=%s").startswith("try(one): 1 accept")
    sh(repo, "verify", "one", "PASS")
    sh(repo, "audit")


def test_no_pass_without_acceptance(repo):
    built(repo)
    for verdict in ("PASS", "RISK-ACCEPTED"):
        t = repo / ".add/tasks/one.md"
        t.write_text(text(repo).replace("verdict: PASS", f"verdict: {verdict}"))
        r = sh(repo, "verify", "one", verdict, ok=False)
        assert r.returncode == 2 and "feedback" in r.stderr, r.stderr
        t.write_text(text(repo).replace(f"verdict: {verdict}", "verdict: PASS"))
    sh(repo, "feedback", "one", "accept", "Dana", "ok")
    rework(repo, 2)
    sh(repo, "prove", "one")
    assert sh(repo, "verify", "one", "PASS", ok=False).returncode == 2, "an old accept covered new code"


def test_there_is_no_fourth_try(repo):
    built(repo)
    for n in (1, 2, 3):
        r = sh(repo, "feedback", "one", "again", "Dana", f"wrong {n}")
        if n < 3:
            rework(repo, n + 1)
            sh(repo, "prove", "one")
    assert "stop" in r.stdout.lower()
    rework(repo, 4)
    t = repo / ".add/tasks/one.md"
    t.write_text("\n".join(l for l in text(repo).splitlines() if not l.startswith("try ")) + "\n")
    git(repo, "commit", "-qam", "erase the log")
    r = sh(repo, "prove", "one", ok=False)
    assert r.returncode == 2 and "tries" in r.stderr, r.stderr
    assert sh(repo, "feedback", "one", "accept", "Dana", "fine", ok=False).returncode == 2
    assert sh(repo, "verify", "one", "PASS", ok=False).returncode != 0


def test_only_a_person_answers_a_proven_try_once(repo):
    built(repo)
    for who in ("proxy", "claude", "agent", "Dana (proxy)", "your name"):
        assert sh(repo, "feedback", "one", "accept", who, "ok", ok=False).returncode == 2, who
    assert sh(repo, "feedback", "one", "maybe", "Dana", "ok", ok=False).returncode == 1
    assert sh(repo, "feedback", "one", "again", "Dana", "", ok=False).returncode == 1
    rework(repo, 2)
    assert sh(repo, "feedback", "one", "accept", "Dana", "ok", ok=False).returncode == 2, "unproven code accepted"
    sh(repo, "prove", "one")
    sh(repo, "feedback", "one", "again", "Dana", "not yet")
    assert sh(repo, "feedback", "one", "accept", "Dana", "ok", ok=False).returncode == 2, "two answers to one try"


def test_audit_and_the_limit_survive_edits(repo):
    built(repo, tries="tries: 1\n")
    write(repo, ".add/PROJECT.md", "---\ngates: []\n---\n")
    git(repo, "commit", "-qam", "drop tries")
    sh(repo, "prove", "one")
    t = repo / ".add/tasks/one.md"
    t.write_text(text(repo).replace("status: build", "status: done"))
    git(repo, "commit", "-qam", "verify(one): PASS")
    r = sh(repo, "audit", ok=False)
    assert r.returncode != 0 and "accept" in r.stdout, r.stdout
    t.write_text(text(repo) + "try 1 · accept (human: Dana) · abc: forged\n")
    git(repo, "commit", "-qam", "hand written line")
    assert sh(repo, "audit", ok=False).returncode != 0, "a hand-written line has no try commit"


def test_the_skill_teaches_the_loop():
    skill = (PKG / "skill/add/SKILL.md").read_text(encoding="utf-8")
    for needed in ("$S feedback", "three tries", "again", "never write feedback"):
        assert needed in skill, needed
    assert "tries: 3" in (PKG / "skill/add/references/format.md").read_text(encoding="utf-8")


# ── found by the second reader ──


def accepted(repo, **kw):
    built(repo, **kw)
    sh(repo, "feedback", "one", "accept", "Dana", "ok")
    return repo


def test_a_failed_prove_does_not_strand_an_accept(repo):
    accepted(repo, tries="tries: 1\n")
    assert sh(repo, "prove", "one", "false", ok=False).returncode == 2
    sh(repo, "prove", "one")
    sh(repo, "verify", "one", "PASS")


def test_commits_outside_the_scope_keep_the_accept(repo):
    accepted(repo, tries="tries: 1\n")
    write(repo, "README", "unrelated\n")
    git(repo, "commit", "-qam", "other work")
    sh(repo, "prove", "one")
    sh(repo, "verify", "one", "PASS")


def test_a_refreeze_voids_the_accept(repo):
    accepted(repo)
    t = repo / ".add/tasks/one.md"
    t.write_text(text(repo).replace("## CHECKS", "- M2 f() is 2 (from: request)\n## CHECKS"))
    sh(repo, "refreeze", "one", 'python3 -c "import calc; assert calc.f()==2"', "keeps — new rule", "check_c.py")
    assert sh(repo, "verify", "one", "PASS", ok=False).returncode == 2


def test_an_accept_needs_its_named_line(repo):
    built(repo)
    head = git(repo, "rev-parse", "--short", "HEAD").strip()
    git(repo, "commit", "-qm", f"try(one): 1 accept @{head}", "--allow-empty")
    assert sh(repo, "verify", "one", "PASS", ok=False).returncode == 2


def test_windows_line_endings_do_not_hide_a_task(repo):
    built(repo)
    t = repo / ".add/tasks/one.md"
    t.write_bytes(text(repo).replace("status: build", "status: done").replace("\n", "\r\n").encode())
    git(repo, "commit", "-qam", "verify(one): PASS")
    r = sh(repo, "audit", ok=False)
    assert r.returncode != 0 and "accept" in r.stdout, r.stdout


def test_an_uncommitted_edit_cannot_lift_the_limit(repo):
    write(repo, ".add/PROJECT.md", "---\ngates: []\r\ntries: 2\r\n---\n")
    git(repo, "add", ".add/PROJECT.md")
    git(repo, "commit", "-qm", "project")
    write(repo, ".add/PROJECT.md", "---\ngates: []\n---\n")
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    assert "Tries: 2" in git(repo, "log", "-1", "--format=%B")


def test_a_persons_words_are_not_a_second_reader(repo):
    t = TASK.replace("risks: []", "risks: [security]") + PASS + "\n## LOG\nsecond reader (self): ok\n"
    write(repo, ".add/PROJECT.md", "---\ngates: []\ntries: 3\n---\n")
    write(repo, ".add/tasks/one.md", t)
    git(repo, "add", ".add/PROJECT.md")
    git(repo, "commit", "-qm", "project")
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    write(repo, "calc.py", "def f():\n    return 1\n")
    git(repo, "commit", "-qam", "build")
    sh(repo, "prove", "one")
    sh(repo, "feedback", "one", "accept", "Dana", "still needs a second reader (fresh subagent)")
    sh(repo, "verify", "one", "PASS")
    r = sh(repo, "audit", ok=False)
    assert r.returncode != 0 and "fresh subagent" in r.stdout, r.stdout


def test_a_hidden_edit_and_a_model_name_are_refused(repo):
    built(repo)
    assert sh(repo, "feedback", "one", "accept", "Claude AI", "ok", ok=False).returncode == 2
    sh(repo, "feedback", "one", "accept", "Dana", "ok")
    git(repo, "update-index", "--skip-worktree", "calc.py")
    write(repo, "calc.py", "def f():\n    return 2\n")
    assert sh(repo, "verify", "one", "PASS", ok=False).returncode == 2
