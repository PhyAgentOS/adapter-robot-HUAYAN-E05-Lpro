#!/usr/bin/env python3
"""Small, low-speed single-joint test. Dry-run unless --execute is passed."""

from __future__ import annotations

import argparse
import json
import time

from _sdk_common import VALIDATION_DIR, make_driver


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--joint", type=int, choices=range(1, 7), required=True)
    parser.add_argument("--delta-deg", type=float, default=1.0)
    parser.add_argument("--speed", type=float, default=5.0)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--fake", action="store_true")
    args = parser.parse_args()

    driver, config = make_driver(args.fake)
    driver.connect()
    state = driver.read_state()
    index = args.joint - 1
    target = list(state["joints_deg"])
    target[index] += args.delta_deg
    low, high = config.limits_deg[index]
    if not low <= target[index] <= high:
        print(json.dumps({"ok": False, "error": f"target outside limit [{low}, {high}]"}))
        return 2
    plan = {
        "dry_run": not args.execute,
        "joint": f"joint{args.joint}",
        "from_deg": state["joints_deg"][index],
        "to_deg": target[index],
        "speed_deg_s": args.speed,
    }
    print(json.dumps(plan, ensure_ascii=False))
    if not args.execute:
        return 0
    driver.move_joints_deg(target, speed_deg_s=args.speed, acc_deg_s2=10.0)
    after = driver.read_state()
    VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": time.time(),
        "joint": f"joint{args.joint}",
        "from": state["joints_deg"][index],
        "to": after["joints_deg"][index],
        "ok": True,
    }
    with (VALIDATION_DIR / "move_single_joint.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps(record, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
