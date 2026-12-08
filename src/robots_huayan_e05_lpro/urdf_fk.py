"""Minimal URDF parser and forward kinematics (no external dependencies)."""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable


def _floats(text: str | None, default: Iterable[float]) -> list[float]:
    if not text:
        return list(default)
    return [float(v) for v in text.split()]


def _matmul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _rpy_matrix(roll: float, pitch: float, yaw: float) -> list[list[float]]:
    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    return [
        [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr, 0.0],
        [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr, 0.0],
        [-sp, cp * sr, cp * cr, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def _axis_angle(axis: list[float], angle: float) -> list[list[float]]:
    norm = math.sqrt(sum(v * v for v in axis))
    if norm == 0.0:
        return [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]
    x, y, z = (v / norm for v in axis)
    c, s = math.cos(angle), math.sin(angle)
    C = 1.0 - c
    return [
        [x * x * C + c, x * y * C - z * s, x * z * C + y * s, 0.0],
        [y * x * C + z * s, y * y * C + c, y * z * C - x * s, 0.0],
        [z * x * C - y * s, z * y * C + x * s, z * z * C + c, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def _translation(xyz: list[float]) -> list[list[float]]:
    return [
        [1.0, 0.0, 0.0, xyz[0]],
        [0.0, 1.0, 0.0, xyz[1]],
        [0.0, 0.0, 1.0, xyz[2]],
        [0.0, 0.0, 0.0, 1.0],
    ]


def load_joints(urdf_path: str | Path) -> dict[str, dict]:
    root = ET.parse(Path(urdf_path)).getroot()
    joints: dict[str, dict] = {}
    for joint in root.findall("joint"):
        origin = joint.find("origin")
        axis = joint.find("axis")
        joints[joint.get("name")] = {
            "type": joint.get("type"),
            "parent": joint.find("parent").get("link"),
            "child": joint.find("child").get("link"),
            "xyz": _floats(origin.get("xyz") if origin is not None else None, (0, 0, 0)),
            "rpy": _floats(origin.get("rpy") if origin is not None else None, (0, 0, 0)),
            "axis": _floats(axis.get("xyz") if axis is not None else None, (1, 0, 0)),
        }
    return joints


def forward_kinematics(
    urdf_path: str | Path,
    joint_values_rad: dict[str, float],
    tip_link: str,
    base_link: str | None = None,
) -> list[list[float]]:
    joints = load_joints(urdf_path)
    child_joint = {data["child"]: (name, data) for name, data in joints.items()}
    if base_link is None:
        children = set(child_joint)
        parents = {data["parent"] for data in joints.values()}
        roots = parents - children
        if len(roots) != 1:
            raise ValueError(f"cannot determine base link: {roots}")
        base_link = roots.pop()
    chain = []
    link = tip_link
    while link != base_link:
        if link not in child_joint:
            raise ValueError(f"tip link {tip_link!r} is not connected to base {base_link!r}")
        name, data = child_joint[link]
        chain.append((name, data))
        link = data["parent"]
    chain.reverse()
    transform = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]]
    for name, data in chain:
        transform = _matmul(transform, _translation(data["xyz"]))
        transform = _matmul(transform, _rpy_matrix(*data["rpy"]))
        value = float(joint_values_rad.get(name, 0.0))
        if data["type"] == "revolute" or data["type"] == "continuous":
            transform = _matmul(transform, _axis_angle(data["axis"], value))
        elif data["type"] == "prismatic":
            offset = [data["axis"][i] * value for i in range(3)]
            transform = _matmul(transform, _translation(offset))
    return transform
