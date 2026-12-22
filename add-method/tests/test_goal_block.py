"""The task CARD carries one outcome, an out: list and done-when items (task goal-block)."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = (ROOT / "skill" / "add" / "SKILL.md").read_text()
FORMAT = (ROOT / "skill" / "add" / "references" / "format.md").read_text()


def _template_card(text):
    m = re.search(r"^## CARD\n(.*?)^## RULES", text, re.M | re.S)
    assert m, "no CARD block in the template"
    return m.group(1)


def test_template_card_has_four_fields():
    card = _template_card(SKILL)
    lines = [l for l in card.splitlines() if l.strip()]
    assert [l.split(":")[0] for l in lines] == ["goal", "why", "out", "done-when"], lines
    assert "· why:" not in card
    assert "outcome" in lines[0] and "done" in lines[0]
    assert "none — <why>" in lines[2]
    assert "check ids" in lines[3] and "threshold" in lines[3]


def test_card_rules_are_stated():
    bullet = re.search(r"^- \*\*CARD\*\* — (.*?)(?=^- \*\*)", SKILL, re.M | re.S)
    assert bullet, "no CARD bullet"
    b = " ".join(bullet.group(1).split())
    assert "one outcome" in b and "two outcomes are two tasks" in b
    assert "`out:`" in b and "build none of it" in b
    assert "`done-when:`" in b and "check id" in b and "threshold" in b


def test_build_and_verify_use_the_card():
    build = re.search(r"### 2 · Build(.*?)### 3", SKILL, re.S).group(1)
    assert re.search(r"Stay inside `scope:`, and out of `out:`", build)
    assert re.search(r"Contract wrong \(a goal,", build)
    verify = " ".join(re.search(r"### 3 · Verify(.*?)### 4", SKILL, re.S).group(1).split())
    assert re.search(r"`PASS` — [^.]*each `done-when:` answered", verify)


def test_format_reference_example_uses_the_block():
    m = re.search(r"^## Task\n.*?^## CARD\n(.*?)^## RULES", FORMAT, re.M | re.S)
    assert m, "no Task example CARD in format.md"
    fields = [l.split(":")[0] for l in m.group(1).splitlines() if l.strip()]
    assert fields == ["goal", "why", "out", "done-when"], fields
