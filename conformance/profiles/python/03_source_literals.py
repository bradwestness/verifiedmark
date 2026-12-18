from __future__ import annotations

MAX_UNITS = 10


def limit() -> int:
    return MAX_UNITS


def remaining(units: int = 2) -> int:
    return MAX_UNITS - units
