#!/usr/bin/env python3
"""Dora node: emit a safe joint action sequence for the E05-Lpro Dora test.

Sequence (radians, J1 only +/-1 degree around home, always ends at home):
home, J1+1deg, home, J1-1deg, home, then repeat.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

import pyarrow as pa  # noqa: E402
from dora import Node  # noqa: E402

from robots_huayan_e05_lpro.constants import HOME_DEG  # noqa: E402

HOME = list(HOME_DEG)
SEQUENCE_DEG = [
    HOME,
    [HOME[0] + 1.0, *HOME[1:]],
    HOME,
    [HOME[0] - 1.0, *HOME[1:]],
    HOME,
]


def main() -> int:
    node = Node()
    index = 0
    sent = 0
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] == "INPUT" and event["id"] == "tick":
            target = SEQUENCE_DEG[index % len(SEQUENCE_DEG)]
            index += 1
            node.send_output("action", pa.array([math.radians(v) for v in target], type=pa.float64()))
            sent += 1
    print(f"action_source_node: sent {sent} actions", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
