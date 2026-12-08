"""Joint-limit clipping shared by homomorphic master/slave paths (pure functions)."""

from __future__ import annotations

from typing import Iterable, Sequence


def clamp_joints_deg(
    joints_deg: Sequence[float],
    limits_deg: Sequence[tuple[float, float]],
    margin_deg: float = 2.0,
) -> list[float]:
    clipped = []
    for value, (low, high) in zip(joints_deg, limits_deg):
        clipped.append(max(low + margin_deg, min(high - margin_deg, float(value))))
    return clipped


def clip_trajectory(
    frames: Iterable[Sequence[float]],
    limits_deg: Sequence[tuple[float, float]],
    margin_deg: float = 2.0,
) -> list[list[float]]:
    return [clamp_joints_deg(frame, limits_deg, margin_deg) for frame in frames]
