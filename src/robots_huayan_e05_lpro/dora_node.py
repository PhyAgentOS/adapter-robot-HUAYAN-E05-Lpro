"""Standard Forge robot-node loop for the HUAYAN E05-Lpro.

Contract (matches the accepted adapter layout):
  inputs : tick (timer), command (forge_msgs.JointCommand Arrow)
  outputs: joint_state (forge_msgs.JointState Arrow)

The platform ``task_robot`` node is expected to turn Forge tool Actions into
``command`` messages and to aggregate ``joint_state`` into ``proprio_state``.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

from dora import Node

from .config import RobotConfig
from .constants import DEFAULT_SPEED_DEG_S
from .driver import HuayanDriver
from .fake import FakeDriver
from .ipc import CommandError, command_from_arrow, command_targets_rad, state_to_arrow

REPO_ROOT = Path(__file__).resolve().parents[2]


def run_node(config_path: str | None = None) -> int:
    path = Path(config_path) if config_path else REPO_ROOT / "config" / "robot.example.yaml"
    config = RobotConfig.from_yaml(path).with_env()
    fake = os.environ.get("HUAYAN_FAKE") == "1"
    driver = FakeDriver(config) if fake else HuayanDriver(config)
    driver.connect()

    node = Node()
    last_target: list[float] | None = None
    commands = 0
    frames = 0
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] != "INPUT":
            continue
        if event["id"] == "tick":
            state = driver.read_state()
            node.send_output("joint_state", state_to_arrow(state))
            frames += 1
        elif event["id"] == "command":
            commands += 1
            try:
                targets = command_targets_rad(command_from_arrow(event["value"]))
            except CommandError as exc:
                print(f"command rejected: {exc}", file=sys.stderr, flush=True)
                continue
            if last_target is not None:
                delta = max(abs(a - b) for a, b in zip(targets, last_target))
                if delta < math.radians(0.01):
                    continue
            last_target = targets
            try:
                driver.move_joints_rad(targets, speed_deg_s=DEFAULT_SPEED_DEG_S)
            except Exception as exc:  # noqa: BLE001
                print(f"command failed: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
    print(f"huayan_e05_lpro node: {frames} joint_state frames, {commands} commands (fake={fake})",
          flush=True)
    return 0
