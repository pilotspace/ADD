"""The seal check cannot pass without a freeze (.add/tasks/seal-needs-a-freeze.md).

The shipped command is extracted from SKILL.md and run as written in throwaway git repos, so the
check covers what the model actually runs, not a paraphrase of it.
"""
import re
import subprocess
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
SKILL = PKG / "skill" / "add" / "SKILL.md"
EXPLORE = PKG / "skill" / "add" / "references" / "explore.md"


def _flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def _between(flat: str, start: str, end: str) -> str:
    return flat.split(start, 1)[1].split(end, 1)[0]


def _step(n: int) -> str:
    verify = _between(_flat(SKILL), "### 3 · Verify", "## Milestones")
    return _between(verify, f"{n}. **", f"{n + 1}. **" if n < 6 else "Set `status: done`")


def _seal_command(slug: str, check_file: str) -> str:
    spans = re.findall(r"`([^`]+)`", _step(1))
    cmd = " ".join(s for s in spans if "git" in s or "test -n" in s)
    return cmd.replace("<slug>", slug).replace("<check files>", check_file)


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                   cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / ".add" / "tasks").mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / ".add/tasks/t.md").write_text("contract v1\n")
    (tmp_path / "tests/test_t.py").write_text("check v1\n")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "direction draft")
    return tmp_path


def _seal(repo: Path, slug: str = "t") -> int:
    return subprocess.run(["bash", "-c", _seal_command(slug, "tests/test_t.py")], cwd=repo,
                          capture_output=True).returncode


def _commit(repo: Path, msg: str, **files: str) -> None:
    for rel, text in files.items():
        (repo / rel.replace("__", "/").replace("_md", ".md").replace("_py", ".py")).write_text(text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", msg)


def test_seal_command_needs_a_freeze(repo):
    assert _seal(repo) != 0, "no freeze(t) commit exists, yet the seal passed"
    _commit(repo, "freeze(t): goal", **{".add__tasks__t_md": "contract v2\n"})
    assert _seal(repo, slug="tt") != 0, "a mistyped slug finds no freeze, yet the seal passed"


def test_seal_command_passes_an_untouched_seal_and_counts_from_refreeze(repo):
    _commit(repo, "freeze(t): goal", **{".add__tasks__t_md": "contract v2\n"})
    _commit(repo, "build: code", **{"code_py": "x = 1\n"})
    assert _seal(repo) == 0, "nothing sealed changed, yet the seal failed"
    _commit(repo, "refreeze(t): C1 aimed wrong", **{"tests__test_t_py": "check v2\n"})
    _commit(repo, "build: more code", **{"code_py": "x = 2\n"})
    assert _seal(repo) == 0, "the seal must count from the latest refreeze"


def test_seal_command_fails_a_silent_edit(repo):
    _commit(repo, "freeze(t): goal", **{".add__tasks__t_md": "contract v2\n"})
    _commit(repo, "build: easier check", **{"tests__test_t_py": "check weakened\n"})
    assert _seal(repo) != 0, "a sealed check changed without refreeze, yet the seal passed"


def test_broken_seal_is_a_hard_stop():
    step1 = _step(1)
    assert "No freeze" in step1 and "HARD-STOP" in step1, step1


def test_red_check_and_broken_consumer_go_back_to_build():
    assert "back to Build" in _step(2), _step(2)
    assert "back to Build" in _step(3) and "blocks PASS" not in _step(3), _step(3)


def test_verdicts_have_a_precedence():
    assert "HARD-STOP outranks RISK-ACCEPTED, which outranks PASS" in _step(6), _step(6)


def test_explore_seal_needs_a_freeze():
    seal = _between(_flat(EXPLORE), "Seal intact:", "Every question")
    assert 'test -n "$F"' in seal and "--exit-code" in seal, seal


def test_the_book_teaches_the_freeze_must_exist_command():
    book = sorted((PKG / "docs").glob("*.md")) + [PKG / "BEYOND-CODE.md"]
    stale = []
    for page in book:
        text = page.read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), 1):
            if "git diff" in line and "HEAD" in line and ("$F" in line or "<freeze>" in line) \
                    and "--exit-code" not in line:
                stale.append(f"{page.name}:{n}")
        if "git diff $F" in text.replace("--exit-code ", "") and 'test -n "$F"' not in text:
            stale.append(f"{page.name}: sets F but never tests it")
    assert not stale, stale
