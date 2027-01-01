"""A `model` check for rules that span a sequence (.add/tasks/reference-model.md)."""
import re
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
SKILL = PKG / "skill" / "add"


def _flat(text: str) -> str:
    return " ".join(text.split())


def _section() -> str:
    text = (SKILL / "references" / "evidence.md").read_text(encoding="utf-8")
    assert "### The `model` check" in text, "evidence.md has no model-check section"
    return text.split("### The `model` check", 1)[1].split("\n## ", 1)[0]


class Invite:
    """A correct build of the documented example, driven through its public methods."""
    def __init__(self, expiry, seats):
        self.expiry, self.seats, self.revoked, self.members = expiry, seats, False, set()

    def redeem(self, user, now):
        if self.revoked or now >= self.expiry or user in self.members or len(self.members) >= self.seats:
            return "refused"
        self.members.add(user)
        return "joined"

    def revoke(self):
        self.revoked = True
        return "done"

    def extend(self, expiry):
        self.expiry = expiry
        return "done"


class ExtendRevives(Invite):
    def extend(self, expiry):
        self.revoked = False
        return super().extend(expiry)


class ExtendFreesSeats(Invite):
    def extend(self, expiry):
        self.members = set()
        return super().extend(expiry)


class LastSeatIgnoresExpiry(Invite):
    def redeem(self, user, now):
        return super().redeem(user, min(now, self.expiry - 1) if len(self.members) == 3 else now)


def _run(build):
    code = re.search(r"```python\n(.*?)```", _section(), re.S).group(1)
    scope = {"Invite": build}
    exec(compile(code, "evidence.md", "exec"), scope)
    tests = [f for name, f in scope.items() if name.startswith("test_")]
    assert len(tests) == 1, "the example must hold exactly one test"
    tests[0]()


def test_the_checks_step_names_its_trigger():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    checks = _flat(text.split("- **CHECKS** —", 1)[1].split("**Second reader", 1)[0])
    assert "across a sequence of operations" in checks and "`model` check" in checks
    assert "Use it when" in _section() and "Skip it" in _section()


def test_the_documented_example_passes_a_correct_build():
    _run(Invite)


@pytest.mark.parametrize("build", (ExtendRevives, ExtendFreesSeats, LastSeatIgnoresExpiry))
def test_the_documented_example_fails_a_combined_bug(build):
    _run(Invite)  # green on a correct build first, so the red below is the bug and not a missing example
    with pytest.raises(AssertionError):
        _run(build)


def test_it_says_what_it_cannot_catch():
    body = _flat(_section())
    assert "same misreading" in body and "not a proof" in body
