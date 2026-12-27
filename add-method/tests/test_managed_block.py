"""Re-running the installer keeps the user's text (.add/tasks/keep-user-text.md).

managed_block_vectors.txt holds the answers of a Lean model proved to keep every line outside the
block (proofs/managed-block/), for every file of up to five lines. They are replayed here on the
real Python and JS functions, so no Lean is needed.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from test_npm_pip_parity import NODE, PKG, TWINS, _installer, both, needs_node, run, same

VECTORS = Path(__file__).with_name("managed_block_vectors.txt")
MODEL = PKG.parent / "proofs" / "managed-block"
LAKE = shutil.which("lake") or shutil.which("lake", path=os.environ.get("LEAN_HOME", "/opt/lean4") + "/bin")

OLD_BEGIN = "<!-- ADD:BEGIN — managed by `add.py sync-guidelines`; do not edit inside -->"
END = "<!-- ADD:END -->"
BLOCK = _installer._pointer_block()
MENTION = "edit outside `<!-- ADD:BEGIN` and `<!-- ADD:END -->` please"
LINES = {"B": OLD_BEGIN, "S": END, "T": "my rule", "M": MENTION, "N": BLOCK}

# Runs the unexported writePointer on every file named in argv[2] (a JSON list).
NODE_REPLAY = """
const fs = require("fs"), path = require("path"), file = process.argv[1];
const src = fs.readFileSync(file, "utf8").replace(/^#!.*/, "") + "\\nmodule.exports.writePointer = writePointer;";
const m = { exports: {} };
new Function("require", "module", "exports", "__dirname", src)(require, m, m.exports, path.dirname(file));
for (const f of JSON.parse(fs.readFileSync(process.argv[2], "utf8"))) m.exports.writePointer(f);
"""


def _cases(eol: str):
    for row in VECTORS.read_text(encoding="utf-8").splitlines():
        before, after = row.split(">")
        text = "".join(LINES[c] + eol for c in before)
        if after == before + "N":     # added at the end, after one blank line
            want = (text.rstrip("\n") + "\n\n" if text else "") + BLOCK + "\n"
        else:
            want = "".join(LINES[c] + eol for c in after)
        yield before, text, want


@needs_node
@pytest.mark.parametrize("eol", ["\n", "\r\n"], ids=["lf", "crlf"])
@pytest.mark.parametrize("twin", TWINS)
def test_both_installers_match_the_proved_model(tmp_path, twin, eol):
    cases = list(_cases(eol))
    assert len(cases) == 1 + 4 + 16 + 64 + 256 + 1024
    files = []
    for i, (_, text, _) in enumerate(cases):
        files.append(tmp_path / f"{i}.md")
        files[-1].write_bytes(text.encode())
    for attempt in ("first run", "second run"):
        if twin == "pip":
            for f in files:
                _installer._write_pointer(f)
        else:
            (tmp_path / "files.json").write_text(json.dumps([str(f) for f in files]))
            subprocess.run([NODE, "-e", NODE_REPLAY, str(PKG / "npm" / "cli.js"), str(tmp_path / "files.json")],
                           check=True, capture_output=True, timeout=60)
        wrong = [name for (name, _, want), f in zip(cases, files) if f.read_bytes().decode() != want]
        assert not wrong, f"{attempt}: {len(wrong)} of {len(cases)} files differ from the model, e.g. {wrong[:5]}"


@needs_node
@pytest.mark.parametrize("name,before,after", [
    ("stray end marker", "mine\n", f"\nkeep 1\n{END}\nkeep 2\n"),
    ("prose names both markers", "mine\n", f"\nkeep 1: {MENTION}\nkeep 2\n"),
    ("stray begin marker", f"{OLD_BEGIN}\nkeep 0\n", "\nkeep 1\n"),
    ("byte-order mark", "\ufeff", "\nkeep 1\n"),
], ids=lambda v: v.replace(" ", "-") if isinstance(v, str) and "\n" not in v and v.isascii() else "")
def test_a_rerun_keeps_the_users_text(tmp_path, name, before, after):
    old = f"{OLD_BEGIN}\nstale\n{END}"
    results = both(tmp_path, [], lambda p: (p / "CLAUDE.md").write_bytes((before + old + after).encode()))
    same(results)
    for project, proc in results.values():
        assert proc.returncode == 0, proc.stderr
        assert (project / "CLAUDE.md").read_bytes().decode() == before + BLOCK + after, name


@needs_node
def test_a_mention_in_an_optional_file_is_not_a_block(tmp_path):
    results = both(tmp_path, [], lambda p: (p / ".cursorrules").write_text(MENTION + "\n", encoding="utf-8"))
    same(results)
    for project, _ in results.values():
        assert (project / ".cursorrules").read_text(encoding="utf-8") == MENTION + "\n"


@needs_node
@pytest.mark.parametrize("text", ["", " \t\r\n\n", "\ufeff", "\x1c", "\x85", "\u00a0", "\x0b"], ids=ascii)
def test_blank_means_the_same_to_both(tmp_path, text):
    results = both(tmp_path, [], lambda p: (p / "CLAUDE.md").write_bytes(text.encode()))
    same(results)
    got = (results["pip"][0] / "CLAUDE.md").read_bytes().decode()
    assert got == (BLOCK + "\n" if not text.strip(" \t\r\n") else text + "\n\n" + BLOCK + "\n")


@pytest.mark.skipif(LAKE is None, reason="Lean 4 is not installed")
def test_the_vectors_come_from_the_model(tmp_path):
    project = tmp_path / "model"
    shutil.copytree(MODEL, project, ignore=shutil.ignore_patterns(".lake"))
    env = {**os.environ, "PATH": f"{Path(LAKE).parent}:{os.environ['PATH']}"}
    subprocess.run([LAKE, "build"], cwd=project, env=env, check=True, capture_output=True, timeout=100)
    printed = subprocess.run([LAKE, "env", "lean", "--run", "Vectors.lean"], cwd=project, env=env,
                             capture_output=True, text=True, timeout=100)
    assert printed.stdout == VECTORS.read_text(encoding="utf-8"), printed.stderr[-500:]
