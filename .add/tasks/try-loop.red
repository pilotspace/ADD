### freeze · 2027-01-02T16:55:34Z
cmd: cd add-method && python3 -m pytest -q tests/test_seal_tries.py
FFFFFF                                                                   [100%]
=================================== FAILURES ===================================
_____________________ test_an_accepted_try_can_be_verified _____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-53/test_an_accepted_try_can_be_ve0')

    def test_an_accepted_try_can_be_verified(repo):
        built(repo)
>       sh(repo, "feedback", "one", "accept", "Dana", "looks right")

tests/test_seal_tries.py:34: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-53/test_an_accepted_try_can_be_ve0')
ok = True, args = ('feedback', 'one', 'accept', 'Dana', 'looks right')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', 'Dana...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
_______________________ test_no_pass_without_acceptance ________________________

repo = PosixPath('/tmp/pytest-of-root/pytest-53/test_no_pass_without_acceptanc0')

    def test_no_pass_without_acceptance(repo):
        built(repo)
        for verdict in ("PASS", "RISK-ACCEPTED"):
            t = repo / ".add/tasks/one.md"
            t.write_text(text(repo).replace("verdict: PASS", f"verdict: {verdict}"))
            r = sh(repo, "verify", "one", verdict, ok=False)
>           assert r.returncode == 2 and "feedback" in r.stderr, r.stderr
E           AssertionError: 
E           assert (0 == 2)
E            +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'verify', 'one', 'PASS'], returncode=0, stdout='verified one: PASS\n', stderr='').returncode

tests/test_seal_tries.py:47: AssertionError
_________________________ test_there_is_no_fourth_try __________________________

repo = PosixPath('/tmp/pytest-of-root/pytest-53/test_there_is_no_fourth_try0')

    def test_there_is_no_fourth_try(repo):
        built(repo)
        for n in (1, 2, 3):
>           r = sh(repo, "feedback", "one", "again", "Dana", f"wrong {n}")
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests/test_seal_tries.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-53/test_there_is_no_fourth_try0')
ok = True, args = ('feedback', 'one', 'again', 'Dana', 'wrong 1')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'again', 'Dana'...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
_________________ test_only_a_person_answers_a_proven_try_once _________________

repo = PosixPath('/tmp/pytest-of-root/pytest-53/test_only_a_person_answers_a_p0')

    def test_only_a_person_answers_a_proven_try_once(repo):
        built(repo)
        for who in ("proxy", "claude", "agent", "Dana (proxy)", "your name"):
>           assert sh(repo, "feedback", "one", "accept", who, "ok", ok=False).returncode == 2, who
E           AssertionError: proxy
E           assert 1 == 2
E            +  where 1 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', 'prox...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode
E            +    where CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', 'prox...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-53/test_only_a_person_answers_a_p0'), 'feedback', 'one', 'accept', 'proxy', 'ok', ok=False)

tests/test_seal_tries.py:76: AssertionError
____________________ test_audit_and_the_limit_survive_edits ____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-53/test_audit_and_the_limit_survi0')

    def test_audit_and_the_limit_survive_edits(repo):
        built(repo, tries="tries: 1\n")
        write(repo, ".add/PROJECT.md", "---\ngates: []\n---\n")
        git(repo, "commit", "-qam", "drop tries")
        sh(repo, "prove", "one")
        t = repo / ".add/tasks/one.md"
        t.write_text(text(repo).replace("status: build", "status: done"))
        git(repo, "commit", "-qam", "verify(one): PASS")
        r = sh(repo, "audit", ok=False)
>       assert r.returncode != 0 and "accept" in r.stdout, r.stdout
E       AssertionError: ok one (done)
E         
E       assert (0 != 0)
E        +  where 0 = CompletedProcess(args=['sh', '/home/user/ADD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=0, stdout='ok one (done)\n', stderr='').returncode

tests/test_seal_tries.py:95: AssertionError
_______________________ test_the_skill_teaches_the_loop ________________________

    def test_the_skill_teaches_the_loop():
        skill = (PKG / "skill/add/SKILL.md").read_text(encoding="utf-8")
        for needed in ("$S feedback", "three tries", "again", "never write feedback"):
>           assert needed in skill, needed
E           AssertionError: $S feedback
E           assert '$S feedback' in '---\nname: add\ndescription: >-\n  Use this skill when the user wants AI work they can trust without watching every s...n you did not do, no closed task rewritten.\n6. **`invariants:` bind every change**, Quick included.\n</constraints>\n'

tests/test_seal_tries.py:104: AssertionError
=========================== short test summary info ============================
FAILED tests/test_seal_tries.py::test_an_accepted_try_can_be_verified - Asser...
FAILED tests/test_seal_tries.py::test_no_pass_without_acceptance - AssertionE...
FAILED tests/test_seal_tries.py::test_there_is_no_fourth_try - AssertionError...
FAILED tests/test_seal_tries.py::test_only_a_person_answers_a_proven_try_once
FAILED tests/test_seal_tries.py::test_audit_and_the_limit_survive_edits - Ass...
FAILED tests/test_seal_tries.py::test_the_skill_teaches_the_loop - AssertionE...
6 failed in 17.16s
### exit 1
### refreeze: keeps — adds checks for the holes the second reader reproduced (on the freeze's code) · 2027-01-02T17:24:43Z
cmd: cd add-method && python3 -m pytest -q tests/test_seal_tries.py
FFFFFFFFFFFFFF                                                           [100%]
=================================== FAILURES ===================================
_____________________ test_an_accepted_try_can_be_verified _____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_an_accepted_try_can_be_ve0')

    def test_an_accepted_try_can_be_verified(repo):
        built(repo)
>       sh(repo, "feedback", "one", "accept", "Dana", "looks right")

tests/test_seal_tries.py:34: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_an_accepted_try_can_be_ve0')
ok = True, args = ('feedback', 'one', 'accept', 'Dana', 'looks right')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
_______________________ test_no_pass_without_acceptance ________________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_no_pass_without_acceptanc0')

    def test_no_pass_without_acceptance(repo):
        built(repo)
        for verdict in ("PASS", "RISK-ACCEPTED"):
            t = repo / ".add/tasks/one.md"
            t.write_text(text(repo).replace("verdict: PASS", f"verdict: {verdict}"))
            r = sh(repo, "verify", "one", verdict, ok=False)
>           assert r.returncode == 2 and "feedback" in r.stderr, r.stderr
E           AssertionError: 
E           assert (0 == 2)
E            +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'verify', 'one', 'PASS'], returncode=0, stdout='verified one: PASS\n', stderr='').returncode

tests/test_seal_tries.py:47: AssertionError
_________________________ test_there_is_no_fourth_try __________________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_there_is_no_fourth_try0')

    def test_there_is_no_fourth_try(repo):
        built(repo)
        for n in (1, 2, 3):
>           r = sh(repo, "feedback", "one", "again", "Dana", f"wrong {n}")
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests/test_seal_tries.py:58: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_there_is_no_fourth_try0')
ok = True, args = ('feedback', 'one', 'again', 'Dana', 'wrong 1')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'again', '...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
_________________ test_only_a_person_answers_a_proven_try_once _________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_only_a_person_answers_a_p0')

    def test_only_a_person_answers_a_proven_try_once(repo):
        built(repo)
        for who in ("proxy", "claude", "agent", "Dana (proxy)", "your name"):
>           assert sh(repo, "feedback", "one", "accept", who, "ok", ok=False).returncode == 2, who
E           AssertionError: proxy
E           assert 1 == 2
E            +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode
E            +    where CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-60/test_only_a_person_answers_a_p0'), 'feedback', 'one', 'accept', 'proxy', 'ok', ok=False)

tests/test_seal_tries.py:76: AssertionError
____________________ test_audit_and_the_limit_survive_edits ____________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_audit_and_the_limit_survi0')

    def test_audit_and_the_limit_survive_edits(repo):
        built(repo, tries="tries: 1\n")
        write(repo, ".add/PROJECT.md", "---\ngates: []\n---\n")
        git(repo, "commit", "-qam", "drop tries")
        sh(repo, "prove", "one")
        t = repo / ".add/tasks/one.md"
        t.write_text(text(repo).replace("status: build", "status: done"))
        git(repo, "commit", "-qam", "verify(one): PASS")
        r = sh(repo, "audit", ok=False)
>       assert r.returncode != 0 and "accept" in r.stdout, r.stdout
E       AssertionError: ok one (done)
E         
E       assert (0 != 0)
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=0, stdout='ok one (done)\n', stderr='').returncode

tests/test_seal_tries.py:95: AssertionError
_______________________ test_the_skill_teaches_the_loop ________________________

    def test_the_skill_teaches_the_loop():
        skill = (PKG / "skill/add/SKILL.md").read_text(encoding="utf-8")
        for needed in ("$S feedback", "three tries", "again", "never write feedback"):
>           assert needed in skill, needed
E           AssertionError: $S feedback
E           assert '$S feedback' in '---\nname: add\ndescription: >-\n  Use this skill when the user wants AI work they can trust without watching every s...n you did not do, no closed task rewritten.\n6. **`invariants:` bind every change**, Quick included.\n</constraints>\n'

tests/test_seal_tries.py:104: AssertionError
________________ test_a_failed_prove_does_not_strand_an_accept _________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_a_failed_prove_does_not_s0')

    def test_a_failed_prove_does_not_strand_an_accept(repo):
>       accepted(repo, tries="tries: 1\n")

tests/test_seal_tries.py:118: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_seal_tries.py:113: in accepted
    sh(repo, "feedback", "one", "accept", "Dana", "ok")
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_a_failed_prove_does_not_s0')
ok = True, args = ('feedback', 'one', 'accept', 'Dana', 'ok')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
________________ test_commits_outside_the_scope_keep_the_accept ________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_commits_outside_the_scope0')

    def test_commits_outside_the_scope_keep_the_accept(repo):
>       accepted(repo, tries="tries: 1\n")

tests/test_seal_tries.py:125: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_seal_tries.py:113: in accepted
    sh(repo, "feedback", "one", "accept", "Dana", "ok")
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_commits_outside_the_scope0')
ok = True, args = ('feedback', 'one', 'accept', 'Dana', 'ok')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
_______________________ test_a_refreeze_voids_the_accept _______________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_a_refreeze_voids_the_acce0')

    def test_a_refreeze_voids_the_accept(repo):
>       accepted(repo)

tests/test_seal_tries.py:133: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_seal_tries.py:113: in accepted
    sh(repo, "feedback", "one", "accept", "Dana", "ok")
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_a_refreeze_voids_the_acce0')
ok = True, args = ('feedback', 'one', 'accept', 'Dana', 'ok')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
_____________________ test_an_accept_needs_its_named_line ______________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_an_accept_needs_its_named0')

    def test_an_accept_needs_its_named_line(repo):
        built(repo)
        head = git(repo, "rev-parse", "--short", "HEAD").strip()
        git(repo, "commit", "-qm", f"try(one): 1 accept @{head}", "--allow-empty")
>       assert sh(repo, "verify", "one", "PASS", ok=False).returncode == 2
E       AssertionError: assert 0 == 2
E        +  where 0 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'verify', 'one', 'PASS'], returncode=0, stdout='verified one: PASS\n', stderr='').returncode
E        +    where CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'verify', 'one', 'PASS'], returncode=0, stdout='verified one: PASS\n', stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-60/test_an_accept_needs_its_named0'), 'verify', 'one', 'PASS', ok=False)

tests/test_seal_tries.py:144: AssertionError
_________________ test_windows_line_endings_do_not_hide_a_task _________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_windows_line_endings_do_n0')

    def test_windows_line_endings_do_not_hide_a_task(repo):
        built(repo)
        t = repo / ".add/tasks/one.md"
        t.write_bytes(text(repo).replace("status: build", "status: done").replace("\n", "\r\n").encode())
        git(repo, "commit", "-qam", "verify(one): PASS")
        r = sh(repo, "audit", ok=False)
>       assert r.returncode != 0 and "accept" in r.stdout, r.stdout
E       AssertionError: FAIL one: seal: CHANGED .add/tasks/one.md (outside a refreeze);
E         FAIL one: floor task without a second reader in ## LOG
E         
E       assert (1 != 0 and 'accept' in 'FAIL one: seal: CHANGED .add/tasks/one.md (outside a refreeze);\nFAIL one: floor task without a second reader in ## LOG\n')
E        +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdou... CHANGED .add/tasks/one.md (outside a refreeze);\nFAIL one: floor task without a second reader in ## LOG\n', stderr='').returncode
E        +  and   'FAIL one: seal: CHANGED .add/tasks/one.md (outside a refreeze);\nFAIL one: floor task without a second reader in ## LOG\n' = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'audit'], returncode=1, stdou... CHANGED .add/tasks/one.md (outside a refreeze);\nFAIL one: floor task without a second reader in ## LOG\n', stderr='').stdout

tests/test_seal_tries.py:153: AssertionError
________________ test_an_uncommitted_edit_cannot_lift_the_limit ________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_an_uncommitted_edit_canno0')

    def test_an_uncommitted_edit_cannot_lift_the_limit(repo):
        write(repo, ".add/PROJECT.md", "---\ngates: []\r\ntries: 2\r\n---\n")
        git(repo, "add", ".add/PROJECT.md")
        git(repo, "commit", "-qm", "project")
        write(repo, ".add/PROJECT.md", "---\ngates: []\n---\n")
        sh(repo, "freeze", "one", CHECK, "check_c.py", "--", "calc.py")
>       assert "Tries: 2" in git(repo, "log", "-1", "--format=%B")
E       AssertionError: assert 'Tries: 2' in 'freeze(one): f returns one\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01UZ7B6J4c3rdcGg2uhmGuKm\n\n'
E        +  where 'freeze(one): f returns one\n\nCo-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01UZ7B6J4c3rdcGg2uhmGuKm\n\n' = git(PosixPath('/tmp/pytest-of-root/pytest-60/test_an_uncommitted_edit_canno0'), 'log', '-1', '--format=%B')

tests/test_seal_tries.py:162: AssertionError
_________________ test_a_persons_words_are_not_a_second_reader _________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_a_persons_words_are_not_a0')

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
>       sh(repo, "feedback", "one", "accept", "Dana", "still needs a second reader (fresh subagent)")

tests/test_seal_tries.py:175: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_a_persons_words_are_not_a0')
ok = True
args = ('feedback', 'one', 'accept', 'Dana', 'still needs a second reader (fresh subagent)')

    def sh(repo, *args, ok=True):
        r = subprocess.run(["sh", str(SEAL), *args], cwd=repo, capture_output=True, text=True)
        if ok:
>           assert r.returncode == 0, r.stdout + r.stderr
E           AssertionError: # seal.sh — the ADD seal, as commands instead of prose. POSIX sh + git + awk; nothing to install.
E             #
E             #   sh seal.sh freeze   <slug> '<check cmd>' <check files...> [-- <stub files...>]
E             #   sh seal.sh refreeze <slug> '<check cmd>' '<why>' <check files...> [--approved-by <name>]
E             #   sh seal.sh check    <slug>
E             #   sh seal.sh prove    <slug> '<cmd>'...              # seal check + cmds + PROJECT.md gates, recorded in EVIDENCE
E             #   sh seal.sh verify   <slug> PASS|RISK-ACCEPTED|HARD-STOP
E             #   sh seal.sh audit    [<base ref>]           # CI: every task this branch touched since <base>
E             #
E             # Files it keeps per task: .add/tasks/<slug>.red (the failing runs) and .add/tasks/<slug>.seal
E             # (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they
E             
E           assert 1 == 0
E            +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode

tests/test_seal_script.py:32: AssertionError
_______________ test_a_hidden_edit_and_a_model_name_are_refused ________________

repo = PosixPath('/tmp/pytest-of-root/pytest-60/test_a_hidden_edit_and_a_model0')

    def test_a_hidden_edit_and_a_model_name_are_refused(repo):
        built(repo)
>       assert sh(repo, "feedback", "one", "accept", "Claude AI", "ok", ok=False).returncode == 2
E       assert 1 == 2
E        +  where 1 = CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='').returncode
E        +    where CompletedProcess(args=['sh', '/tmp/tmp.IM4tYCOynD/add-method/skill/add/scripts/seal.sh', 'feedback', 'one', 'accept', ...ug>.seal\n# (the sealed paths). Seal points are tags add/<slug>/freeze and add/<slug>/refreeze-<n>; they\n", stderr='') = sh(PosixPath('/tmp/pytest-of-root/pytest-60/test_a_hidden_edit_and_a_model0'), 'feedback', 'one', 'accept', 'Claude AI', 'ok', ok=False)

tests/test_seal_tries.py:183: AssertionError
=========================== short test summary info ============================
FAILED tests/test_seal_tries.py::test_an_accepted_try_can_be_verified - Asser...
FAILED tests/test_seal_tries.py::test_no_pass_without_acceptance - AssertionE...
FAILED tests/test_seal_tries.py::test_there_is_no_fourth_try - AssertionError...
FAILED tests/test_seal_tries.py::test_only_a_person_answers_a_proven_try_once
FAILED tests/test_seal_tries.py::test_audit_and_the_limit_survive_edits - Ass...
FAILED tests/test_seal_tries.py::test_the_skill_teaches_the_loop - AssertionE...
FAILED tests/test_seal_tries.py::test_a_failed_prove_does_not_strand_an_accept
FAILED tests/test_seal_tries.py::test_commits_outside_the_scope_keep_the_accept
FAILED tests/test_seal_tries.py::test_a_refreeze_voids_the_accept - Assertion...
FAILED tests/test_seal_tries.py::test_an_accept_needs_its_named_line - Assert...
FAILED tests/test_seal_tries.py::test_windows_line_endings_do_not_hide_a_task
FAILED tests/test_seal_tries.py::test_an_uncommitted_edit_cannot_lift_the_limit
FAILED tests/test_seal_tries.py::test_a_persons_words_are_not_a_second_reader
FAILED tests/test_seal_tries.py::test_a_hidden_edit_and_a_model_name_are_refused
14 failed in 44.17s
### exit 1
