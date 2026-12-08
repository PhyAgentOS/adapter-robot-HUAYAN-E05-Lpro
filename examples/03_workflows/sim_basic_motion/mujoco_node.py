#!/usr/bin/env python3
"""Dora node: MuJoCo scene with position actuators, action in / proprio_state out."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import mujoco
import pyarrow as pa
from dora import Node

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.constants import HOME_DEG  # noqa: E402

SUBSTEPS = 10  # 10 x 2 ms = 20 ms per tick


def main() -> int:
    model = mujoco.MjModel.from_xml_path(str(REPO_ROOT / "assets/mjcf/scene.xml"))
    data = mujoco.MjData(model)
    home = [math.radians(v) for v in HOME_DEG]
    data.qpos[:] = home
    data.ctrl[:] = home
    mujoco.mj_forward(model, data)

    node = Node()
    target = list(home)
    ticks = 0
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] != "INPUT":
            continue
        if event["id"] == "action":
            values = event["value"].to_pylist()
            target = [float(v) for v in values]
        elif event["id"] == "tick":
            data.ctrl[:] = target
            for _ in range(SUBSTEPS):
                mujoco.mj_step(model, data)
            node.send_output("proprio_state", pa.array(list(data.qpos), type=pa.float64()))
            ticks += 1
    print(f"mujoco_node: {ticks} ticks, qpos={[round(v, 4) for v in data.qpos]}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
