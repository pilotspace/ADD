"""The Refute step probes outside input (.add/tasks/input-probes.md)."""
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skill" / "add" / "SKILL.md"


def test_refute_lists_boundary_probes():
    text = SKILL.read_text(encoding="utf-8")
    step = text[text.index("5. **Refute**"):text.index("6. **Verdict**")]
    for needed in ("outside input", "whoever probes", "cut short", "headers", "NaN", "nesting", "error shape"):
        assert needed in step, needed
