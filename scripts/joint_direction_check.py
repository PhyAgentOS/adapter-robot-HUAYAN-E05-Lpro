#!/usr/bin/env python3
"""Per-joint +1 degree check: record TCP before/after to document positive direction."""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.config import RobotConfig  # noqa: E402
from robots_huayan_e05_lpro.driver import HuayanDriver  # noqa: E402
from robots_huayan_e05_lpro.fake import FakeDriver  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--delta-deg", type=float, default=1.0)
    parser.add_argument("--speed", type=float, default=5.0)
    parser.add_argument("--fake", action="store_true")
    parser.add_argument("--output", default="examples/01_sdk_tests/validation_output/joint_directions.jsonl")
    args = parser.parse_args()

    config = RobotConfig.from_yaml(REPO_ROOT / "config/robot.example.yaml").with_env()
    driver = FakeDriver(config) if args.fake else HuayanDriver(config)
    driver.connect()
    home = [float(v) for v in config.home_deg]
    driver.move_joints_deg(home, speed_deg_s=args.speed)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    records = []
    for index in range(6):
        driver.move_joints_deg(home, speed_deg_s=args.speed)
        time.sleep(0.3)
        before = driver.read_state()
        target = list(home)
        target[index] += args.delta_deg
        driver.move_joints_deg(target, speed_deg_s=args.speed)
        time.sleep(0.3)
        after = driver.read_state()
        delta_tcp = [round(after["tcp_mm_deg"][i] - before["tcp_mm_deg"][i], 3) for i in range(6)]
        record = {
            "joint": f"joint{index + 1}",
            "delta_deg": args.delta_deg,
            "q_before_deg": round(before["joints_deg"][index], 3),
            "q_after_deg": round(after["joints_deg"][index], 3),
            "tcp_before_mm_deg": [round(v, 3) for v in before["tcp_mm_deg"]],
            "tcp_after_mm_deg": [round(v, 3) for v in after["tcp_mm_deg"]],
            "delta_tcp_mm_deg": delta_tcp,
            "ok": True,
        }
        records.append(record)
        print(json.dumps(record, ensure_ascii=False), flush=True)

    driver.move_joints_deg(home, speed_deg_s=args.speed)
    with out.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(f"wrote {out}; returned home")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
