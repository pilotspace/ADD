"""The risk → second-evidence map sits in SKILL.md's Direction (task evidence-inline)."""
import pathlib
import re

SKILL = pathlib.Path(__file__).resolve().parents[1] / "skill" / "add" / "SKILL.md"


def _direction() -> str:
    text = SKILL.read_text(encoding="utf-8")
    return " ".join(text[text.index("### 1 · Direction"):text.index("### 2 · Build")].split())


def _bullet() -> str:
    d = _direction()
    i = d.index("A `risks:` rule gets")
    return d[i:d.index("**Second reader", i)]


def test_direction_maps_risks_to_a_second_kind():
    b = _bullet()
    for risk in ("authorization", "data", "concurrency"):
        assert re.search(rf"{risk}\s*→\s*\S", b), f"no second kind mapped for {risk}"
    assert re.search(r"(`gives:`|compatibility)\s*→\s*\S", b), "no second kind for a gives: surface"


def test_one_kind_only_is_an_assumption():
    b = _bullet()
    assert re.search(r"[Oo]ne kind only\s*→[^.]*ASSUMPTION", b), b
