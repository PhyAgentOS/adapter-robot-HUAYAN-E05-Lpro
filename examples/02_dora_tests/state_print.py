#!/usr/bin/env python3
"""Dora node: count and print proprio_state frames."""

from __future__ import annotations

import json
from dora import Node


def main() -> int:
    node = Node()
    frames = 0
    try:
        for event in node:
            if event["type"] == "INPUT" and event["id"] == "proprio_state":
                frames += 1
                if frames <= 3:
                    values = event["value"].to_pylist()
                    print(f"frame {frames}: {json.dumps(values)}", flush=True)
            elif event["type"] == "STOP":
                break
    finally:
        print(f"state_print: received {frames} frames", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
