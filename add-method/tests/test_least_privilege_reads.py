"""The least-privilege default covers reads, and only unscoped ones (task least-privilege-reads)."""
import pathlib
import re

SKILL = pathlib.Path(__file__).resolve().parents[1] / "skill" / "add" / "SKILL.md"


def _assumptions_bullet() -> str:
    text = SKILL.read_text(encoding="utf-8")
    start = text.index("- **ASSUMPTIONS**")
    end = text.index("- **CHECKS**", start)
    return " ".join(text[start:end].split())


def _default_sentence() -> str:
    flat = _assumptions_bullet()
    hits = [s for s in re.split(r"(?<=[.?!])\s+", flat) if "least-privilege" in s]
    assert len(hits) == 1, hits
    return hits[0]


def test_the_default_covers_seeing():
    s = _default_sentence()
    # whole words: "least-privilege reading" must not count as naming a read
    assert re.search(r"\b(sees?|reads?|lists?)\b", s), f"the default names no read: {s!r}"
    assert re.search(r"\bacts?\b|\bact\b", s), f"the default dropped acting: {s!r}"
    clause = re.search(r"unscoped (?:list|read)s? returns? (?:only )?the caller's own", s)
    assert clause, f"no 'unscoped list returns the caller's own' clause: {s!r}"
    # same words, opposite meaning: "returns all records, not just the caller's own"
    near = s[max(0, clause.start() - 40):clause.end() + 40]
    assert not re.search(r"\b(not|all|every|everyone's|any)\b", near.replace(clause.group(0), "")), \
        f"the clause is negated or widened: {near!r}"


def test_the_default_is_for_unscoped_reads_only():
    s = _default_sentence()
    assert "silent" in s, f"the default is not tied to a silence: {s!r}"
    assert re.search(r"unscoped|does not scope|no scope", s), f"a stated read scope is narrowed too: {s!r}"
    assert not re.search(r"\b(every|all) (reads?|lists?)\b", s), f"the default narrows every read: {s!r}"
