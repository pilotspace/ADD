"""Persona routing greps installed frontmatter; only references/personas.md names the index (task persona-routing)."""
import pathlib
import re
import shutil
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = ROOT / "skill" / "add" / "SKILL.md"
PERSONAS = ROOT / "personas"


def _section() -> str:
    text = SKILL.read_text()
    return text[text.index("## Personas"):text.index("## Non-negotiable")]


def _route_cmd() -> str:
    cmds = [c for c in re.findall(r"`([^`]+)`", _section())
            if c.startswith("grep ") and ".add/personas/" in c]
    assert len(cmds) == 1, f"want one routing grep over .add/personas/, got {cmds}"
    return cmds[0]


def _run(cmd: str, cwd: pathlib.Path) -> str:
    return subprocess.run(["bash", "-c", cmd], cwd=cwd, capture_output=True, text=True).stdout


def test_route_command_lists_installed_personas(tmp_path):
    shutil.copytree(PERSONAS, tmp_path / ".add" / "personas")
    out = _run(_route_cmd(), tmp_path).splitlines()
    files = sorted(PERSONAS.glob("*.md"))
    assert files
    for p in files:
        mine = [line for line in out if line.startswith(f".add/personas/{p.name}:")]
        assert any("covers-risks:" in line for line in mine), f"{p.name}: no covers-risks line"
        assert any("flow:" in line for line in mine), f"{p.name}: no flow line"
    # frontmatter fields only, never the persona bodies
    assert len(out) <= 4 * len(files), f"{len(out)} lines: the command prints more than frontmatter"


def test_route_command_prints_nothing_without_personas(tmp_path):
    (tmp_path / ".add").mkdir()
    assert _run(_route_cmd(), tmp_path).strip() == ""


def test_skill_never_names_the_index():
    """A concrete index path in SKILL.md gets read at orient, whatever guards it (LOG, v1 and v2)."""
    text = SKILL.read_text()
    assert "personas-index" not in text, "SKILL.md still names the persona index"
    flat = " ".join(_section().split())
    assert "None in the project" not in flat
    i = flat.index("`references/personas.md`")
    start = max(flat.rfind(". ", 0, i), flat.rfind(": ", 0, i), 0)
    assert "prints nothing" in flat[start:i], flat[start:i + 40]


def test_reference_names_the_index_only_when_the_grep_prints_nothing():
    ref = " ".join((SKILL.parent / "references" / "personas.md").read_text().split())
    hits = [m.start() for m in re.finditer(r"`\.add/personas-index/use-when\.md`", ref)]
    assert hits, "references/personas.md lacks the installed index path"
    for i in hits:
        start = max(ref.rfind(". ", 0, i), ref.rfind(": ", 0, i), 0)
        assert "prints nothing" in ref[start:i], ref[start:i + 40]
