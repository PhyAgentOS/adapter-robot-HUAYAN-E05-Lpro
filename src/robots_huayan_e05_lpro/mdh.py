"""Modified DH (Craig) parameters for the HUAYAN E05-Lpro.

Convention (per joint i):
    T_i = Rx(alpha_{i-1}) @ Tx(a_{i-1}) @ Rz(theta_i + theta_offset_i) @ Tz(d_i)

The table below was derived numerically from the official ``elfin5_l`` URDF
(``huayan-robotics/elfin_model@84baf18``) and verified against that URDF's forward
kinematics: max position residual < 1e-4 mm, max rotation residual < 1e-4 mrad.
There are multiple valid frame assignments; this is one verified assignment.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class MDHRow:
    index: int
    a: float
    alpha: float
    d: float
    theta_offset: float
    joint_type: str = "revolute"
    source: str = "elfin_model@84baf18 / urdf/ROS1/ethercat/elfin5_l.urdf.xacro"


MDH_E05_LPRO: tuple[MDHRow, ...] = (
    MDHRow(1, 0.0, 0.0, 0.22, 0.0),
    MDHRow(2, 0.0, 1.570799999938, -0.284529473159, 1.570791804670),
    MDHRow(3, 0.455, 3.141585313588, -0.284529472096, -1.570800833008),
    MDHRow(4, 0.0, -1.570800001863, 0.495, 3.141592644698),
    MDHRow(5, 0.0, -1.570799997995, 0.0, -3.141592646496),
    MDHRow(6, 0.0, -1.570799999253, 0.1565, -3.141592644573),
)


def _matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _rx(angle: float) -> list[list[float]]:
    c, s = math.cos(angle), math.sin(angle)
    return [[1.0, 0.0, 0.0, 0.0], [0.0, c, -s, 0.0], [0.0, s, c, 0.0], [0.0, 0.0, 0.0, 1.0]]


def _tx(distance: float) -> list[list[float]]:
    return [[1.0, 0.0, 0.0, distance], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def _rz(angle: float) -> list[list[float]]:
    c, s = math.cos(angle), math.sin(angle)
    return [[c, -s, 0.0, 0.0], [s, c, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]


def _tz(distance: float) -> list[list[float]]:
    return [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, distance], [0.0, 0.0, 0.0, 1.0]]


def fk_mdh(
    joints_rad: list[float],
    table: tuple[MDHRow, ...] = MDH_E05_LPRO,
) -> list[list[float]]:
    """Forward kinematics using the modified-DH table; returns a 4x4 matrix (metres)."""
    if len(joints_rad) != len(table):
        raise ValueError(f"expected {len(table)} joint values")
    transform = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]
    for theta, row in zip(joints_rad, table):
        transform = _matmul(transform, _rx(row.alpha))
        transform = _matmul(transform, _tx(row.a))
        transform = _matmul(transform, _rz(theta + row.theta_offset))
        transform = _matmul(transform, _tz(row.d))
    return transform


def format_table(table: tuple[MDHRow, ...] = MDH_E05_LPRO) -> str:
    lines = [
        "| # | a(i-1) | alpha(i-1) | d(i) | theta_offset(i) | type |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in table:
        lines.append(
            f"| {row.index} | {row.a:.9f} | {row.alpha:.9f} | {row.d:.9f} | "
            f"{row.theta_offset:.9f} | {row.joint_type} |"
        )
    return "\n".join(lines)
