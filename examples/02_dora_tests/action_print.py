#!/usr/bin/env python3
"""Dora node: print action_result JSON strings."""

from __future__ import annotations

from dora import Node


def main() -> int:
    node = Node()
    count = 0
    for event in node:
        if event["type"] == "STOP":
            break
        if event["type"] == "INPUT" and event["id"] == "action_result":
            count += 1
            print(f"action_result {count}: {event['value'].to_pylist()[0]}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
