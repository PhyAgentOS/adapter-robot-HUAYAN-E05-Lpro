import math
import random
from pathlib import Path

import pytest

from robots_huayan_e05_lpro.mdh import fk_mdh
from robots_huayan_e05_lpro.urdf_fk import forward_kinematics

ROOT = Path(__file__).resolve().parents[1]
URDF = ROOT / "assets/urdf/elfin5_l.urdf"
JOINTS = [f"elfin_joint{i}" for i in range(1, 7)]

SYNTHETIC = """<robot name="synthetic">
  <link name="base"/>
  <link name="link1"/>
  <link name="tip"/>
  <joint name="joint1" type="revolute">
    <parent link="base"/>
    <child link="link1"/>
    <origin xyz="0 0 0" rpy="0 0 0"/>
    <axis xyz="0 0 1"/>
  </joint>
  <joint name="fixed" type="fixed">
    <parent link="link1"/>
    <child link="tip"/>
    <origin xyz="1 0 0" rpy="0 0 0"/>
  </joint>
</robot>
"""


def _rotation_error(a, b) -> float:
    trace = sum(a[i][j] * b[i][j] for i in range(3) for j in range(3))
    return math.acos(max(-1.0, min(1.0, (trace - 1.0) / 2.0)))


def test_fk_90deg_about_z(tmp_path):
    urdf = tmp_path / "synthetic.urdf"
    urdf.write_text(SYNTHETIC, encoding="utf-8")
    transform = forward_kinematics(urdf, {"joint1": math.pi / 2}, tip_link="tip")
    assert abs(transform[0][3]) < 1e-9
    assert abs(transform[1][3] - 1.0) < 1e-9
    assert abs(transform[2][3]) < 1e-9


def test_mdh_matches_official_urdf():
    if not URDF.is_file():
        pytest.skip("vendor URDF not present locally (assets/urdf is gitignored)")
    rng = random.Random(11)
    for _ in range(20):
        q = [rng.uniform(-math.pi, math.pi) for _ in range(6)]
        T_urdf = forward_kinematics(URDF, dict(zip(JOINTS, q)),
                                    tip_link="elfin_end_link", base_link="elfin_base")
        T_mdh = fk_mdh(q)
        position_error = math.dist([T_urdf[i][3] for i in range(3)],
                                   [T_mdh[i][3] for i in range(3)])
        assert position_error < 1e-5
        assert _rotation_error(T_urdf, T_mdh) < 1e-5
