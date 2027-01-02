"""seal.sh under a real agent harness: the gaps the 2027-01-01 pilot showed."""
import pytest

from test_seal_script import CHECK, TASK, git, repo, sh, write  # noqa: F401  (repo is a fixture)


def high_risk(repo, log):
    write(repo, ".add/tasks/one.md", TASK.replace("risks: []", "risks: [security]") + f"## LOG\n{log}\n")


def finish(repo, verdict_line="verdict: PASS"):
    sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
    write(repo, "calc.py", "def f():\n    return 1\n")
    git(repo, "commit", "-qam", "build")
    t = repo / ".add/tasks/one.md"
    t.write_text(t.read_text().replace("## EVIDENCE\n", f"## EVIDENCE\nprobes: 1 passed\n{verdict_line}\n"))
    sh(repo, "verify", "one", "PASS")


def test_a_persons_review_satisfies_high_risk(repo):
    high_risk(repo, "second reader (self): nothing")
    finish(repo)
    r = sh(repo, "audit", ok=False)
    assert r.returncode == 1 and "fresh subagent" in r.stdout and "(human: <name>)" in r.stdout
    t = repo / ".add/tasks/one.md"
    t.write_text(t.read_text() + "refuter (human: Dana Tran): tried a second caller, held\n")
    assert sh(repo, "audit", ok=False).returncode == 0


@pytest.mark.parametrize("name", ["<name>", "proxy", "the human's proxy", "agent", "self", "none", "Claude", ""])
def test_a_proxy_is_not_a_person(repo, name):
    high_risk(repo, f"second reader (self): nothing\nsecond reader (human: {name}): looked")
    finish(repo)
    assert sh(repo, "audit", ok=False).returncode == 1


def test_verify_reads_the_list_form(repo):
    finish(repo, "- verdict: PASS")


def test_trailers_are_on_every_seal_commit(repo, monkeypatch):
    monkeypatch.setenv("SEAL_TRAILERS", "Co-Authored-By: Bot <b@example.invalid>\nSession: s1")
    finish(repo)
    write(repo, ".add/tasks/two.md", TASK)
    write(repo, "check_2.py", "assert False\n")
    sh(repo, "freeze", "two", "python3 check_2.py", "check_2.py")
    write(repo, "check_2.py", "assert False\nassert False\n")
    sh(repo, "refreeze", "two", "python3 check_2.py", "keeps: one more", "check_2.py")
    bodies = [b for b in git(repo, "log", "--format=%B%x00").split("\0") if b.strip()]
    sealed = [b.strip() for b in bodies if b.strip().startswith(("freeze(", "refreeze(", "verify("))]
    assert len(sealed) == 4
    assert all(b.endswith("Co-Authored-By: Bot <b@example.invalid>\nSession: s1") for b in sealed)


def sealed_dir(repo):
    write(repo, ".gitignore", "proof/.lake/\n")
    write(repo, "proof/Spec.lean", "theorem a : True := trivial\n")
    write(repo, "proof/check.py", "from calc import f\nassert f() == 1\nassert f() != 0\n")
    write(repo, "calc.py", "def f():\n    raise NotImplementedError\n")
    sh(repo, "freeze", "one", "PYTHONPATH=. python3 proof/check.py", "proof", "--", "calc.py", ".gitignore")
    return repo


@pytest.mark.parametrize("change", ["modified", "deleted", "committed", "untracked"])
def test_a_sealed_directory_is_watched(repo, change):
    sealed_dir(repo)
    write(repo, "proof/.lake/out.olean", "build output\n")
    sh(repo, "check", "one")
    if change == "modified":
        write(repo, "proof/Spec.lean", "axiom a : True\n")
    elif change == "deleted":
        (repo / "proof/Spec.lean").unlink()
    else:
        write(repo, "proof/lakefile.lean", "-- turns the kernel off\n")
        if change == "committed":
            git(repo, "add", "proof/lakefile.lean")
            git(repo, "commit", "-qm", "sneak")
    r = sh(repo, "check", "one", ok=False)
    assert r.returncode == 3 and "proof" in r.stdout


def test_dropping_an_assertion_in_a_sealed_directory_needs_approval(repo):
    sealed_dir(repo)
    write(repo, "proof/check.py", "from calc import f\nassert f() == 1\n")
    r = sh(repo, "refreeze", "one", "PYTHONPATH=. python3 proof/check.py", "keeps: tidy", "proof", ok=False)
    assert r.returncode == 2 and "loosens" in r.stderr


def test_audit_reaches_a_new_file_in_a_sealed_directory(repo):
    sealed_dir(repo)
    git(repo, "branch", "base")
    write(repo, "proof/lakefile.lean", "-- turns the kernel off\n")
    git(repo, "add", "proof/lakefile.lean")
    git(repo, "commit", "-qm", "sneak")
    r = sh(repo, "audit", "base", ok=False)
    assert r.returncode == 1 and "FAIL one" in r.stdout


# ── found by the refuter ──
@pytest.mark.parametrize("spelling", ["./proof", "proof//", "ABS"])
def test_any_spelling_of_the_directory_is_audited(repo, spelling):
    write(repo, "proof/check.py", "assert False\n")
    sh(repo, "freeze", "one", "python3 proof/check.py", str(repo / "proof") if spelling == "ABS" else spelling)
    git(repo, "branch", "base")
    write(repo, "proof/added.py", "x = 1\n")
    git(repo, "add", "proof/added.py")
    git(repo, "commit", "-qm", "sneak")
    r = sh(repo, "audit", "base", ok=False)
    assert r.returncode == 1 and "FAIL one" in r.stdout


@pytest.mark.parametrize("hide", ["own-gitignore", "info-exclude", "assume-unchanged", "symlink"])
def test_ignore_rules_and_index_flags_hide_nothing(repo, hide):
    sealed_dir(repo)
    if hide == "own-gitignore":
        write(repo, "proof/.gitignore", ".gitignore\ncalc.py\n")
        write(repo, "proof/calc.py", "def f():\n    return 1\n")
    elif hide == "info-exclude":
        write(repo, ".git/info/exclude", "proof/calc.py\n")
        write(repo, "proof/calc.py", "def f():\n    return 1\n")
    elif hide == "assume-unchanged":
        git(repo, "update-index", "--assume-unchanged", "proof/check.py")
        write(repo, "proof/check.py", "pass\n")
    else:
        (repo / "proof/extra.py").symlink_to("../calc.py")
    assert sh(repo, "check", "one", ok=False).returncode == 3


def test_a_symlink_cannot_be_sealed(repo):
    write(repo, "real/check.py", "assert False\n")
    (repo / "proof").symlink_to("real")
    r = sh(repo, "freeze", "one", "python3 proof/check.py", "proof", ok=False)
    assert r.returncode != 0 and "symlink" in r.stderr


def two_checks(repo, first, second="assert False\n"):
    write(repo, f"proof/{first}", "assert False\nassert False\n")
    write(repo, "proof/z.py", second)
    chk = "cat proof/*.py >/dev/null; python3 proof/z.py"
    sh(repo, "freeze", "one", chk, "proof")
    return chk


@pytest.mark.parametrize("name,change", [("a.py", "rename"), ("a.py", "pad"), ("vérif.py", "drop"), ("my check.py", "drop")])
def test_loosening_one_file_of_a_sealed_directory_needs_approval(repo, name, change):
    chk = two_checks(repo, name)
    f = repo / "proof" / name
    if change == "rename":
        f.rename(repo / "proof/disabled.txt")
    else:
        f.write_text("assert False\n")
        if change == "pad":
            write(repo, "proof/notes.txt", "assert True\n")
    r = sh(repo, "refreeze", "one", chk, "keeps: tidy", "proof", ok=False)
    assert r.returncode == 2 and "loosens" in r.stderr, r.stdout + r.stderr


def test_a_non_ascii_check_file_still_counts(repo):
    write(repo, "test_é.py", "assert False\nassert False\n")
    sh(repo, "freeze", "one", "python3 test_é.py", "test_é.py")
    write(repo, "test_é.py", "assert False\n")
    r = sh(repo, "refreeze", "one", "python3 test_é.py", "keeps: tidy", "test_é.py", ok=False)
    assert r.returncode == 2 and "loosens" in r.stderr


@pytest.mark.parametrize("line", [
    "second reader (human: TBD): looked", "second reader (human: the user): looked",
    "no second reader (human: Dana) was available", "TODO: ask for second reader (human: Dana Tran)",
    "second reader (human: Dana Tran)", "second reader (human: reviewer): looked",
])
def test_an_unsigned_or_unfinished_review_line_does_not_count(repo, line):
    high_risk(repo, f"second reader (self): nothing\n{line}")
    finish(repo)
    assert sh(repo, "audit", ok=False).returncode == 1


def test_a_reviewer_named_claude_martin_counts(repo):
    high_risk(repo, "second reader (self): nothing\n- second reader (human: Claude Martin): held")
    finish(repo)
    assert sh(repo, "audit", ok=False).returncode == 0
