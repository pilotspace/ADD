#!/usr/bin/env python3
"""Compare seal commands with the Lean model on random git histories (spike — throwaway).

Lean computes whether the contract the verifier reads is the signed one (contractOf = signedOf);
each shell command then runs in a real repo with the same history. A command that accepts where
the model says no is a false green.

Usage: oracle.py <built copy of lean/>        (needs `lake` on PATH)
"""
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DIFF = '; test -n "$F" && git diff --exit-code $F HEAD -- c'
COMMANDS = {
    "--grep lookup (before)": "F=$(git log -1 --format=%H --grep='freeze(t)')" + DIFF,
    "subject-only lookup": r"F=$(git log --format='%H %s' | grep -m1 -E '^[^ ]+ (re)?freeze\(t\):' | cut -d' ' -f1)" + DIFF,
}
KINDS = ("freeze", "refreeze", "silentEdit", "buildEdit")


def history(rng):
    return [(rng.choice(KINDS), rng.randint(1, 3), rng.random() < 0.4) for _ in range(rng.randint(1, 6))]


def replay(events):
    with tempfile.TemporaryDirectory() as d:
        def sh(cmd):
            return subprocess.run(["bash", "-c", cmd], cwd=d, capture_output=True).returncode
        sh("git init -q; git config user.name t; git config user.email t@example.invalid; "
           "echo 0 > c; git add c; git commit -qm draft")
        for kind, value, mention in events:
            if kind != "buildEdit":
                Path(d, "c").write_text(f"{value}\n")
            subject = f"{kind}(t): goal" if "freeze" in kind else "build: x"
            body = "-m 'per freeze(t): contract'" if mention and "freeze" not in kind else ""
            sh(f"git add c; git commit -q --allow-empty -m '{subject}' {body}")
        return [sh(cmd) == 0 for cmd in COMMANDS.values()]


def model(project, histories):
    def lean(events):
        return "[" + ", ".join(".buildEdit" if k == "buildEdit" else f".{k} {v}" for k, v, _ in events) + "]"
    source = ("import AddProof\nopen AddProof\ndef hs : List (List Event) := [" + ",\n".join(map(lean, histories))
              + "]\n#eval hs.map fun t => decide (contractOf t = signedOf t ∧ signedOf t ≠ none)\n")
    with tempfile.NamedTemporaryFile("w", suffix=".lean") as f:
        f.write(source)
        f.flush()
        out = subprocess.run(["lake", "env", "lean", f.name], cwd=project, capture_output=True, text=True).stdout
    answers = [a == "true" for a in re.findall(r"true|false", out)]
    assert len(answers) == len(histories), out[:500]
    return answers


def main():
    rng = random.Random(7)
    histories = [history(rng) for _ in range(150)]
    expected = model(sys.argv[1], histories)
    with ThreadPoolExecutor(4) as pool:
        actual = list(pool.map(replay, histories))
    for i, name in enumerate(COMMANDS):
        false_green = sum(a[i] and not e for a, e in zip(actual, expected))
        refused = sum(e and not a[i] for a, e in zip(actual, expected))
        print(f"{name}: {len(histories)} histories · false green {false_green} · wrongly refused {refused}")


if __name__ == "__main__":
    main()
