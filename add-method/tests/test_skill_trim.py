"""SKILL.md fits ≤ 2,100 words and ≤ 192 lines with the same method (task skill-trim, refrozen for the goal block)."""
import pathlib
import re

SKILL = pathlib.Path(__file__).resolve().parents[1] / "skill" / "add" / "SKILL.md"


def _text() -> str:
    return SKILL.read_text(encoding="utf-8")


def test_skill_fits_the_budget():
    text = _text()
    assert len(text.split()) <= 2100, f"{len(text.split())} words"
    assert len(text.splitlines()) <= 192, f"{len(text.splitlines())} lines"


def test_observes_is_a_template_slot():
    text = _text()
    template = text[text.index("```markdown"):text.index("```", text.index("```markdown") + 3)]
    plan = template[template.index("## PLAN"):template.index("## CHECKS")]
    assert "observes:" in plan, "the template's PLAN has no observes: slot"
    milestones = text[text.index("## Milestones"):text.index("\n## ", text.index("## Milestones") + 3)]
    assert "observes:" not in milestones, "observes: still sits in Milestones prose"


def test_second_reader_has_no_unobservable_step():
    text = " ".join(_text().split())
    para = text[text.index("**Second reader"):text.index("**Seal:**")]
    assert "cold reread" not in para or "lens:" in para, f"an unrecorded cold reread: {para!r}"
    assert not re.search(r"your own cold reread\.", para), para
