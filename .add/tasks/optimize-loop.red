### freeze · 2027-01-01T11:30:27Z
FFFFFFFFFF..F                                                            [100%]
=================================== FAILURES ===================================
__________________ test_prove_records_seal_commands_and_gates __________________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_records_seal_comman0')

    def test_prove_records_seal_commands_and_gates(repo):
        built(repo, 'gates:\n  - echo scanned-secrets\n  - "echo audited-deps"\n')
>       r = sh(repo, "prove", "one", CHECK, "echo suite: 7 passed")
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests/test_seal_prove.py:23: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_records_seal_comman0')
ok = True, args = ('prove', 'one', 'python3 check_c.py', 'echo suite: 7 passed')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             # survive a squash merge once pushed. A directory named as a check file seals every file in it.
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'prove', 'one', 'python3 check_c.p...>; they\n# survive a squash merge once pushed. A directory named as a check file seals every file in it.\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
___________________ test_prove_refuses_to_overstate[command] ___________________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_refuses_to_overstat0')
fault = 'command'

    @pytest.mark.parametrize("fault", ["command", "gate", "seal", "dirty"])
    def test_prove_refuses_to_overstate(repo, fault):
        built(repo, "gates:\n  - test ! -e gate-trips\n")
>       sh(repo, "prove", "one", CHECK)

tests/test_seal_prove.py:35: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_refuses_to_overstat0')
ok = True, args = ('prove', 'one', 'python3 check_c.py')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             # survive a squash merge once pushed. A directory named as a check file seals every file in it.
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'prove', 'one', 'python3 check_c.p...>; they\n# survive a squash merge once pushed. A directory named as a check file seals every file in it.\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
____________________ test_prove_refuses_to_overstate[gate] _____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_refuses_to_overstat1')
fault = 'gate'

    @pytest.mark.parametrize("fault", ["command", "gate", "seal", "dirty"])
    def test_prove_refuses_to_overstate(repo, fault):
        built(repo, "gates:\n  - test ! -e gate-trips\n")
>       sh(repo, "prove", "one", CHECK)

tests/test_seal_prove.py:35: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_refuses_to_overstat1')
ok = True, args = ('prove', 'one', 'python3 check_c.py')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             # survive a squash merge once pushed. A directory named as a check file seals every file in it.
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'prove', 'one', 'python3 check_c.p...>; they\n# survive a squash merge once pushed. A directory named as a check file seals every file in it.\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
____________________ test_prove_refuses_to_overstate[seal] _____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_refuses_to_overstat2')
fault = 'seal'

    @pytest.mark.parametrize("fault", ["command", "gate", "seal", "dirty"])
    def test_prove_refuses_to_overstate(repo, fault):
        built(repo, "gates:\n  - test ! -e gate-trips\n")
>       sh(repo, "prove", "one", CHECK)

tests/test_seal_prove.py:35: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_refuses_to_overstat2')
ok = True, args = ('prove', 'one', 'python3 check_c.py')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             # survive a squash merge once pushed. A directory named as a check file seals every file in it.
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'prove', 'one', 'python3 check_c.p...>; they\n# survive a squash merge once pushed. A directory named as a check file seals every file in it.\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
____________________ test_prove_refuses_to_overstate[dirty] ____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_refuses_to_overstat3')
fault = 'dirty'

    @pytest.mark.parametrize("fault", ["command", "gate", "seal", "dirty"])
    def test_prove_refuses_to_overstate(repo, fault):
        built(repo, "gates:\n  - test ! -e gate-trips\n")
>       sh(repo, "prove", "one", CHECK)

tests/test_seal_prove.py:35: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_prove_refuses_to_overstat3')
ok = True, args = ('prove', 'one', 'python3 check_c.py')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             # survive a squash merge once pushed. A directory named as a check file seals every file in it.
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'prove', 'one', 'python3 check_c.p...>; they\n# survive a squash merge once pushed. A directory named as a check file seals every file in it.\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
____________________ test_proving_again_replaces_the_block _____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_proving_again_replaces_th0')

    def test_proving_again_replaces_the_block(repo):
        built(repo)
        t = repo / ".add/tasks/one.md"
        t.write_text(t.read_text() + "trust: sampled\nverdict: PASS\n\n## LOG\nsecond reader (self): ok\n")
        git(repo, "commit", "-qam", "evidence")
>       sh(repo, "prove", "one", CHECK)

tests/test_seal_prove.py:60: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_proving_again_replaces_th0')
ok = True, args = ('prove', 'one', 'python3 check_c.py')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             # survive a squash merge once pushed. A directory named as a check file seals every file in it.
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'prove', 'one', 'python3 check_c.p...>; they\n# survive a squash merge once pushed. A directory named as a check file seals every file in it.\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
________ test_a_self_approved_loosening_fails_audit[proxy-False-False] _________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_a_self_approved_loosening0')
approver = 'proxy', signed = False, ok = False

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
>       assert (r.returncode == 0) is ok, r.stdout
E       AssertionError: ok one (build)
E         
E       assert (0 == 0) is False
E        +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=0, stdout='ok one (build)\n', stderr='').returncode

tests/test_seal_prove.py:83: AssertionError
__ test_a_self_approved_loosening_fails_audit[the human's proxy-False-False] ___

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_a_self_approved_loosening1')
approver = "the human's proxy", signed = False, ok = False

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
>       assert (r.returncode == 0) is ok, r.stdout
E       AssertionError: ok one (build)
E         
E       assert (0 == 0) is False
E        +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=0, stdout='ok one (build)\n', stderr='').returncode

tests/test_seal_prove.py:83: AssertionError
________ test_a_self_approved_loosening_fails_audit[agent-False-False] _________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_a_self_approved_loosening2')
approver = 'agent', signed = False, ok = False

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
>       assert (r.returncode == 0) is ok, r.stdout
E       AssertionError: ok one (build)
E         
E       assert (0 == 0) is False
E        +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=0, stdout='ok one (build)\n', stderr='').returncode

tests/test_seal_prove.py:83: AssertionError
________ test_a_self_approved_loosening_fails_audit[Claude-False-False] ________

repo = PosixPath('/tmp/pytest-of-root/pytest-28/test_a_self_approved_loosening3')
approver = 'Claude', signed = False, ok = False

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
>       assert (r.returncode == 0) is ok, r.stdout
E       AssertionError: ok one (build)
E         
E       assert (0 == 0) is False
E        +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=0, stdout='ok one (build)\n', stderr='').returncode

tests/test_seal_prove.py:83: AssertionError
__________________ test_the_skill_asks_for_the_cheaper_steps ___________________

    def test_the_skill_asks_for_the_cheaper_steps():
        skill = " ".join((SEAL.parents[1] / "SKILL.md").read_text(encoding="utf-8").split())
        for phrase in ("$S prove <slug>", "one line each", "One request is one task", "add the probe as an ordinary test"):
>           assert phrase in skill, phrase
E           AssertionError: $S prove <slug>
E           assert '$S prove <slug>' in '--- name: add description: >- Use this skill when the user wants AI work they can trust without watching every step: ...o run you did not do, no closed task rewritten. 6. **`invariants:` bind every change**, Quick included. </constraints>'

tests/test_seal_prove.py:91: AssertionError
=========================== short test summary info ============================
FAILED tests/test_seal_prove.py::test_prove_records_seal_commands_and_gates
FAILED tests/test_seal_prove.py::test_prove_refuses_to_overstate[command] - A...
FAILED tests/test_seal_prove.py::test_prove_refuses_to_overstate[gate] - Asse...
FAILED tests/test_seal_prove.py::test_prove_refuses_to_overstate[seal] - Asse...
FAILED tests/test_seal_prove.py::test_prove_refuses_to_overstate[dirty] - Ass...
FAILED tests/test_seal_prove.py::test_proving_again_replaces_the_block - Asse...
FAILED tests/test_seal_prove.py::test_a_self_approved_loosening_fails_audit[proxy-False-False]
FAILED tests/test_seal_prove.py::test_a_self_approved_loosening_fails_audit[the human's proxy-False-False]
FAILED tests/test_seal_prove.py::test_a_self_approved_loosening_fails_audit[agent-False-False]
FAILED tests/test_seal_prove.py::test_a_self_approved_loosening_fails_audit[Claude-False-False]
FAILED tests/test_seal_prove.py::test_the_skill_asks_for_the_cheaper_steps - ...
11 failed, 2 passed in 23.73s
### exit 1
