"""second_evidence_kind counts a real second kind for risks:, never a relabel (task evidence-inline)."""
from benchmark.cut_census import second_evidence_kind


def _task(risks: str, checks: str, assumptions: str = "- none — settled") -> str:
    return (f"---\ntype: Task\nstatus: done\nrisks: {risks}\n---\n## RULES\n- M1 x (from: request)\n"
            f"## ASSUMPTIONS\n{assumptions}\n## CHECKS\n{checks}\n## EVIDENCE\nPASS\n")


ACC = "- C1 covers: M1 · acceptance · t::a · falsifier: off by one"


def test_no_risks_is_none():
    assert second_evidence_kind(_task("[]", ACC)) is None
    assert second_evidence_kind(_task("[]   # none", ACC)) is None


def test_acceptance_only_is_false():
    assert second_evidence_kind(_task("[data]", ACC)) is False


def test_relabelled_acceptance_and_unit_are_false():
    relabel = ACC + "\n- C2 covers: R:X · acceptance (risks: authorization) · t::b · falsifier: f"
    assert second_evidence_kind(_task("[authorization]", relabel)) is False
    unit = ACC + "\n- C2 covers: M1 · unit · t::c · falsifier: f"
    assert second_evidence_kind(_task("[data]", unit)) is False
    regress = ACC + "\n- C2 covers: M1 · regression · full suite · falsifier: f"
    assert second_evidence_kind(_task("[data]", regress)) is False


def test_a_second_kind_is_true():
    for kind in ("property", "E2 round-trip", "bypass probe", "stress probe", "contract"):
        checks = ACC + f"\n- C2 covers: M1 · {kind} · t::d · falsifier: f"
        assert second_evidence_kind(_task("[data, concurrency]", checks)) is True, kind


def test_one_kind_only_assumption_is_true():
    a = "- A3 [which] R:X relies on acceptance only → accepted → a race escapes"
    assert second_evidence_kind(_task("[concurrency]", ACC, a)) is True
    a2 = "- A3 [which] one kind only for R:X → accepted → cost"
    assert second_evidence_kind(_task("[concurrency]", ACC, a2)) is True
