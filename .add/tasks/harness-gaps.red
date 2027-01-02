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
### refreeze: keeps — the refuter broke directory seals and the review line (on the freeze's code) · 2027-01-01T11:05:05Z
F........FF...FFFFFFFFFFFFFFF.......F                                    [100%]
=================================== FAILURES ===================================
__________________ test_a_persons_review_satisfies_high_risk ___________________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_a_persons_review_satisfie0')

    def test_a_persons_review_satisfies_high_risk(repo):
        high_risk(repo, "second reader (self): nothing")
        finish(repo)
        r = sh(repo, "audit", ok=False)
>       assert r.returncode == 1 and "fresh subagent" in r.stdout and "(human: <name>)" in r.stdout
E       AssertionError: assert (1 == 1 and 'fresh subagent' in 'FAIL one: high-risk task without a fresh subagent as second reader or refuter\n' and '(human: <name>)' in 'FAIL one: high-risk task without a fresh subagent as second reader or refuter\n')
E        +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdout='FAIL one: high-risk task without a fresh subagent as second reader or refuter\n', stderr='').returncode
E        +  and   'FAIL one: high-risk task without a fresh subagent as second reader or refuter\n' = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdout='FAIL one: high-risk task without a fresh subagent as second reader or refuter\n', stderr='').stdout
E        +  and   'FAIL one: high-risk task without a fresh subagent as second reader or refuter\n' = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdout='FAIL one: high-risk task without a fresh subagent as second reader or refuter\n', stderr='').stdout

tests/test_seal_harness.py:24: AssertionError
_______________________ test_verify_reads_the_list_form ________________________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_verify_reads_the_list_for0')

    def test_verify_reads_the_list_form(repo):
>       finish(repo, "- verdict: PASS")

tests/test_seal_harness.py:38: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_seal_harness.py:17: in finish
    sh(repo, "verify", "one", "PASS")
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_verify_reads_the_list_for0')
ok = True, args = ('verify', 'one', 'PASS')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: seal: write ## EVIDENCE with 'verdict: PASS' first
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'verify', 'one', 'PASS'], returncode=1, stdout='', stderr="seal: write ## EVIDENCE with 'verdict: PASS' first\n").returncode

tests/test_seal_script.py:32: AssertionError
____________________ test_trailers_are_on_every_seal_commit ____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_trailers_are_on_every_sea0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x7f0adcaad940>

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
E        +  where False = all(<generator object test_trailers_are_on_every_seal_commit.<locals>.<genexpr> at 0x7f0adcb2d080>)

tests/test_seal_harness.py:52: AssertionError
________________ test_a_sealed_directory_is_watched[untracked] _________________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_a_sealed_directory_is_wat3')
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
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 5a11da8, last seal point 5a11da8)\n', stderr='').returncode

tests/test_seal_harness.py:79: AssertionError
_______ test_dropping_an_assertion_in_a_sealed_directory_needs_approval ________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_dropping_an_assertion_in_0')

    def test_dropping_an_assertion_in_a_sealed_directory_needs_approval(repo):
        sealed_dir(repo)
        write(repo, "proof/check.py", "from calc import f\nassert f() == 1\n")
        r = sh(repo, "refreeze", "one", "PYTHONPATH=. python3 proof/check.py", "keeps: tidy", "proof", ok=False)
>       assert r.returncode == 2 and "loosens" in r.stderr
E       assert (0 == 2)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'refreeze', 'one', 'PYTHONPAT...idy', 'proof'], returncode=0, stdout='refrozen one (1)\n', stderr="cp: -r not specified; omitting directory 'proof'\n").returncode

tests/test_seal_harness.py:86: AssertionError
_____________ test_audit_reaches_a_new_file_in_a_sealed_directory ______________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_audit_reaches_a_new_file_0')

    def test_audit_reaches_a_new_file_in_a_sealed_directory(repo):
        sealed_dir(repo)
        git(repo, "branch", "base")
        write(repo, "proof/lakefile.lean", "-- turns the kernel off\n")
        git(repo, "add", "proof/lakefile.lean")
        git(repo, "commit", "-qm", "sneak")
        r = sh(repo, "audit", "base", ok=False)
>       assert r.returncode == 1 and "FAIL one" in r.stdout
E       AssertionError: assert (0 == 1)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit', 'base'], returncode=0, stdout='', stderr='').returncode

tests/test_seal_harness.py:96: AssertionError
____________ test_any_spelling_of_the_directory_is_audited[./proof] ____________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_any_spelling_of_the_direc0')
spelling = './proof'

    @pytest.mark.parametrize("spelling", ["./proof", "proof//", "ABS"])
    def test_any_spelling_of_the_directory_is_audited(repo, spelling):
        write(repo, "proof/check.py", "assert False\n")
        sh(repo, "freeze", "one", "python3 proof/check.py", str(repo / "proof") if spelling == "ABS" else spelling)
        git(repo, "branch", "base")
        write(repo, "proof/added.py", "x = 1\n")
        git(repo, "add", "proof/added.py")
        git(repo, "commit", "-qm", "sneak")
        r = sh(repo, "audit", "base", ok=False)
>       assert r.returncode == 1 and "FAIL one" in r.stdout
E       AssertionError: assert (0 == 1)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit', 'base'], returncode=0, stdout='', stderr='').returncode

tests/test_seal_harness.py:109: AssertionError
____________ test_any_spelling_of_the_directory_is_audited[proof//] ____________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_any_spelling_of_the_direc1')
spelling = 'proof//'

    @pytest.mark.parametrize("spelling", ["./proof", "proof//", "ABS"])
    def test_any_spelling_of_the_directory_is_audited(repo, spelling):
        write(repo, "proof/check.py", "assert False\n")
        sh(repo, "freeze", "one", "python3 proof/check.py", str(repo / "proof") if spelling == "ABS" else spelling)
        git(repo, "branch", "base")
        write(repo, "proof/added.py", "x = 1\n")
        git(repo, "add", "proof/added.py")
        git(repo, "commit", "-qm", "sneak")
        r = sh(repo, "audit", "base", ok=False)
>       assert r.returncode == 1 and "FAIL one" in r.stdout
E       AssertionError: assert (0 == 1)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit', 'base'], returncode=0, stdout='', stderr='').returncode

tests/test_seal_harness.py:109: AssertionError
______________ test_any_spelling_of_the_directory_is_audited[ABS] ______________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_any_spelling_of_the_direc2')
spelling = 'ABS'

    @pytest.mark.parametrize("spelling", ["./proof", "proof//", "ABS"])
    def test_any_spelling_of_the_directory_is_audited(repo, spelling):
        write(repo, "proof/check.py", "assert False\n")
        sh(repo, "freeze", "one", "python3 proof/check.py", str(repo / "proof") if spelling == "ABS" else spelling)
        git(repo, "branch", "base")
        write(repo, "proof/added.py", "x = 1\n")
        git(repo, "add", "proof/added.py")
        git(repo, "commit", "-qm", "sneak")
        r = sh(repo, "audit", "base", ok=False)
>       assert r.returncode == 1 and "FAIL one" in r.stdout
E       AssertionError: assert (0 == 1)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit', 'base'], returncode=0, stdout='', stderr='').returncode

tests/test_seal_harness.py:109: AssertionError
________ test_ignore_rules_and_index_flags_hide_nothing[own-gitignore] _________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_ignore_rules_and_index_fl0')
hide = 'own-gitignore'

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
>       assert sh(repo, "check", "one", ok=False).returncode == 3
E       AssertionError: assert 0 == 3
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 16bf660, last seal point 16bf660)\n', stderr='').returncode
E        +    where CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 16bf660, last seal point 16bf660)\n', stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-23/test_ignore_rules_and_index_fl0'), 'check', 'one', ok=False)

tests/test_seal_harness.py:126: AssertionError
_________ test_ignore_rules_and_index_flags_hide_nothing[info-exclude] _________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_ignore_rules_and_index_fl1')
hide = 'info-exclude'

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
>       assert sh(repo, "check", "one", ok=False).returncode == 3
E       AssertionError: assert 0 == 3
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 8dd6f68, last seal point 8dd6f68)\n', stderr='').returncode
E        +    where CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 8dd6f68, last seal point 8dd6f68)\n', stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-23/test_ignore_rules_and_index_fl1'), 'check', 'one', ok=False)

tests/test_seal_harness.py:126: AssertionError
_______ test_ignore_rules_and_index_flags_hide_nothing[assume-unchanged] _______

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_ignore_rules_and_index_fl2')
hide = 'assume-unchanged'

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
>       assert sh(repo, "check", "one", ok=False).returncode == 3
E       AssertionError: assert 0 == 3
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 4b359d8, last seal point 4b359d8)\n', stderr='').returncode
E        +    where CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 4b359d8, last seal point 4b359d8)\n', stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-23/test_ignore_rules_and_index_fl2'), 'check', 'one', ok=False)

tests/test_seal_harness.py:126: AssertionError
___________ test_ignore_rules_and_index_flags_hide_nothing[symlink] ____________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_ignore_rules_and_index_fl3')
hide = 'symlink'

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
>       assert sh(repo, "check", "one", ok=False).returncode == 3
E       AssertionError: assert 0 == 3
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 626e339, last seal point 626e339)\n', stderr='').returncode
E        +    where CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'check', 'one'], returncode=0, stdout='seal intact: one (freeze 626e339, last seal point 626e339)\n', stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-23/test_ignore_rules_and_index_fl3'), 'check', 'one', ok=False)

tests/test_seal_harness.py:126: AssertionError
_______________________ test_a_symlink_cannot_be_sealed ________________________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_a_symlink_cannot_be_seale0')

    def test_a_symlink_cannot_be_sealed(repo):
        write(repo, "real/check.py", "assert False\n")
        (repo / "proof").symlink_to("real")
        r = sh(repo, "freeze", "one", "python3 proof/check.py", "proof", ok=False)
>       assert r.returncode != 0 and "symlink" in r.stderr
E       AssertionError: assert (0 != 0)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'freeze', 'one', 'python3 proof/check.py', 'proof'], returncode=0, stdout='sealed one at 366cec4\n', stderr='').returncode

tests/test_seal_harness.py:133: AssertionError
__ test_loosening_one_file_of_a_sealed_directory_needs_approval[a.py-rename] ___

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_loosening_one_file_of_a_s0')
name = 'a.py', change = 'rename'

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
>       assert r.returncode == 2 and "loosens" in r.stderr, r.stdout + r.stderr
E       AssertionError: refrozen one (1)
E         cp: -r not specified; omitting directory 'proof'
E         
E       assert (0 == 2)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'refreeze', 'one', 'cat proof...idy', 'proof'], returncode=0, stdout='refrozen one (1)\n', stderr="cp: -r not specified; omitting directory 'proof'\n").returncode

tests/test_seal_harness.py:155: AssertionError
____ test_loosening_one_file_of_a_sealed_directory_needs_approval[a.py-pad] ____

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_loosening_one_file_of_a_s1')
name = 'a.py', change = 'pad'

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
>       assert r.returncode == 2 and "loosens" in r.stderr, r.stdout + r.stderr
E       AssertionError: refrozen one (1)
E         cp: -r not specified; omitting directory 'proof'
E         
E       assert (0 == 2)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'refreeze', 'one', 'cat proof...idy', 'proof'], returncode=0, stdout='refrozen one (1)\n', stderr="cp: -r not specified; omitting directory 'proof'\n").returncode

tests/test_seal_harness.py:155: AssertionError
_ test_loosening_one_file_of_a_sealed_directory_needs_approval[v\xe9rif.py-drop] _

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_loosening_one_file_of_a_s2')
name = 'vérif.py', change = 'drop'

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
>       assert r.returncode == 2 and "loosens" in r.stderr, r.stdout + r.stderr
E       AssertionError: refrozen one (1)
E         cp: -r not specified; omitting directory 'proof'
E         
E       assert (0 == 2)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'refreeze', 'one', 'cat proof...idy', 'proof'], returncode=0, stdout='refrozen one (1)\n', stderr="cp: -r not specified; omitting directory 'proof'\n").returncode

tests/test_seal_harness.py:155: AssertionError
_ test_loosening_one_file_of_a_sealed_directory_needs_approval[my check.py-drop] _

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_loosening_one_file_of_a_s3')
name = 'my check.py', change = 'drop'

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
>       assert r.returncode == 2 and "loosens" in r.stderr, r.stdout + r.stderr
E       AssertionError: refrozen one (1)
E         cp: -r not specified; omitting directory 'proof'
E         
E       assert (0 == 2)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'refreeze', 'one', 'cat proof...idy', 'proof'], returncode=0, stdout='refrozen one (1)\n', stderr="cp: -r not specified; omitting directory 'proof'\n").returncode

tests/test_seal_harness.py:155: AssertionError
__________________ test_a_reviewer_named_claude_martin_counts __________________

repo = PosixPath('/tmp/pytest-of-root/pytest-23/test_a_reviewer_named_claude_m0')

    def test_a_reviewer_named_claude_martin_counts(repo):
        high_risk(repo, "second reader (self): nothing\n- second reader (human: Claude Martin): held")
        finish(repo)
>       assert sh(repo, "audit", ok=False).returncode == 0
E       AssertionError: assert 1 == 0
E        +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdout='FAIL one: high-risk task without a fresh subagent as second reader or refuter\n', stderr='').returncode
E        +    where CompletedProcess(args=['sh', '/tmp/tmp.hsVvX0VUZW/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdout='FAIL one: high-risk task without a fresh subagent as second reader or refuter\n', stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-23/test_a_reviewer_named_claude_m0'), 'audit', ok=False)

tests/test_seal_harness.py:180: AssertionError
=========================== short test summary info ============================
FAILED tests/test_seal_harness.py::test_a_persons_review_satisfies_high_risk
FAILED tests/test_seal_harness.py::test_verify_reads_the_list_form - Assertio...
FAILED tests/test_seal_harness.py::test_trailers_are_on_every_seal_commit - a...
FAILED tests/test_seal_harness.py::test_a_sealed_directory_is_watched[untracked]
FAILED tests/test_seal_harness.py::test_dropping_an_assertion_in_a_sealed_directory_needs_approval
FAILED tests/test_seal_harness.py::test_audit_reaches_a_new_file_in_a_sealed_directory
FAILED tests/test_seal_harness.py::test_any_spelling_of_the_directory_is_audited[./proof]
FAILED tests/test_seal_harness.py::test_any_spelling_of_the_directory_is_audited[proof//]
FAILED tests/test_seal_harness.py::test_any_spelling_of_the_directory_is_audited[ABS]
FAILED tests/test_seal_harness.py::test_ignore_rules_and_index_flags_hide_nothing[own-gitignore]
FAILED tests/test_seal_harness.py::test_ignore_rules_and_index_flags_hide_nothing[info-exclude]
FAILED tests/test_seal_harness.py::test_ignore_rules_and_index_flags_hide_nothing[assume-unchanged]
FAILED tests/test_seal_harness.py::test_ignore_rules_and_index_flags_hide_nothing[symlink]
FAILED tests/test_seal_harness.py::test_a_symlink_cannot_be_sealed - Assertio...
FAILED tests/test_seal_harness.py::test_loosening_one_file_of_a_sealed_directory_needs_approval[a.py-rename]
FAILED tests/test_seal_harness.py::test_loosening_one_file_of_a_sealed_directory_needs_approval[a.py-pad]
FAILED tests/test_seal_harness.py::test_loosening_one_file_of_a_sealed_directory_needs_approval[v\xe9rif.py-drop]
FAILED tests/test_seal_harness.py::test_loosening_one_file_of_a_sealed_directory_needs_approval[my check.py-drop]
FAILED tests/test_seal_harness.py::test_a_reviewer_named_claude_martin_counts
19 failed, 18 passed in 57.45s
### exit 1
