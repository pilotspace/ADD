"""Each refreeze says whether the contract got weaker (.add/tasks/refreeze-direction.md)."""
import re
import subprocess
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
TEXT = (PKG / "skill" / "add" / "SKILL.md").read_text(encoding="utf-8")
SUBJECT = "`refreeze(<slug>): keeps|weakens — <why>`"


def _flat(text: str) -> str:
    return " ".join(text.split())


def test_build_asks_for_the_label_and_unsure_is_weakens():
    build = _flat(TEXT.split("### 2 · Build", 1)[1].split("### 3 · Verify", 1)[0])
    assert SUBJECT in build
    assert "still refuse every build they refused before" in build, "keeps has no definition"
    assert "unsure is `weakens`" in build
    for page in ("04-build.md", "13-files-and-commits.md"):
        assert "weakens" in (PKG / "docs" / page).read_text(encoding="utf-8"), page


def test_the_report_leads_with_weakened_contracts():
    report = _flat(TEXT.split("## Report", 1)[1].split("\n## ", 1)[0])
    assert "`weakens`" in report.split("then per task", 1)[0], "a weakened contract does not lead the report"


def test_the_seal_lookup_finds_a_labelled_refreeze(tmp_path):
    grep = re.search(r"git log -1 --format=%H --grep='([^']+)'", TEXT).group(1).replace("<slug>", "demo")

    def git(*args):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
                              cwd=tmp_path, check=True, capture_output=True, text=True).stdout.strip()

    git("init", "-q")
    for subject in ("freeze(demo): goal", SUBJECT.strip("`").replace("<slug>", "demo").replace("keeps|", ""), "build"):
        git("commit", "-q", "--allow-empty", "-m", subject)
    found = git("log", "-1", "--format=%s", f"--grep={grep}")
    assert found.startswith("refreeze(demo): weakens"), found
