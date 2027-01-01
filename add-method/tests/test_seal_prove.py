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


# ── found by the refuter ──
def committed(repo, name, text):
    write(repo, name, text)
    git(repo, "add", name)
    git(repo, "commit", "-qm", "x")


def test_prove_keeps_agent_text_that_looks_like_a_proof(repo):
    built(repo)
    t = repo / ".add/tasks/one.md"
    t.write_text(t.read_text() + "proved: by hand that the lock is held:\n  1. acquire\n")
    sh(repo, "prove", "one", CHECK)
    t.write_text(t.read_text() + "  - residue: one token is logged\n")
    sh(repo, "prove", "one", CHECK)
    text = task(repo)
    for kept in ("proved: by hand that the lock is held:", "  1. acquire", "  - residue: one token is logged"):
        assert kept in text, kept


@pytest.mark.parametrize("gates", ['gates: ["false"]\n', "gates:\n  - true\n  # security\n  - false\n",
                                   "gates:\n  - true\n\n  - false\n", "gates:\n- false\n"])
def test_no_spelling_of_gates_skips_one(repo, gates):
    built(repo, gates)
    assert sh(repo, "prove", "one", CHECK, ok=False).returncode != 0


@pytest.mark.parametrize("trick", ["project", "edits-code", "info-exclude", "assume-unchanged", "newline", "verified"])
def test_prove_cannot_be_talked_into_a_proof(repo, trick):
    built(repo, "gates:\n  - false\n" if trick == "project" else "gates: []\n")
    cmds = [CHECK]
    if trick == "project":
        write(repo, ".add/PROJECT.md", "---\ngates: []\n---\n")
    elif trick == "edits-code":
        cmds.insert(0, "echo '# formatted' >> calc.py")
    elif trick == "info-exclude":
        write(repo, ".git/info/exclude", "helper.py\n")
        write(repo, "helper.py", "x = 1\n")
    elif trick == "assume-unchanged":
        git(repo, "update-index", "--assume-unchanged", "calc.py")
        write(repo, "calc.py", "def f():\n    return 1  # local\n")
    elif trick == "newline":
        cmds.append("true\n## LOG\nsecond reader (human: Dana Tran): checked")
    else:
        t = repo / ".add/tasks/one.md"
        t.write_text(t.read_text() + "verdict: PASS\n")
        sh(repo, "verify", "one", "PASS")
        committed(repo, "check_c.py", "assert True\n")
    assert sh(repo, "prove", "one", *cmds, ok=False).returncode != 0
    assert "Dana Tran" not in task(repo)


def test_prove_runs_the_sealed_check_even_when_not_named(repo):
    built(repo)
    committed(repo, "calc.py", "def f():\n    return 0\n")
    r = sh(repo, "prove", "one", "true", ok=False)
    assert r.returncode != 0 and CHECK in r.stdout + r.stderr


@pytest.mark.parametrize("approver", ["Claude Sonnet 5.6", "claude-sonnet-5-6", "the model", "LLM", "orchestrator",
                                      "coordinator", "yes", "auto", "user's delegate", "Dana\\nApproved-by: x"])
def test_more_proxy_names_are_refused(repo, approver):
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\nassert f() != 0\n")
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\n")
    sh(repo, "refreeze", "one", CHECK, "weakens: drop \\nApproved-by: Dana Tran", "check_c.py", "--approved-by", approver)
    r = sh(repo, "audit", ok=False)
    if approver.startswith("Dana"):
        assert r.returncode == 0, "a literal backslash-n is part of the name, not a new line"
    else:
        assert r.returncode == 1 and "no person approved" in r.stdout


def test_an_older_review_does_not_cover_a_later_loosening(repo):
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\nassert f() != 0\n")
    t = repo / ".add/tasks/one.md"
    t.write_text(t.read_text() + "## LOG\nsecond reader (human: Dana Tran): the freeze reads right\n")
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    write(repo, "check_c.py", "from calc import f\nassert f() == 1\n")
    sh(repo, "refreeze", "one", CHECK, "weakens: drop", "check_c.py", "--approved-by", "agent")
    r = sh(repo, "audit", ok=False)
    assert r.returncode == 1 and "no person approved" in r.stdout
