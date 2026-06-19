"""Timing utilities for declarative video specs."""

from __future__ import annotations

from typing import Iterable


def sequential_duration(*durations: float | None, extra: Iterable[float | None] | None = None) -> float:
    """Return the sum of sequential durations, skipping falsy values.

    Accepts positional floats plus an optional iterable via ``extra`` to make it
    easy to pass lists of durations collected elsewhere.
    """

    total = 0.0
    for value in (*durations, *(extra or [])):
        if value is None:
            continue
        total += max(0.0, float(value))
    return total


__all__ = ["sequential_duration"]
