"""Proof green is judged from the freeze (.add/tasks/proof-gate-from-the-freeze.md)."""
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "skill" / "add" / "references" / "evidence.md"


def _gate(n: int) -> str:
    flat = " ".join(EVIDENCE.read_text(encoding="utf-8").split())
    gates = flat.split("**Proof green**", 1)[1].split("**Falsifier.**", 1)[0]
    return gates.split(f"{n}. **", 1)[1].split(f"{n + 1}. **", 1)[0]


def test_every_file_the_build_does_not_own_is_sealed():
    seal = _gate(1)
    for phrase in ("build-owned files", "changed or added", "lakefile.lean"):
        assert phrase in seal, seal


def test_the_build_starts_from_the_freeze():
    assert "fresh directory" in _gate(3) and "freeze commit" in _gate(3), _gate(3)


def test_the_replay_names_what_only_it_catches():
    assert "leanchecker <Root>" in _gate(5) and "skipped the kernel" in _gate(5), _gate(5)


def test_the_limit_is_stated():
    assert "not hostile code" in _gate(5) and "sandbox" in _gate(5), _gate(5)
