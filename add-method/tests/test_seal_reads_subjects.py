"""The seal is found by commit subject (.add/tasks/seal-reads-subjects.md).

`git log --grep` also searches commit bodies, so a later commit that only mentioned `freeze(<slug>)`
became the seal. The commands below are extracted from the shipped files and run as written.
"""
import random
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
REFS = ("SKILL.md", "references/explore.md")


def _command(name: str) -> str:
    text = " ".join((PKG / "skill" / "add" / name).read_text(encoding="utf-8").split())
    found = re.search(r"`(F=\$\(.*?HEAD -- [^`]*)`", text)
    assert found, f"{name} shows no seal command"
    return found[1].replace("` then `", " ").replace("<slug>", "t").replace("<check files>", "check.py")


class Repo:
    def __init__(self, path: Path):
        self.path = path
        (path / ".add/tasks").mkdir(parents=True)
        self._git("init", "-q")
        self.commit("draft", contract="0")

    def _git(self, *args: str) -> None:
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                       cwd=self.path, check=True, capture_output=True)

    def commit(self, subject: str, body: str = "", contract: str | None = None) -> None:
        if contract is not None:
            (self.path / ".add/tasks/t.md").write_text(contract)
            (self.path / "check.py").write_text(contract)
        self._git("add", "-A")
        self._git("commit", "-q", "--allow-empty", "-m", subject, *(["-m", body] if body else []))

    def passes(self, command: str) -> bool:
        return subprocess.run(["bash", "-c", command], cwd=self.path,
                              capture_output=True).returncode == 0


@pytest.mark.parametrize("name", REFS)
@pytest.mark.parametrize("subject,body", [
    ("build: code", "as agreed in freeze(t): goal"),
    ("build: code", "freeze(t): goal"),
    ("build: after freeze(t): goal", ""),
    ("unfreeze(t): x", ""),
    ("freeze(t2): another task", ""),
])
def test_a_mention_is_not_a_freeze(tmp_path, name, subject, body):
    command = _command(name)
    repo = Repo(tmp_path)
    repo.commit(subject, body)
    assert not repo.passes(command), "a mention counted as a freeze"
    repo.commit("freeze(t): goal", contract="1")
    assert repo.passes(command)
    repo.commit(subject, body, contract="weakened")
    assert not repo.passes(command), "a mention moved the seal past a silent edit"


def _history(rng: random.Random) -> list[tuple[str, str, str]]:
    return [(rng.choice(["freeze", "refreeze", "silent", "build"]), str(rng.randint(1, 3)),
             rng.choice(["", "per freeze(t): contract"])) for _ in range(rng.randint(1, 5))]


def _model_accepts(history) -> bool:
    now, signed = "0", None
    for kind, value, _ in history:
        now = now if kind == "build" else value
        signed = now if kind in ("freeze", "refreeze") else signed
    return signed == now


def _replay(path: Path, history) -> Repo:
    path.mkdir()
    repo = Repo(path)
    for kind, value, body in history:
        repo.commit(f"{kind}(t): x" if "freeze" in kind else "build: x", body,
                    None if kind == "build" else value)
    return repo


def test_the_command_agrees_with_the_model_on_random_histories(tmp_path):
    command, rng = _command("SKILL.md"), random.Random(7)
    histories = [_history(rng) for _ in range(40)]
    expected = [_model_accepts(h) for h in histories]
    assert 5 <= sum(expected) <= 35, "the sample must hold both outcomes"
    with ThreadPoolExecutor(4) as pool:
        actual = list(pool.map(lambda i: _replay(tmp_path / str(i), histories[i]).passes(command),
                               range(len(histories))))
    wrong = [h for h, want, got in zip(histories, expected, actual) if want != got]
    assert not wrong, f"{len(wrong)} disagree, e.g. {min(wrong, key=len)}"


def test_no_page_finds_the_seal_by_grep():
    pages = [p for d in ("skill", "src/add_method/_bundled/skill", "docs") for p in (PKG / d).rglob("*")
             if p.suffix in (".md", ".html")] + [PKG / "BEYOND-CODE.md", PKG / "GETTING-STARTED.md"]
    stale = [p.name for p in pages if re.search(r"--grep='\^?(re)?freeze\(", p.read_text(encoding="utf-8"))]
    assert not stale, stale
