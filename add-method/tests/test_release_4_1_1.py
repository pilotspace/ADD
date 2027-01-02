"""4.1.1 is declared and its changelog entry names the three fixes (.add/tasks/patch-4-1-1.md)."""
import importlib.util
import io
import json
import shutil
import tarfile
from pathlib import Path

import pytest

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


def _tarball(path: Path, launcher: str, ship_it: bool = True) -> Path:
    manifest = {"name": "@pilotspace/add", "version": "0.0.1", "bin": {"add": launcher}}
    files = {"package/package.json": json.dumps(manifest)}
    if ship_it:
        files["package/" + launcher] = "#!/usr/bin/env node\n"
    with tarfile.open(path, "w:gz") as archive:
        for name, text in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(text.encode())
            archive.addfile(info, io.BytesIO(text.encode()))
    return path


@pytest.mark.skipif(shutil.which("npm") is None, reason="npm is not on PATH")
def test_the_release_gate_finds_either_launcher(tmp_path):
    spec = importlib.util.spec_from_file_location("smoke", PKG / "scripts" / "candidate_artifact_smoke.py")
    smoke = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(smoke)
    for i, rel in enumerate(("bin/cli.js", "npm/cli.js")):       # 4.1.0, then 4.1.1
        found = smoke.installed_npm(tmp_path / str(i), _tarball(tmp_path / f"{i}.tgz", rel), {"commands": []}, "upgrade")
        assert found.is_file() and found.as_posix().endswith(rel)
    with pytest.raises(smoke.Refusal):
        smoke.installed_npm(tmp_path / "gone", _tarball(tmp_path / "gone.tgz", "npm/cli.js", False),
                            {"commands": []}, "upgrade")
