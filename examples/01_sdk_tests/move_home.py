#!/usr/bin/env python3
"""Move to the measured home pose (before_s1). Dry-run unless --execute is passed."""

from __future__ import annotations

import argparse
import json

from _sdk_common import make_driver
from robots_huayan_e05_lpro.constants import HOME_DEG


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--speed", type=float, default=10.0)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--fake", action="store_true")
    args = parser.parse_args()

    driver, _ = make_driver(args.fake)
    driver.connect()
    current = driver.read_state()["joints_deg"]
    plan = {
        "dry_run": not args.execute,
        "joints_current_deg": current,
        "joints_target_deg": list(HOME_DEG),
        "speed_deg_s": args.speed,
    }
    if args.execute:
        plan["result"] = driver.move_joints_deg(list(HOME_DEG), speed_deg_s=args.speed)
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
