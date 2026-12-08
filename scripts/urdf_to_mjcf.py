#!/usr/bin/env python3
"""Convert the vendor URDF to the MJCF used by the simulator.

Current status: blocked on the vendor URDF. When the URDF is placed in
``assets/urdf/huayan_e05_lpro.urdf`` this script will (1) load it with MuJoCo,
(2) verify joint names/order against ``docs/joint_table.md`` and
(3) write ``assets/mjcf/huayan_e05_lpro.xml`` — the mesh/compiler details still need the
vendor mesh tree, so the writer is intentionally not faked here.
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
URDF = REPO_ROOT / "assets/urdf/huayan_e05_lpro.urdf"


def main() -> int:
    if not URDF.is_file():
        print(f"blocked: vendor URDF not found at {URDF}", file=sys.stderr)
        print("place the official E05-Lpro URDF + meshes first (see assets/README.md)", file=sys.stderr)
        return 2
    try:
        import mujoco  # type: ignore
    except ImportError:
        print("mujoco is not installed: pip install mujoco", file=sys.stderr)
        return 2
    try:
        model = mujoco.MjModel.from_xml_path(str(URDF))
    except Exception as exc:  # noqa: BLE001
        print(f"mujoco failed to load the URDF: {exc}", file=sys.stderr)
        return 2
    print(f"loaded URDF: njnt={model.njnt} nq={model.nq} nv={model.nv}")
    print("TODO: write assets/mjcf/huayan_e05_lpro.xml with scene/mesh paths, then run build_scene.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
