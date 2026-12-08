#!/usr/bin/env python3
"""Dora node: publish proprio_state and execute small joint actions on the E05-Lpro.

One CPS connection serves both the 200 ms state tick and the `action` input (the controller
must only see one program, so both channels live in this node).

`action` payload: Arrow float64 array of six joint values in radians.
`action_result` payload: one JSON string.
Set HUAYAN_FAKE=1 for the offline driver.
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

import pyarrow as pa  # noqa: E402
from dora import Node  # noqa: E402

from robots_huayan_e05_lpro.config import RobotConfig  # noqa: E402
from robots_huayan_e05_lpro.driver import HuayanDriver  # noqa: E402
from robots_huayan_e05_lpro.fake import FakeDriver  # noqa: E402

ACTION_SPEED_DEG_S = 5.0
TRAJECTORY_SPEED_MM_S = 10.0


def main() -> int:
    config = RobotConfig.from_yaml(REPO_ROOT / "config" / "robot.example.yaml").with_env()
    fake = os.environ.get("HUAYAN_FAKE") == "1"
    driver = FakeDriver(config) if fake else HuayanDriver(config)
    driver.connect()
    node = Node()
    sent = 0
    actions = 0
    trajectories = 0
    for event in node:
        if event["type"] != "INPUT":
            if event["type"] == "STOP":
                break
            continue
        if event["id"] == "tick":
            state = driver.read_state()
            node.send_output("proprio_state", pa.array(state["joints_rad"], type=pa.float64()))
            sent += 1
        elif event["id"] == "action":
            actions += 1
            values = event["value"].to_pylist()
            try:
                joints_deg = [math.degrees(float(v)) for v in values]
                result = driver.move_joints_deg(joints_deg, speed_deg_s=ACTION_SPEED_DEG_S)
                payload = {"ok": True, "action": actions, "target_deg": joints_deg,
                           "after_deg": driver.read_state()["joints_deg"]}
            except Exception as exc:  # noqa: BLE001
                payload = {"ok": False, "action": actions, "error": f"{type(exc).__name__}: {exc}"}
            node.send_output("action_result", pa.array([json.dumps(payload, ensure_ascii=False)]))
        elif event["id"] == "trajectory":
            trajectories += 1
            delta = [float(v) for v in event["value"].to_pylist()]
            if max(abs(v) for v in delta) < 1e-9:
                continue
            try:
                current = driver.read_state()["tcp_mm_deg"]
                target = [current[i] + delta[i] for i in range(6)]
                driver.move_linear_mm_deg(target, speed_mm_s=TRAJECTORY_SPEED_MM_S,
                                          acc_mm_s2=20.0, max_step_mm=10.0)
                payload = {"ok": True, "step": trajectories, "delta_mm_deg": delta,
                           "tcp_after_mm_deg": driver.read_state()["tcp_mm_deg"]}
            except Exception as exc:  # noqa: BLE001
                payload = {"ok": False, "step": trajectories, "error": f"{type(exc).__name__}: {exc}"}
            node.send_output("action_result", pa.array([json.dumps(payload, ensure_ascii=False)]))
    print(f"huayan_state_node: sent {sent} state frames, executed {actions} actions, "
          f"{trajectories} trajectory steps (fake={fake})",
          flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
