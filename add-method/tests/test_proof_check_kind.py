"""A `proof` check kind (.add/tasks/proof-check-kind.md). Evidence: .add/tasks/formal-proof-checks.md
and its spike, spikes/formal-proof-checks/ (9 mutation probes against a Lean 4 gate)."""
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
REFS = PKG / "skill" / "add" / "references"


def _flat(name: str) -> str:
    return " ".join((REFS / name).read_text(encoding="utf-8").split())


def _section3() -> str:
    return _flat("evidence.md").split("## 3 · Pick the evidence by risk", 1)[1].split("## 4 ·", 1)[0]


def _proof() -> str:
    s3 = _section3()
    assert "### Proof checks (E9)" in s3, "evidence.md §3 has no proof-check subsection"
    return s3.split("### Proof checks (E9)", 1)[1]


def test_e9_proof_is_an_evidence_mode():
    table = _section3().split("Every task has E1 and E7", 1)[0]
    assert "| E9 proof |" in table, "the mode table lists no E9 proof row"


def test_proof_green_is_five_gates_in_order():
    body = _proof()
    gates = ["1. **Seal**", "2. **Kernel on**", "3. **Build**", "4. **Audit**", "5. **Replay**"]
    at = [body.find(g) for g in gates]
    assert all(i >= 0 for i in at) and at == sorted(at), dict(zip(gates, at))
    for phrase in ("debug.skipKernelTC", "leanchecker --fresh", "antt-core"):
        assert phrase in body, phrase


def test_axioms_are_allowlisted_and_walked():
    body = _proof()
    assert "allowlist" in body and "never a denylist" in body
    assert "native_decide" in body and "collectAxioms" in body


def test_statements_import_nothing_the_build_owns():
    body = _proof()
    assert "imports nothing the build owns" in body and "as a parameter" in body


def test_falsifier_is_the_vacuous_build():
    assert "vacuous build" in _proof()


def test_model_gap_and_trusted_base_are_residue():
    body = _proof()
    assert "model ↔ code" in body and "residue" in body
    assert "trusted base" in body and "never the only gate" in body


def test_checks_accept_a_proof_line():
    fmt = _flat("format.md")
    assert "· proof ·" in fmt and "evidence.md §3" in fmt
