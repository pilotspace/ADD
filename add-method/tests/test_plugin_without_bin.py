"""The plugin folder ships no bin/ — claude.ai and Claude Desktop refuse a plugin that has one.

The marketplace entry points at add-method/, which is also the npm package. So the npm launcher
must live somewhere other than bin/, and `npx @pilotspace/add` must still find it.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
REPO = PKG.parent
NODE = shutil.which("node")
NPM = shutil.which("npm")


def _plugin_root() -> Path:
    market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    entry = next(p for p in market["plugins"] if p["name"] == "add")
    return (REPO / entry["source"]).resolve()


def _launcher() -> str:
    return json.loads((PKG / "package.json").read_text(encoding="utf-8"))["bin"]["add"]


def test_the_plugin_folder_has_no_bin_dir():
    root = _plugin_root()
    assert (root / ".claude-plugin" / "plugin.json").is_file()
    assert not (root / "bin").exists(), "claude.ai refuses a plugin with files in bin/"


@pytest.mark.skipif(NODE is None, reason="node is not on PATH")
def test_the_npm_command_points_at_a_launcher_that_installs(tmp_path):
    launcher = _launcher()
    assert not launcher.startswith(("bin/", "./bin/")), launcher
    assert (PKG / launcher).is_file(), f"package.json names a missing launcher: {launcher}"
    lock = json.loads((PKG / "package-lock.json").read_text(encoding="utf-8"))
    assert lock["packages"][""]["bin"]["add"] == launcher

    project, home = tmp_path / "project", tmp_path / "home"
    project.mkdir()
    home.mkdir()
    env = {**os.environ, "HOME": str(home)}
    env.pop("ADD_HOME", None)
    env.pop("XDG_DATA_HOME", None)
    done = subprocess.run([NODE, str(PKG / launcher), "init"], cwd=str(project), env=env,
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr
    installed = project / ".claude" / "skills" / "add" / "SKILL.md"
    assert installed.read_bytes() == (PKG / "skill" / "add" / "SKILL.md").read_bytes()


@pytest.mark.skipif(NPM is None, reason="npm is not on PATH")
def test_the_packed_tarball_carries_the_launcher(tmp_path):
    done = subprocess.run([NPM, "pack", "--dry-run", "--json", "--ignore-scripts"], cwd=str(PKG),
                          env={**os.environ, "npm_config_cache": str(tmp_path / "cache")},
                          capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr
    packed = {f["path"] for f in json.loads(done.stdout)[0]["files"]}
    assert _launcher() in packed, "the tarball omits the launcher"
    assert not [p for p in packed if p.startswith("bin/")], "the tarball still ships bin/"
