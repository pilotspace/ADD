"""fixture-isolation C1: the acceptance-check bullet says each check makes its own data."""
import re
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skill" / "add" / "SKILL.md"


def _acceptance_bullet() -> str:
    text = SKILL.read_text()
    m = re.search(r"^- \*\*Acceptance checks\*\*.*?(?=^- )", text, re.S | re.M)
    assert m, "acceptance-check bullet not found"
    return " ".join(m.group(0).split())


def _isolation_sentence(bullet: str) -> str:
    hits = [s for s in re.split(r"(?<=[.!?])\s+", bullet)
            if re.search(r"\bown data\b", s) and re.search(r"\bfixture", s)]
    assert len(hits) == 1, f"want one own-data/fixture sentence, got {hits!r}"
    return hits[0]


def test_each_check_makes_its_own_data():
    s = _isolation_sentence(_acceptance_bullet())
    assert re.search(r"\beach check\b", s, re.I), s
    assert re.search(r"\b(later|new)\s+rule\b", s), s
    assert re.search(r"\bnever\s+breaks?\b|\bcannot\s+break\b", s), s


def test_shared_fixture_wording_is_rejected():
    bad = "Checks share one fixture with their own data, so a later rule never breaks it."
    assert re.search(r"\bshare\b", bad)
    s = _isolation_sentence(_acceptance_bullet())
    assert not re.search(r"\bshare", s), s
