"""seal.sh prove, and who may approve a loosening (.add/tasks/optimize-loop.md)."""
import pytest

from test_seal_script import CHECK, SEAL, git, repo, sh, write  # noqa: F401  (repo is a fixture)


def built(repo, gates="gates: []\n"):
    write(repo, ".add/PROJECT.md", f"---\n{gates}---\n")
    git(repo, "add", ".add/PROJECT.md")
    git(repo, "commit", "-qm", "project")
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    write(repo, "calc.py", "def f():\n    return 1\n")
    git(repo, "commit", "-qam", "build")
    return repo


def task(repo):
    return (repo / ".add/tasks/one.md").read_text()


def test_prove_records_seal_commands_and_gates(repo):
    built(repo, 'gates:\n  - echo scanned-secrets\n  - "echo audited-deps"\n')
    r = sh(repo, "prove", "one", CHECK, "echo suite: 7 passed")
    head = git(repo, "rev-parse", "--short", "HEAD").strip()
    body = task(repo).split("## EVIDENCE", 1)[1]
    for want in (f"proved: {head}", "seal: intact", f"`{CHECK}` → exit 0", "7 passed",
                 "gate `echo scanned-secrets` → exit 0", "gate `echo audited-deps` → exit 0"):
        assert want in body, (want, body)
    assert "7 passed" in r.stdout


@pytest.mark.parametrize("fault", ["command", "gate", "seal", "dirty"])
def test_prove_refuses_to_overstate(repo, fault):
    built(repo, "gates:\n  - test ! -e gate-trips\n")
    sh(repo, "prove", "one", CHECK)
    assert "proved:" in task(repo)
    git(repo, "commit", "-qam", "evidence")
    cmds = [CHECK]
    if fault == "command":
        cmds.append("false")
    elif fault == "gate":
        write(repo, "gate-trips", "x\n")
        git(repo, "add", "gate-trips")
        git(repo, "commit", "-qm", "trip")
    elif fault == "seal":
        write(repo, "check_c.py", "assert True\n")
        git(repo, "commit", "-qam", "weaken")
    else:
        write(repo, "calc.py", "def f():\n    return 1  # uncommitted\n")
    r = sh(repo, "prove", "one", *cmds, ok=False)
    assert r.returncode != 0, r.stdout
    assert "proved:" not in task(repo), "a failed run must not leave a passing block behind"


def test_proving_again_replaces_the_block(repo):
    built(repo)
    t = repo / ".add/tasks/one.md"
    t.write_text(t.read_text() + "trust: sampled\nverdict: PASS\n\n## LOG\nsecond reader (self): ok\n")
    git(repo, "commit", "-qam", "evidence")
    sh(repo, "prove", "one", CHECK)
    sh(repo, "prove", "one", CHECK)
    text = task(repo)
    assert text.count("proved:") == 1
    assert "trust: sampled\nverdict: PASS" in text and "## LOG\nsecond reader (self): ok" in text
    assert text.index("proved:") < text.index("## LOG")
    sh(repo, "verify", "one", "PASS")


@pytest.mark.parametrize("approver,signed,ok", [
    ("proxy", False, False), ("the human's proxy", False, False), ("agent", False, False),
    ("Claude", False, False), ("Dana Tran", False, True), ("proxy", True, True),
])
def test_a_self_approved_loosening_fails_audit(repo, approver, signed, ok):
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\nassert f() != 0\n")
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\n")
    sh(repo, "refreeze", "one", CHECK, "weakens: drop", "check_c.py", "--approved-by", approver)
    if signed:
        t = repo / ".add/tasks/one.md"
        t.write_text(t.read_text() + "## LOG\nsecond reader (human: Dana Tran): agreed to the drop\n")
        git(repo, "commit", "-qam", "review")
    r = sh(repo, "audit", ok=False)
    assert (r.returncode == 0) is ok, r.stdout
    if not ok:
        assert "no person approved" in r.stdout


def test_the_skill_asks_for_the_cheaper_steps():
    skill = " ".join((SEAL.parents[1] / "SKILL.md").read_text(encoding="utf-8").split())
    for phrase in ("$S prove <slug>", "one line each", "One request is one task", "add the probe as an ordinary test"):
        assert phrase in skill, phrase
