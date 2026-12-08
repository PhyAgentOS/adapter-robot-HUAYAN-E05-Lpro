"""Compare master and slave joint series (pure functions)."""

from __future__ import annotations

from typing import Sequence


def max_abs_error(master: Sequence[Sequence[float]], slave: Sequence[Sequence[float]]) -> float:
    if len(master) != len(slave):
        raise ValueError(f"length mismatch: {len(master)} vs {len(slave)}")
    error = 0.0
    for master_frame, slave_frame in zip(master, slave):
        if len(master_frame) != len(slave_frame):
            raise ValueError("frame dimension mismatch")
        for a, b in zip(master_frame, slave_frame):
            error = max(error, abs(float(a) - float(b)))
    return error


def summary(
    master: Sequence[Sequence[float]],
    slave: Sequence[Sequence[float]],
    tolerance_deg: float = 1.0,
) -> dict:
    error = max_abs_error(master, slave)
    return {
        "frames": len(master),
        "max_abs_error_deg": error,
        "tolerance_deg": tolerance_deg,
        "passed": error <= tolerance_deg,
    }
