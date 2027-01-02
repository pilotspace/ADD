"""5.0.0 is declared, described and documented (.add/tasks/release-5-0.md)."""
import json
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]


def read(rel: str) -> str:
    return (PKG / rel).read_text(encoding="utf-8")


def test_5_0_0_is_declared():
    assert 'version = "5.0.0"' in read("pyproject.toml")
    assert '__version__ = "5.0.0"' in read("src/add_method/__init__.py")
    for manifest in ("package.json", "package-lock.json", ".claude-plugin/plugin.json"):
        assert json.loads(read(manifest))["version"] == "5.0.0", manifest
    assert 'version: "5.0.0"' in read("skill/add/SKILL.md")


def test_the_changelog_tells_a_4_x_user_what_changes():
    entry = read("CHANGELOG.md").split("## [5.0.0]", 1)[1].split("\n## [", 1)[0]
    for needed in ("seal.sh", "Frame → Direct → Seal → Build → Prove → Ship", "gates:", "Upgrad",
                   "Re-running the installer keeps your text", "seal check", "Claude Desktop",
                   "no accuracy gain"):
        assert needed in entry, needed


def test_the_book_has_a_migration_page():
    page = read("docs/21-whats-new-in-5.md")
    for needed in ("LEGACY", "update", "seal.sh"):
        assert needed in page, needed
    assert "21-whats-new-in-5.md" in (PKG.parent / "mkdocs.yml").read_text(encoding="utf-8")
    assert "21-whats-new-in-5.md" in read("docs/README.md")
