#!/usr/bin/env python3
"""Derive/verify the modified-DH table against the official URDF FK.

Prints the table and the max residual over random joint poses. Exit 2 if the vendor
URDF is missing; exit 1 if the residual exceeds the tolerance.
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.mdh import MDH_E05_LPRO, fk_mdh, format_table  # noqa: E402
from robots_huayan_e05_lpro.urdf_fk import forward_kinematics  # noqa: E402

URDF = REPO_ROOT / "assets/urdf/elfin5_l.urdf"
JOINTS = [f"elfin_joint{i}" for i in range(1, 7)]


def rotation_angle(a, b) -> float:
    trace = sum(a[i][j] * b[i][j] for i in range(3) for j in range(3))
    cos = max(-1.0, min(1.0, (trace - 1.0) / 2.0))
    return math.acos(cos)


def main() -> int:
    if not URDF.is_file():
        print(f"blocked: vendor URDF not found at {URDF}", file=sys.stderr)
        return 2
    rng = random.Random(7)
    max_pos = 0.0
    max_rot = 0.0
    for _ in range(50):
        q = [rng.uniform(-1.0, 1.0) for _ in range(6)]
        T_urdf = forward_kinematics(URDF, dict(zip(JOINTS, q)), tip_link="elfin_end_link",
                                    base_link="elfin_base")
        T_mdh = fk_mdh(q)
        max_pos = max(max_pos, math.dist(
            [T_urdf[i][3] for i in range(3)], [T_mdh[i][3] for i in range(3)]))
        max_rot = max(max_rot, rotation_angle(T_urdf, T_mdh))
    print(format_table(MDH_E05_LPRO))
    print()
    print(f"max position residual: {max_pos * 1000:.6f} mm")
    print(f"max rotation residual: {math.degrees(max_rot) * 1000:.6f} mdeg")
    ok = max_pos < 1e-6 and max_rot < 1e-6
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
