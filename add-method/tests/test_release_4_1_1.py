"""4.1.1 is declared and its changelog entry names the three fixes (.add/tasks/patch-4-1-1.md)."""
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]


def test_4_1_1_is_declared_and_described():
    log = (PKG / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "## [4.1.1]" in log
    entry = log.split("## [4.1.1]", 1)[1].split("\n## [", 1)[0]
    for fix in ("Re-running the installer keeps your text", "seal check", "Claude Desktop"):
        assert fix in entry, f"the 4.1.1 entry does not name: {fix}"
    if "## [4.1.2]" not in log:
        version = (PKG / "pyproject.toml").read_text(encoding="utf-8")
        assert 'version = "4.1.1"' in version
