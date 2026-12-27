"""The default way to tie a proof to shipped code (.add/tasks/model-as-oracle.md)."""
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "skill" / "add" / "references" / "evidence.md"


def _part() -> str:
    flat = " ".join(EVIDENCE.read_text(encoding="utf-8").split())
    assert "**Model as oracle" in flat, "evidence.md has no Model as oracle part"
    return flat.split("**Model as oracle", 1)[1].split("**Falsifier.**", 1)[0]


def test_the_default_is_named_with_its_steps():
    for phrase in ("default", "every small input", "real code", "ordinary test suite"):
        assert phrase in _part(), phrase


def test_the_expected_answers_are_sealed_and_regenerated():
    for phrase in ("sealed", "regenerates"):
        assert phrase in _part(), phrase


def test_an_untied_proof_is_not_evidence_about_the_code():
    for phrase in ("says nothing about the code", "bound", "residue:"):
        assert phrase in _part(), phrase
