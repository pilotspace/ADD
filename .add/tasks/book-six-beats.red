### freeze · 2027-01-02T07:36:44Z
cmd: cd add-method && python3 -m pytest -q tests/book/test_book_loop.py
FFFF                                                                     [100%]
=================================== FAILURES ===================================
_______________ test_the_loop_chapter_names_six_beats_and_tiers ________________

    def test_the_loop_chapter_names_six_beats_and_tiers():
        flow = read("02-the-flow.md")
>       assert "Frame → Direct → Seal → Build → Prove → Ship" in flow
E       AssertionError: assert 'Frame → Direct → Seal → Build → Prove → Ship' in '# 02 · The loop, and what is disposable\n\n[← 01 Core principles](./01-principles.md) · [Contents](./README.md) · Nex...rn: [Direction](./03-direction.md), [Build](./04-build.md), [Verify](./05-verify.md), and [Learn](./06-the-loop.md).\n'

tests/book/test_book_loop.py:19: AssertionError
______________ test_the_seal_script_and_new_fields_are_documented ______________

    def test_the_seal_script_and_new_fields_are_documented():
        commits = read("13-files-and-commits.md")
        for command in ("freeze", "refreeze", "check", "prove", "verify", "audit"):
>           assert f"$S {command}" in commits, command
E           AssertionError: freeze
E           assert '$S freeze' in '# 13 · Files and commits\n\n[← 12 The .add/ bundle — ABF-1 format](./12-bundle-format.md) · [Contents](./README.md) ·...|\n| lessons not yet settled | `.add/specs/<lens>.md`, `## Deltas` |\n| an expert lens | `.add/personas/<name>.md` |\n'

tests/book/test_book_loop.py:27: AssertionError
________________ test_the_book_says_it_is_ahead_of_the_release _________________

    def test_the_book_says_it_is_ahead_of_the_release():
        for name in ("README.md", "02-the-flow.md"):
>           assert "not yet released" in read(name) and "4.1" in read(name), name
E           AssertionError: README.md
E           assert ('not yet released' in '# AI-Driven Development\n\n### A practical book on building software when AI writes the code\n\n**Edition:** 4.0 · **...le](./12-bundle-format.md).\n- Every term the method uses is defined once in [Appendix C](./appendix-c-glossary.md).\n')
E            +  where '# AI-Driven Development\n\n### A practical book on building software when AI writes the code\n\n**Edition:** 4.0 · **...le](./12-bundle-format.md).\n- Every term the method uses is defined once in [Appendix C](./appendix-c-glossary.md).\n' = read('README.md')

tests/book/test_book_loop.py:35: AssertionError
___________________ test_no_current_page_teaches_three_beats ___________________

    def test_no_current_page_teaches_three_beats():
        pages = [p for p in DOCS.glob("*.md") if p.name not in HISTORY]
        pages += [PKG / n for n in ("README.md", "GETTING-STARTED.md", "BEYOND-CODE.md",
                                    "package.json", ".claude-plugin/plugin.json")]
        pages += [PKG.parent / "README.md", PKG.parent / "mkdocs.yml"]
        bad = [f"{p.name}: {m.group(0)}" for p in pages for m in OLD.finditer(p.read_text(encoding="utf-8"))]
>       assert not bad, bad
E       AssertionError: ['appendix-g-references.md: direction→build→verify', '00-introduction.md: three-beat', '00-introduction.md: Direction ...ld → verify', '02-the-flow.md: three beats', '02-the-flow.md: DIRECTION → (the `freeze` commit) → BUILD → VERIFY', ...]
E       assert not ['appendix-g-references.md: direction→build→verify', '00-introduction.md: three-beat', '00-introduction.md: Direction ...ld → verify', '02-the-flow.md: three beats', '02-the-flow.md: DIRECTION → (the `freeze` commit) → BUILD → VERIFY', ...]

tests/book/test_book_loop.py:44: AssertionError
=========================== short test summary info ============================
FAILED tests/book/test_book_loop.py::test_the_loop_chapter_names_six_beats_and_tiers
FAILED tests/book/test_book_loop.py::test_the_seal_script_and_new_fields_are_documented
FAILED tests/book/test_book_loop.py::test_the_book_says_it_is_ahead_of_the_release
FAILED tests/book/test_book_loop.py::test_no_current_page_teaches_three_beats
4 failed in 0.04s
### exit 1
### refreeze: weakens — release 5.0: the note names the version (on the freeze's code) · 2027-01-02T07:38:10Z
cmd: cd add-method && python3 -m pytest -q tests/book/test_book_loop.py
FFFF                                                                     [100%]
=================================== FAILURES ===================================
_______________ test_the_loop_chapter_names_six_beats_and_tiers ________________

    def test_the_loop_chapter_names_six_beats_and_tiers():
        flow = read("02-the-flow.md")
>       assert "Frame → Direct → Seal → Build → Prove → Ship" in flow
E       AssertionError: assert 'Frame → Direct → Seal → Build → Prove → Ship' in '# 02 · The loop, and what is disposable\n\n[← 01 Core principles](./01-principles.md) · [Contents](./README.md) · Nex...rn: [Direction](./03-direction.md), [Build](./04-build.md), [Verify](./05-verify.md), and [Learn](./06-the-loop.md).\n'

tests/book/test_book_loop.py:19: AssertionError
______________ test_the_seal_script_and_new_fields_are_documented ______________

    def test_the_seal_script_and_new_fields_are_documented():
        commits = read("13-files-and-commits.md")
        for command in ("freeze", "refreeze", "check", "prove", "verify", "audit"):
>           assert f"$S {command}" in commits, command
E           AssertionError: freeze
E           assert '$S freeze' in '# 13 · Files and commits\n\n[← 12 The .add/ bundle — ABF-1 format](./12-bundle-format.md) · [Contents](./README.md) ·...|\n| lessons not yet settled | `.add/specs/<lens>.md`, `## Deltas` |\n| an expert lens | `.add/personas/<name>.md` |\n'

tests/book/test_book_loop.py:27: AssertionError
________________ test_the_book_says_which_version_it_describes _________________

    def test_the_book_says_which_version_it_describes():
        for name in ("README.md", "02-the-flow.md"):
>           assert "describes ADD 5.0" in read(name) and "4.1" in read(name), name
E           AssertionError: README.md
E           assert ('describes ADD 5.0' in '# AI-Driven Development\n\n### A practical book on building software when AI writes the code\n\n**Edition:** 4.0 · **...le](./12-bundle-format.md).\n- Every term the method uses is defined once in [Appendix C](./appendix-c-glossary.md).\n')
E            +  where '# AI-Driven Development\n\n### A practical book on building software when AI writes the code\n\n**Edition:** 4.0 · **...le](./12-bundle-format.md).\n- Every term the method uses is defined once in [Appendix C](./appendix-c-glossary.md).\n' = read('README.md')

tests/book/test_book_loop.py:35: AssertionError
___________________ test_no_current_page_teaches_three_beats ___________________

    def test_no_current_page_teaches_three_beats():
        pages = [p for p in DOCS.glob("*.md") if p.name not in HISTORY]
        pages += [PKG / n for n in ("README.md", "GETTING-STARTED.md", "BEYOND-CODE.md",
                                    "package.json", ".claude-plugin/plugin.json")]
        pages += [PKG.parent / "README.md", PKG.parent / "mkdocs.yml"]
        bad = [f"{p.name}: {m.group(0)}" for p in pages for m in OLD.finditer(p.read_text(encoding="utf-8"))]
>       assert not bad, bad
E       AssertionError: ['appendix-g-references.md: direction→build→verify', '00-introduction.md: three-beat', '00-introduction.md: Direction ...ld → verify', '02-the-flow.md: three beats', '02-the-flow.md: DIRECTION → (the `freeze` commit) → BUILD → VERIFY', ...]
E       assert not ['appendix-g-references.md: direction→build→verify', '00-introduction.md: three-beat', '00-introduction.md: Direction ...ld → verify', '02-the-flow.md: three beats', '02-the-flow.md: DIRECTION → (the `freeze` commit) → BUILD → VERIFY', ...]

tests/book/test_book_loop.py:44: AssertionError
=========================== short test summary info ============================
FAILED tests/book/test_book_loop.py::test_the_loop_chapter_names_six_beats_and_tiers
FAILED tests/book/test_book_loop.py::test_the_seal_script_and_new_fields_are_documented
FAILED tests/book/test_book_loop.py::test_the_book_says_which_version_it_describes
FAILED tests/book/test_book_loop.py::test_no_current_page_teaches_three_beats
4 failed in 0.03s
### exit 1
