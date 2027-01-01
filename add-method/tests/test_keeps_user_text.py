"""Re-running the installer keeps the user's text (.add/tasks/patch-4-1-1.md).

`_model` is a second, line-by-line reading of the rule, independent of the installers' pattern. Both
real installers must agree with it on every file of up to five lines.
"""
import itertools
import json
import subprocess

import pytest

from test_npm_pip_parity import NODE, PKG, TWINS, _installer, both, needs_node, same

OLD_BEGIN = "<!-- ADD:BEGIN — managed by `add.py sync-guidelines`; do not edit inside -->"
END = "<!-- ADD:END -->"
BLOCK = _installer._pointer_block()
MENTION = "edit outside `<!-- ADD:BEGIN` and `<!-- ADD:END -->` please"
LINES = {"B": OLD_BEGIN, "E": END, "T": "my rule", "M": MENTION, "C": BLOCK}

# Runs the unexported writePointer on every file named in argv[2] (a JSON list).
NODE_REPLAY = """
const fs = require("fs"), path = require("path"), file = process.argv[1];
const src = fs.readFileSync(file, "utf8").replace(/^#!.*/, "") + "\\nmodule.exports.writePointer = writePointer;";
const m = { exports: {} };
new Function("require", "module", "exports", "__dirname", src)(require, m, m.exports, path.dirname(file));
for (const f of JSON.parse(fs.readFileSync(process.argv[2], "utf8"))) m.exports.writePointer(f);
"""


def _model(text: str) -> str:
    """Replace the last begin..end pair of marker lines that has no marker line between; else append."""
    lines = text.split("\n")
    opened, last = None, None
    for i, line in enumerate(lines):
        bare = line.removeprefix("\ufeff")
        if bare.startswith("<!-- ADD:BEGIN"):
            opened = i
        elif bare.startswith(END):
            if opened is not None:
                last = (opened, i)
            opened = None
    if last is None:
        if not text.strip(" \t\r\n"):
            return BLOCK + "\n"
        return text.rstrip("\n") + "\n\n" + BLOCK + "\n"
    begin, end = last
    bom = "\ufeff" if lines[begin].startswith("\ufeff") else ""
    tail = lines[end].removeprefix("\ufeff")[len(END):]
    return "\n".join(lines[:begin] + [bom + BLOCK + tail] + lines[end + 1:])


def _files():
    for n in range(6):
        for kinds in itertools.product(LINES, repeat=n):
            yield "".join(kinds)


@needs_node
@pytest.mark.parametrize("eol", ["\n", "\r\n"], ids=["lf", "crlf"])
@pytest.mark.parametrize("twin", TWINS)
def test_both_installers_match_the_line_model(tmp_path, twin, eol):
    names = list(_files())
    texts = ["".join(LINES[c] + eol for c in name) for name in names]
    files = [tmp_path / f"{i}.md" for i in range(len(names))]
    for f, text in zip(files, texts):
        f.write_bytes(text.encode())
    want = [_model(t) for t in texts]
    for attempt in ("first run", "second run"):
        if twin == "pip":
            for f in files:
                _installer._write_pointer(f)
        else:
            (tmp_path / "files.json").write_text(json.dumps([str(f) for f in files]))
            subprocess.run([NODE, "-e", NODE_REPLAY, str(PKG / "npm" / "cli.js"), str(tmp_path / "files.json")],
                           check=True, capture_output=True, timeout=120)
        wrong = [n for n, w, f in zip(names, want, files) if f.read_bytes().decode() != w]
        assert not wrong, f"{attempt}: {len(wrong)} of {len(names)} files differ, e.g. {wrong[:5]}"


@needs_node
@pytest.mark.parametrize("before,after", [
    ("mine\n", f"\nkeep 1\n{END}\nkeep 2\n"),
    ("mine\n", f"\nkeep 1: {MENTION}\nkeep 2\n"),
    (f"{OLD_BEGIN}\nkeep 0\n", "\nkeep 1\n"),
    ("\ufeff", "\nkeep 1\n"),
], ids=["stray-end-marker", "prose-names-both-markers", "stray-begin-marker", "byte-order-mark"])
def test_a_rerun_keeps_the_users_text(tmp_path, before, after):
    old = f"{OLD_BEGIN}\nstale\n{END}"
    results = both(tmp_path, [], lambda p: (p / "CLAUDE.md").write_bytes((before + old + after).encode()))
    same(results)
    for project, proc in results.values():
        assert proc.returncode == 0, proc.stderr
        assert (project / "CLAUDE.md").read_bytes().decode() == before + BLOCK + after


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
