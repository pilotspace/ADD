"""Two faults the 2027-01-01 rerun hit (.add/tasks/pilot-seal-bugs.md)."""
from test_seal_script import CHECK, git, repo, sh, write  # noqa: F401  (repo is a fixture)


def test_a_sealed_directory_survives_build_caches(repo):
    write(repo, "proof/check.py", "from calc import f\nassert f() == 1\n")
    write(repo, "proof/__pycache__/check.cpython-312.pyc", "cache\n")
    sh(repo, "freeze", "one", "PYTHONPATH=. python3 proof/check.py", "proof", "--", "calc.py")
    assert "pycache" not in git(repo, "ls-files")
    write(repo, "proof/__pycache__/check.cpython-312.pyc", "newer cache\n")
    sh(repo, "check", "one")


def test_a_refused_proof_blocks_a_pass(repo):
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    git(repo, "commit", "-qm", "empty", "--allow-empty")
    t = repo / ".add/tasks/one.md"
    t.write_text(t.read_text() + "verdict: PASS\n")
    assert sh(repo, "prove", "one", ok=False).returncode != 0
    for verdict in ("PASS", "RISK-ACCEPTED"):
        t.write_text(t.read_text().replace("verdict: PASS", f"verdict: {verdict}"))
        r = sh(repo, "verify", "one", verdict, ok=False)
        assert r.returncode == 2 and "prove" in r.stderr, r.stderr
    write(repo, "calc.py", "def f():\n    return 1\n")
    git(repo, "add", "calc.py")
    git(repo, "commit", "-qm", "build")
    sh(repo, "prove", "one")
    assert "prove refused" not in t.read_text()
    t.write_text(t.read_text().replace("verdict: RISK-ACCEPTED", "verdict: PASS"))
    sh(repo, "verify", "one", "PASS")
