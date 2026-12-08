#!/usr/bin/env python3
"""Gripper test — NOT APPLICABLE on this E05-Lpro unit (massage tool + FT sensor, no gripper)."""

from __future__ import annotations

import json


def main() -> int:
    print(json.dumps({
        "ok": False,
        "applicable": False,
        "reason": "this E05-Lpro unit has no gripper: end effector is a massage tool + Kunwei FT sensor",
        "acceptance_item": 5,
        "result": "-",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
