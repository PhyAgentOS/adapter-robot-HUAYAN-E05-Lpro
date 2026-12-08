#!/usr/bin/env python3
"""Dora node: stream a small continuous trajectory as 1 mm Base +Z delta steps.

20 steps up, then 20 steps down (net zero), 100 ms apart. Each step is a Cartesian
delta; the robot node applies it to the freshly measured TCP pose.
"""

from __future__ import annotations

import pyarrow as pa  # noqa: E402
from dora import Node  # noqa: E402

STEPS_UP = 20
STEPS_DOWN = 20
STEP_MM = 1.0


def main() -> int:
    node = Node()
    planned = ([[0.0, 0.0, STEP_MM, 0.0, 0.0, 0.0] for _ in range(STEPS_UP)]
               + [[0.0, 0.0, -STEP_MM, 0.0, 0.0, 0.0] for _ in range(STEPS_DOWN)])
    index = 0
    waiting = False
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] != "INPUT":
            continue
        if event["id"] == "tick" and not waiting and index < len(planned):
            node.send_output("trajectory", pa.array(planned[index], type=pa.float64()))
            index += 1
            waiting = True
        elif event["id"] == "action_result":
            waiting = False
    print(f"trajectory_source_node: sent {min(index, len(planned))} steps", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
