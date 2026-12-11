"""timestamp-falsifier: the Acceptance checks bullet names both timestamp forms and the comparison."""
import pathlib
import re

SKILL = pathlib.Path(__file__).resolve().parents[1] / "skill" / "add" / "SKILL.md"


def _acceptance() -> str:
    text = SKILL.read_text(encoding="utf-8")
    m = re.search(r"^- \*\*Acceptance checks\*\*.*?(?=^- )", text, re.S | re.M)
    assert m, "Acceptance checks bullet missing"
    return " ".join(m.group(0).split())


def test_acceptance_names_both_forms():
    s = _acceptance()
    assert "`Z`" in s and "`+00:00`" in s, s
    assert re.search(r"current UTC time", s), s
    assert "with and without an offset" in s, s
