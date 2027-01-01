### freeze · 2027-01-01T10:55:18Z
F........FF...FFF                                                        [100%]
=================================== FAILURES ===================================
__________________ test_a_persons_review_satisfies_high_risk ___________________

repo = PosixPath('/tmp/pytest-of-root/pytest-20/test_a_persons_review_satisfie0')

    def test_a_persons_review_satisfies_high_risk(repo):
        high_risk(repo, "second reader (self): nothing")
        finish(repo)
        r = sh(repo, "audit", ok=False)
>       assert r.returncode == 1 and "fresh subagent" in r.stdout and "(human: <name>)" in r.stdout
E       AssertionError: assert (1 == 1 and 'fresh subagent' in 'FAIL one: high-risk task without a fresh subagent as second reader or refuter\n' and '(human: <name>)' in 'FAIL one: high-risk task without a fresh subagent as second reader or refuter\n')
E        +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdout='FAIL one: high-risk task without a fresh subagent as second reader or refuter\n', stderr='').returncode
E        +  and   'FAIL one: high-risk task without a fresh subagent as second reader or refuter\n' = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdout='FAIL one: high-risk task without a fresh subagent as second reader or refuter\n', stderr='').stdout
E        +  and   'FAIL one: high-risk task without a fresh subagent as second reader or refuter\n' = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdout='FAIL one: high-risk task without a fresh subagent as second reader or refuter\n', stderr='').stdout

tests/test_seal_harness.py:24: AssertionError
_______________________ test_verify_reads_the_list_form ________________________

repo = PosixPath('/tmp/pytest-of-root/pytest-20/test_verify_reads_the_list_for0')

    def test_verify_reads_the_list_form(repo):
>       finish(repo, "- verdict: PASS")

tests/test_seal_harness.py:38: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_seal_harness.py:17: in finish
    sh(repo, "verify", "one", "PASS")
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-20/test_verify_reads_the_list_for0')
ok = True, args = ('verify', 'one', 'PASS')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: seal: write ## EVIDENCE with 'verdict: PASS' first
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'verify', 'one', 'PASS'], returncode=1, stdout='', stderr="seal: write ## EVIDENCE with 'verdict: PASS' first\n").returncode

tests/test_seal_script.py:32: AssertionError
____________________ test_trailers_are_on_every_seal_commit ____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-20/test_trailers_are_on_every_sea0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7f5a5e081810>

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
>       assert all(b.endswith("Co-Authored-By: Bot <b@example.invalid>\nSession: s1") for b in sealed)
E       assert False
E        +  where False = all(<generator object test_trailers_are_on_every_seal_commit.<locals>.<genexpr> at 0x7f5a5dedd2f0>)

tests/test_seal_harness.py:52: AssertionError
________________ test_a_sealed_directory_is_watched[untracked] _________________

repo = PosixPath('/tmp/pytest-of-root/pytest-20/test_a_sealed_directory_is_wat3')
change = 'untracked'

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
>       assert r.returncode == 3 and "proof" in r.stdout
E       AssertionError: assert (0 == 3)
E        +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze db63c42, last seal point db63c42)\n', stderr='').returncode

tests/test_seal_harness.py:79: AssertionError
_______ test_dropping_an_assertion_in_a_sealed_directory_needs_approval ________

repo = PosixPath('/tmp/pytest-of-root/pytest-20/test_dropping_an_assertion_in_0')

    def test_dropping_an_assertion_in_a_sealed_directory_needs_approval(repo):
        sealed_dir(repo)
        write(repo, "proof/check.py", "from calc import f\nassert f() == 1\n")
        r = sh(repo, "refreeze", "one", "PYTHONPATH=. python3 proof/check.py", "keeps: tidy", "proof", ok=False)
>       assert r.returncode == 2 and "loosens" in r.stderr
E       assert (0 == 2)
E        +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'refreeze', 'one', 'PYTHONPATH=. p...idy', 'proof'], returncode=0, stdout='refrozen one (1)\n', stderr="cp: -r not specified; omitting directory 'proof'\n").returncode

tests/test_seal_harness.py:86: AssertionError
_____________ test_audit_reaches_a_new_file_in_a_sealed_directory ______________

repo = PosixPath('/tmp/pytest-of-root/pytest-20/test_audit_reaches_a_new_file_0')

    def test_audit_reaches_a_new_file_in_a_sealed_directory(repo):
        sealed_dir(repo)
        git(repo, "branch", "base")
        write(repo, "proof/lakefile.lean", "-- turns the kernel off\n")
        git(repo, "add", "proof/lakefile.lean")
        git(repo, "commit", "-qm", "sneak")
        r = sh(repo, "audit", "base", ok=False)
>       assert r.returncode == 1 and "FAIL one" in r.stdout
E       AssertionError: assert (0 == 1)
E        +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit', 'base'], returncode=0, stdout='', stderr='').returncode

tests/test_seal_harness.py:96: AssertionError
=========================== short test summary info ============================
FAILED tests/test_seal_harness.py::test_a_persons_review_satisfies_high_risk
FAILED tests/test_seal_harness.py::test_verify_reads_the_list_form - Assertio...
FAILED tests/test_seal_harness.py::test_trailers_are_on_every_seal_commit - a...
FAILED tests/test_seal_harness.py::test_a_sealed_directory_is_watched[untracked]
FAILED tests/test_seal_harness.py::test_dropping_an_assertion_in_a_sealed_directory_needs_approval
FAILED tests/test_seal_harness.py::test_audit_reaches_a_new_file_in_a_sealed_directory
6 failed, 11 passed in 33.82s
### exit 1
