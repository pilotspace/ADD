"""The default arms of the hard pilot must name commits that exist."""
import pathlib
import subprocess
import sys

import pytest

HARD = pathlib.Path(__file__).resolve().parents[1] / "hard"
sys.path.insert(0, str(HARD))
import run  # noqa: E402


def git(*args):
    return subprocess.run(["git", "-C", str(HARD), *args], capture_output=True, text=True)


def test_every_default_arm_names_a_commit():
    if git("rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        pytest.skip("a shallow clone may not hold the released commit")
    for arm in run.ARMS:
        name, ref = arm.split("=", 1)
        assert git("rev-parse", "-q", "--verify", f"{ref}^{{commit}}").returncode == 0, (name, ref)
