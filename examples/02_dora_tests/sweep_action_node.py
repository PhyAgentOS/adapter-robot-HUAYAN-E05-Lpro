#!/usr/bin/env python3
"""Dora node: emit the narrowed per-joint sweep (18 points + final home)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

import pyarrow as pa  # noqa: E402
from dora import Node  # noqa: E402

from robots_huayan_e05_lpro.config import RobotConfig  # noqa: E402
from robots_huayan_e05_lpro.constants import HOME_DEG  # noqa: E402
from robots_huayan_e05_lpro.sweep import build_plan  # noqa: E402


def build_targets() -> list[list[float]]:
    config = RobotConfig.from_yaml(REPO_ROOT / "config" / "robot.example.yaml")
    targets: list[list[float]] = []
    for entry in build_plan(config, 5.0):
        for target in entry["targets_deg"]:
            joints = list(config.home_deg)
            joints[entry["index"]] = float(target)
            targets.append([float(v) for v in joints])
    targets.append(list(HOME_DEG))  # always finish at home
    return targets


def main() -> int:
    targets = build_targets()
    node = Node()
    index = 0
    sent = 0
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] == "INPUT" and event["id"] == "tick":
            target = targets[index] if index < len(targets) else list(HOME_DEG)
            index += 1
            node.send_output("action", pa.array([math.radians(v) for v in target], type=pa.float64()))
            sent += 1
    print(f"sweep_action_node: sent {sent} actions (planned {len(targets)})", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
