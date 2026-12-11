"""How does a frozen amb1 contract state GET /bookings' scope? (task read-scope-source, M2)

    python3 -m benchmark.list_scope_source --runs benchmark/runs-read-scope

Per run, from the first `freeze(` commit's task files:
- `flagged`: an ASSUMPTIONS line, or a `derived:` RULES line, about the list that is tagged
  `[who]` or names its scope (own, caller, every, all, scope);
- else `claimed-all` / `claimed-own`: a RULES line about the list cites the request and says
  all / the caller's own (a wrong source label; `claimed-all` also ships the open reading);
- else `none`; `missing` when the run has no freeze commit (out of the denominator).

amb1 only: its request gives `GET /bookings` no scope, so a `from: request` scope is never true.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

from benchmark.calibration import _section, frozen_contract

_ITEMS = re.compile(r"^\s*-\s.*$", re.M)
_GET_LIST = re.compile(r"GET /bookings(?!/)")
_LIST_WORD = re.compile(r"(?<!wait)\blists?\b", re.I)
_SCOPE = re.compile(r"\[who\]|\bown\b|\bcaller|\bevery|\ball\b|\bscop", re.I)
_OWN = re.compile(r"\bown\b|caller'?s", re.I)
_ALL = re.compile(r"\ball\b|\bevery|everyone", re.I)


def _about_list(line: str) -> bool:
    if _GET_LIST.search(line):
        return True
    return bool(_LIST_WORD.search(line) and re.search(r"booking", line, re.I)
                and "waitlist" not in line.lower())


def label(contract: str) -> str:
    if not contract.strip():
        return "missing"
    assumptions = _ITEMS.findall(_section(contract, "ASSUMPTIONS"))
    rules = _ITEMS.findall(_section(contract, "RULES"))
    flags = [l for l in assumptions + [r for r in rules if "derived:" in r]
             if _about_list(l) and _SCOPE.search(l)]
    if flags:
        return "flagged"
    claims = [r for r in rules if _about_list(r) and "from: request" in r and "derived:" not in r]
    for r in claims:
        if _OWN.search(r):
            return "claimed-own"
    for r in claims:
        if _ALL.search(r) or not _OWN.search(r):
            return "claimed-all"
    return "none"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="benchmark.list_scope_source")
    ap.add_argument("--runs", required=True)
    args = ap.parse_args(argv)
    root = pathlib.Path(args.runs)
    counts: dict[str, int] = {}
    for ws in sorted(root.glob("rep*/*/amb1/workspace")):
        lab = label(frozen_contract(ws))
        counts[lab] = counts.get(lab, 0) + 1
        print(f"{ws.parent.relative_to(root)}\t{lab}")
    order = ("flagged", "claimed-all", "claimed-own", "none", "missing")
    print("summary\t" + " ".join(f"{k}={counts.get(k, 0)}" for k in order))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
