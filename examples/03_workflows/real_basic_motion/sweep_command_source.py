#!/usr/bin/env python3
"""Dora node: emit forge_msgs.JointCommand for the 18-point +/-5 deg sweep + home."""

from __future__ import annotations

import math
import sys
from pathlib import Path

from dora import Node
from forge_msgs import JointCommand

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.config import RobotConfig  # noqa: E402
from robots_huayan_e05_lpro.constants import HOME_DEG  # noqa: E402
from robots_huayan_e05_lpro.sweep import build_plan  # noqa: E402

NAMES = [f"joint{i}" for i in range(1, 7)]


def build_targets() -> list[list[float]]:
    config = RobotConfig.from_yaml(REPO_ROOT / "config" / "robot.example.yaml")
    targets: list[list[float]] = []
    for entry in build_plan(config, 5.0):
        for target in entry["targets_deg"]:
            joints = list(config.home_deg)
            joints[entry["index"]] = float(target)
            targets.append([float(v) for v in joints])
    targets.append(list(HOME_DEG))
    return targets


def main() -> int:
    targets = build_targets()
    node = Node()
    index = 0
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] == "INPUT" and event["id"] == "tick":
            target = targets[index] if index < len(targets) else list(HOME_DEG)
            index += 1
            command = JointCommand(name=NAMES, position=[math.radians(v) for v in target])
            node.send_output("command", command.to_arrow())
    print(f"sweep_command_source: sent {index} commands (planned {len(targets)})", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
