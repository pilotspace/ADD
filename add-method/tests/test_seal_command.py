"""The seal check needs a real freeze (.add/tasks/patch-4-1-1.md).

The shipped commands are extracted from the skill and run as written in throwaway git repos.
`git log --grep` also searches commit bodies, so only a commit subject may be the seal.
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
    return re.sub(r"`,? then `", "; ", found[1]).replace("<slug>", "t").replace("<check files>", "check.py")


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



def _seal_repo(path: Path) -> Repo:
    path.mkdir()
    return Repo(path)


@pytest.mark.parametrize("name", REFS)
def test_seal_command_needs_a_freeze(tmp_path, name):
    repo = _seal_repo(tmp_path / "r")
    assert not repo.passes(_command(name)), "no freeze(t) commit exists, yet the seal passed"
    repo.commit("freeze(t): goal", contract="1")
    mistyped = _command(name).replace("(t\\)", "(tt\\)")
    assert mistyped != _command(name) and not repo.passes(mistyped), "a mistyped slug passed"


@pytest.mark.parametrize("name", REFS)
def test_passes_an_untouched_seal_and_counts_from_refreeze(tmp_path, name):
    repo = _seal_repo(tmp_path / "r")
    repo.commit("freeze(t): goal", contract="1")
    repo.commit("build: code")
    assert repo.passes(_command(name)), "nothing sealed changed, yet the seal failed"
    repo.commit("refreeze(t): C1 aimed wrong", contract="2")
    repo.commit("build: more code")
    assert repo.passes(_command(name)), "the seal must count from the latest refreeze"


@pytest.mark.parametrize("name", REFS)
def test_fails_a_silent_edit(tmp_path, name):
    repo = _seal_repo(tmp_path / "r")
    repo.commit("freeze(t): goal", contract="1")
    repo.commit("build: easier check", contract="weakened")
    assert not repo.passes(_command(name)), "a sealed check changed without refreeze, yet it passed"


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


def test_agrees_with_the_model_on_random_histories(tmp_path):
    command, rng = _command("SKILL.md"), random.Random(7)
    histories = [_history(rng) for _ in range(40)]
    expected = [_model_accepts(h) for h in histories]
    assert 5 <= sum(expected) <= 35, "the sample must hold both outcomes"
    with ThreadPoolExecutor(4) as pool:
        actual = list(pool.map(lambda i: _replay(tmp_path / str(i), histories[i]).passes(command),
                               range(len(histories))))
    wrong = [h for h, want, got in zip(histories, expected, actual) if want != got]
    assert not wrong, f"{len(wrong)} disagree, e.g. {min(wrong, key=len)}"


def test_broken_seal_is_a_hard_stop():
    flat = " ".join((PKG / "skill" / "add" / "SKILL.md").read_text(encoding="utf-8").split())
    step1 = flat.split("### 3 · Verify", 1)[1].split("1. **", 1)[1].split("2. **", 1)[0]
    assert "No freeze" in step1 and "HARD-STOP" in step1, step1


def test_every_page_teaches_the_new_command():
    pages = [p for d in ("skill", "src/add_method/_bundled/skill", "docs") for p in (PKG / d).rglob("*")
             if p.suffix in (".md", ".html")]
    pages += [PKG / "BEYOND-CODE.md", PKG / "GETTING-STARTED.md"]
    stale = []
    for page in pages:
        text = page.read_text(encoding="utf-8")
        if re.search(r"--grep='\^?(re)?freeze\(", text):
            stale.append(f"{page.name}: looks the seal up with --grep")
        for n, line in enumerate(text.splitlines(), 1):
            if "git diff" in line and "HEAD" in line and ("$F" in line or "<freeze>" in line) \
                    and "--exit-code" not in line:
                stale.append(f"{page.name}:{n}")
        if "git diff $F" in text.replace("--exit-code ", "") and 'test -n "$F"' not in text:
            stale.append(f"{page.name}: sets F but never tests it")
    assert not stale, stale
