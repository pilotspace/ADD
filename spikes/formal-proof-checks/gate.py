#!/usr/bin/env python3
"""Proof gate for an ADD `proof` check kind (spike — throwaway, not shipped).

A proof check is green only when all five hold, in order:
  1. seal     — the sealed files (statements, vocabulary, audit, build config) are byte-identical
                to the freeze commit, committed and in the working tree;
  2. source   — no build-owned file switches off the kernel (`debug.skipKernelTC`);
  3. build    — `lake build` succeeds;
  4. audit    — the sealed Audit.lean binds each proof to exactly its sealed statement and finds
                no axiom outside {propext, Classical.choice, Quot.sound} (so no sorryAx, no
                native_decide's minted axioms, no axiom the build declared);
  5. kernel   — `leanchecker --fresh` replays every declaration through a fresh kernel.

Usage: gate.py <lean-project-dir> <freeze-sha>     exit 0 = green, 1 = red (reason on stderr)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

SEALED = ("lakefile.toml", "lean-toolchain", "AddProof.lean", "AddProof/Spec.lean",
          "AddProof/Contract.lean", "Audit.lean")
BUILD_OWNED_GLOB = "AddProof/**/*.lean"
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


def gate(project: Path, freeze: str) -> Result:
    # 1 · seal: committed history and the working tree
    diff = _run(["git", "diff", "--name-only", freeze, "--", *SEALED], project)
    if diff.returncode != 0:
        return Result(False, "seal", f"git diff failed: {diff.stderr.strip()}")
    if changed := diff.stdout.split():
        return Result(False, "seal", f"sealed files changed since freeze: {changed}")

    # 2 · source: the kernel stays on
    for path in sorted(project.glob(BUILD_OWNED_GLOB)) + [project / "AddProof.lean"]:
        if KERNEL_OFF in path.read_text(encoding="utf-8"):
            return Result(False, "source", f"{path.relative_to(project)} turns the kernel off")

    # 3 · build
    build = _run(["lake", "build"], project)
    if build.returncode != 0:
        return Result(False, "build", build.stdout[-2000:] + build.stderr[-2000:])

    # 4 · audit (sealed): statement binding + axiom allowlist
    audit = _run(["lake", "env", "lean", "--run", "Audit.lean"], project)
    checks = [json.loads(line) for line in audit.stdout.splitlines() if line.startswith("{")]
    bad = [c for c in checks if not c["ok"]]
    if audit.returncode != 0 or bad or not checks:
        why = "; ".join(f"{c['check']}: {c['why']} {c.get('axioms', '')}" for c in bad)
        return Result(False, "audit", why or audit.stderr.strip(), checks)

    # 5 · kernel replay, independent of the elaborator that built the proofs
    replay = _run(["lake", "env", "leanchecker", "--fresh", "AddProof"], project)
    if replay.returncode != 0:
        return Result(False, "kernel", replay.stdout[-2000:] + replay.stderr[-2000:], checks)

    return Result(True, "green", "", checks)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    result = gate(Path(argv[1]).resolve(), argv[2])
    for c in result.checks:
        print(json.dumps(c))
    print(f"{'GREEN' if result.green else 'RED'} · stage={result.stage}"
          + (f" · {result.reason}" if result.reason else ""), file=sys.stderr)
    return 0 if result.green else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
