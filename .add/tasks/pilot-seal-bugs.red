### freeze · 2027-01-01T12:08:27Z
cmd: cd add-method && python3 -m pytest -q tests/test_seal_pilot_bugs.py
FF                                                                       [100%]
=================================== FAILURES ===================================
________________ test_a_sealed_directory_survives_build_caches _________________

repo = PosixPath('/tmp/pytest-of-root/pytest-38/test_a_sealed_directory_surviv0')

    def test_a_sealed_directory_survives_build_caches(repo):
        write(repo, "proof/check.py", "from calc import f\nassert f() == 1\n")
        write(repo, "proof/__pycache__/check.cpython-312.pyc", "cache\n")
        sh(repo, "freeze", "one", "PYTHONPATH=. python3 proof/check.py", "proof", "--", "calc.py")
>       assert "pycache" not in git(repo, "ls-files")
E       AssertionError: assert 'pycache' not in '.add/tasks/...f/check.py\n'
E         
E         'pycache' is contained here:
E           y
E           proof/__pycache__/check.cpython-312.pyc
E         ?         +++++++
E           proof/check.py

tests/test_seal_pilot_bugs.py:9: AssertionError
______________________ test_a_refused_proof_blocks_a_pass ______________________

repo = PosixPath('/tmp/pytest-of-root/pytest-38/test_a_refused_proof_blocks_a_0')

    def test_a_refused_proof_blocks_a_pass(repo):
        sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
        git(repo, "commit", "-qm", "empty", "--allow-empty")
        t = repo / ".add/tasks/one.md"
        t.write_text(t.read_text() + "verdict: PASS\n")
        assert sh(repo, "prove", "one", ok=False).returncode != 0
        for verdict in ("PASS", "RISK-ACCEPTED"):
            t.write_text(t.read_text().replace("verdict: PASS", f"verdict: {verdict}"))
            r = sh(repo, "verify", "one", verdict, ok=False)
>           assert r.returncode == 2 and "prove" in r.stderr, r.stderr
E           AssertionError: 
E           assert (0 == 2)
E            +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'verify', 'one', 'PASS'], returncode=0, stdout='verified one: PASS\n', stderr='').returncode

tests/test_seal_pilot_bugs.py:23: AssertionError
=========================== short test summary info ============================
FAILED tests/test_seal_pilot_bugs.py::test_a_sealed_directory_survives_build_caches
FAILED tests/test_seal_pilot_bugs.py::test_a_refused_proof_blocks_a_pass - As...
2 failed in 2.83s
### exit 1
