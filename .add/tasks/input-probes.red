### freeze · 2027-01-01T14:54:27Z
cmd: cd add-method && python3 -m pytest -q tests/test_input_probes.py
F                                                                        [100%]
=================================== FAILURES ===================================
______________________ test_refute_lists_boundary_probes _______________________

    def test_refute_lists_boundary_probes():
        text = SKILL.read_text(encoding="utf-8")
        step = text[text.index("5. **Refute**"):text.index("6. **Verdict**")]
        for needed in ("outside input", "whoever probes", "cut short", "headers", "NaN", "nesting", "error shape"):
>           assert needed in step, needed
E           AssertionError: outside input
E           assert 'outside input' in '5. **Refute** — Security work and all **T2**: the counter-lens (a fresh subagent) reads the task file before the diff...be as an ordinary test, no refreeze. A missing rule: one refreeze for all. Others: `probes: none — <why>`, or yours.\n'

tests/test_input_probes.py:11: AssertionError
=========================== short test summary info ============================
FAILED tests/test_input_probes.py::test_refute_lists_boundary_probes - Assert...
1 failed in 0.03s
### exit 1
