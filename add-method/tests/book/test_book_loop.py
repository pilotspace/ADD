"""The book teaches the loop the skill runs (.add/tasks/book-six-beats.md)."""
import re
from pathlib import Path

PKG = Path(__file__).resolve().parents[2]
DOCS = PKG / "docs"
BEATS = ("Frame", "Direct", "Seal", "Build", "Prove", "Ship")
HISTORY = {"20-whats-new-in-4.md"}
OLD = re.compile(
    r"three[- ]beats?|three beat|Direction\**\s*(→|->)[^\n]{0,60}Build[^\n]{0,60}Verify", re.I)


def read(name: str) -> str:
    return (DOCS / name).read_text(encoding="utf-8")


def test_the_loop_chapter_names_six_beats_and_tiers():
    flow = read("02-the-flow.md")
    assert "Frame → Direct → Seal → Build → Prove → Ship" in flow
    for word in BEATS + ("T0", "T1", "T2"):
        assert word in flow, word


def test_the_seal_script_and_new_fields_are_documented():
    commits = read("13-files-and-commits.md")
    for command in ("freeze", "refreeze", "check", "prove", "verify", "audit"):
        assert f"$S {command}" in commits, command
    assert "seal.sh" in commits
    assert "gates:" in read("12-bundle-format.md") and "trust:" in read("12-bundle-format.md")
    assert "$S prove" in read("05-verify.md")


def test_the_book_says_which_version_it_describes():
    for name in ("README.md", "02-the-flow.md"):
        assert "describes ADD 5.0" in read(name) and "4.1" in read(name), name


def test_no_current_page_teaches_three_beats():
    pages = [p for p in DOCS.glob("*.md") if p.name not in HISTORY]
    pages += [PKG / n for n in ("README.md", "GETTING-STARTED.md", "BEYOND-CODE.md",
                                "package.json", ".claude-plugin/plugin.json")]
    pages += [PKG.parent / "README.md", PKG.parent / "mkdocs.yml"]
    bad = [f"{p.name}: {m.group(0)}" for p in pages for m in OLD.finditer(p.read_text(encoding="utf-8"))]
    assert not bad, bad
