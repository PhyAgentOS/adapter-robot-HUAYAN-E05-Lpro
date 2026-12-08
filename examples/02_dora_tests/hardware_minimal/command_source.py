#!/usr/bin/env python3
"""Dora node: emit forge_msgs.JointCommand targets (home +/- 1 deg) for the local test."""

from __future__ import annotations

import math
import sys
from pathlib import Path

from dora import Node
from forge_msgs import JointCommand

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "src"))
from robots_huayan_e05_lpro.constants import HOME_DEG  # noqa: E402

HOME = list(HOME_DEG)
TARGETS = [HOME, [HOME[0] + 1.0, *HOME[1:]], HOME, [HOME[0] - 1.0, *HOME[1:]]]


def main() -> int:
    node = Node()
    index = 0
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] == "INPUT" and event["id"] == "tick":
            target = TARGETS[index % len(TARGETS)]
            index += 1
            command = JointCommand(name=[f"joint{i+1}" for i in range(6)],
                                   position=[math.radians(v) for v in target])
            node.send_output("command", command.to_arrow())
    print(f"command_source: sent {index} commands", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
