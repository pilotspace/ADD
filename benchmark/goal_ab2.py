"""goal-ab-2: old against new with a bootstrap non-inferiority rule (see .add/tasks/goal-ab-2.md)."""
from __future__ import annotations

SEED = 20261210
RESAMPLES = 10_000


def margin(n: int) -> float:
    raise NotImplementedError


def interval(old: list[float], new: list[float]) -> tuple[float, float]:
    raise NotImplementedError


def collect(root) -> dict:
    raise NotImplementedError


def decide(old: dict, new: dict) -> dict:
    raise NotImplementedError


def render(old: dict, new: dict, d: dict, old_root: str = "old", new_root: str = "new") -> str:
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    raise NotImplementedError
