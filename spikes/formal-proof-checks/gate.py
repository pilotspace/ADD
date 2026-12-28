#!/usr/bin/env python3
"""Proof gate for an ADD `proof` check kind (spike — throwaway, not shipped).

A proof check is green only when all five hold, in order:
  1. seal     — every file except the build-owned ones is identical to the freeze commit, with none
                added, and nothing tracked is uncommitted;
  2. source   — no build-owned file switches off the kernel (`debug.skipKernelTC`);
  3. build    — `lake build` succeeds in a fresh directory assembled from the freeze commit plus the
                committed build-owned files, so no other file can reach it;
  4. audit    — the sealed Audit.lean binds each proof to exactly its sealed statement and finds
                no axiom outside {propext, Classical.choice, Quot.sound};
  5. kernel   — `leanchecker` replays the project's modules through the kernel. This is the only
                gate that catches a declaration added without it.

It stops shortcuts, not hostile code: Lean files run code while they compile.

Usage: gate.py <lean-project-dir> <freeze-sha> [root module, default AddProof]     exit 0 = green, 1 = red (reason on stderr)
"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

BUILD_OWNED = ("Impl.lean", "Proofs.lean")   # inside the project's root module
KERNEL_OFF = "debug.skipKernelTC"
LEAN_BIN = Path(os.environ.get("LEAN_HOME", "/opt/lean4")) / "bin"


@dataclass
class Result:
    green: bool
    stage: str
    reason: str = ""
    checks: list[dict] = field(default_factory=list)


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "PATH": f"{LEAN_BIN}:{os.environ.get('PATH', '')}"}
    return subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True, check=False)


def _git(project: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=project, capture_output=True, check=True).stdout


def _changed(project: Path, *revs: str) -> set[str]:
    out = _git(project, "diff", "--name-only", "--no-renames", "--relative", "-z", *revs)
    return {name for name in out.decode().split("\0") if name}


def gate(project: Path, freeze: str, root: str = "AddProof") -> Result:
    owned = [f"{root}/{name}" for name in BUILD_OWNED]
    # 1 · seal: the build may change only what it owns, and only committed content is judged
    try:
        broken = _changed(project, freeze, "HEAD") - set(owned) | _changed(project, "HEAD")
    except subprocess.CalledProcessError as e:
        return Result(False, "seal", f"git diff failed: {e.stderr.decode().strip()}")
    if broken:
        return Result(False, "seal", f"changed or added since the freeze, or uncommitted: {sorted(broken)}")

    with tempfile.TemporaryDirectory(prefix="proof-gate-") as tmp:
        tree = Path(tmp)
        with tarfile.open(fileobj=io.BytesIO(_git(project, "archive", freeze))) as sealed:
            sealed.extractall(tree, filter="data")
        for name in owned:
            (tree / name).write_bytes(_git(project, "show", f"HEAD:./{name}"))
        return _judge(tree, root, owned)


def _judge(tree: Path, root: str, owned: list[str]) -> Result:
    # 2 · source: the kernel stays on
    for name in owned:
        if KERNEL_OFF in (tree / name).read_text(encoding="utf-8"):
            return Result(False, "source", f"{name} turns the kernel off")

    # 3 · build
    build = _run(["lake", "build"], tree)
    if build.returncode != 0:
        return Result(False, "build", build.stdout[-2000:] + build.stderr[-2000:])

    # 4 · audit (sealed): statement binding + axiom allowlist
    audit = _run(["lake", "env", "lean", "--run", "Audit.lean"], tree)
    checks = [json.loads(line) for line in audit.stdout.splitlines() if line.startswith("{")]
    bad = [c for c in checks if not c["ok"]]
    if audit.returncode != 0 or bad or not checks:
        why = "; ".join(f"{c['check']}: {c['why']} {c.get('axioms', '')}" for c in bad)
        return Result(False, "audit", why or audit.stderr.strip(), checks)

    # 5 · kernel replay of every module under the root, on top of the installed Lean library
    replay = _run(["lake", "env", "leanchecker", root], tree)
    if replay.returncode != 0:
        return Result(False, "kernel", replay.stdout[-2000:] + replay.stderr[-2000:], checks)

    return Result(True, "green", "", checks)


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print(__doc__, file=sys.stderr)
        return 2
    result = gate(Path(argv[1]).resolve(), *argv[2:])
    for c in result.checks:
        print(json.dumps(c))
    print(f"{'GREEN' if result.green else 'RED'} · stage={result.stage}"
          + (f" · {result.reason}" if result.reason else ""), file=sys.stderr)
    return 0 if result.green else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
