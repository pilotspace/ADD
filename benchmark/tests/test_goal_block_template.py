"""The meter reads the CARD format the skill teaches (task goal-block, M6)."""
import pathlib
import re

from benchmark import goal_metrics as gm

SKILL = pathlib.Path(__file__).resolve().parents[2] / "add-method" / "skill" / "add" / "SKILL.md"


def test_meter_reads_the_template():
    template = re.search(r"```markdown\n(---\ntype: Task.*?)```", SKILL.read_text(), re.S).group(1)
    card = gm.parse_card(template)
    assert card["goal"] and "outcome" in card["goal"]
    assert card["why"]
    assert card["out"], card
    assert card["done_when"], card
