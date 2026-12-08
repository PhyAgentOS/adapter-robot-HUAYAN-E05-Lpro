#!/usr/bin/env python3
"""Dora node: print forge_msgs.JointState frames."""

from __future__ import annotations

from dora import Node
from forge_msgs import JointState


def main() -> int:
    node = Node()
    count = 0
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] == "INPUT" and event["id"] == "joint_state":
            state = JointState.from_arrow(event["value"])
            count += 1
            if count % 50 == 0:
                print(f"joint_state {count}: {[round(v, 3) for v in state.position]}", flush=True)
    print(f"state_print: received {count} joint_state frames", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
