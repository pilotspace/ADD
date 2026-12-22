"""EVIDENCE says what the green does not show (.add/tasks/trust-line.md)."""
import re
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
SKILL = PKG / "skill" / "add"


def _flat(text: str) -> str:
    return " ".join(text.split())


def test_the_verdict_step_asks_for_it():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    verdict = _flat(text.split("6. **Verdict**", 1)[1].split("- `PASS`", 1)[0])
    assert "`trust:`" in verdict, "the EVIDENCE list does not ask for trust:"
    for limit in ("sampled", "assumed", "not covered"):
        assert limit in verdict, f"trust: does not ask what was {limit}"
    assert "never `none`" in verdict, "trust: may be left empty"


def test_the_examples_show_a_specific_limit():
    for path in (SKILL / "references" / "format.md", PKG / "docs" / "12-bundle-format.md"):
        lines = re.findall(r"^trust: (.+)$", path.read_text(encoding="utf-8"), re.M)
        assert lines, f"{path.name} shows no trust: line"
        assert all(len(x.split()) >= 5 and not x.startswith("none") for x in lines), path.name
    assert "`trust:`" in (PKG / "docs" / "05-verify.md").read_text(encoding="utf-8")
