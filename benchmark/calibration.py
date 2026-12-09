"""plan calibration — when the plan is wrong, did it say it was guessing?

Task: .add/tasks/plan-calibration.md. Stub until the build.
"""
from __future__ import annotations

import pathlib


def item_cells(detail: list[dict], items: list[dict], contract: str) -> list[dict]:
    raise NotImplementedError


def named_items(contract: str, items: list[dict]) -> set[str]:
    raise NotImplementedError


def frozen_contract(ws: pathlib.Path) -> str:
    raise NotImplementedError


def summarize(cells: list[dict]) -> dict:
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    raise NotImplementedError
