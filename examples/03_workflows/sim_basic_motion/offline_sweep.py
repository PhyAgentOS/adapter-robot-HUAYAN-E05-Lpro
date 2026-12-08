#!/usr/bin/env python3
"""Offline sweep using the fake driver (no hardware, no MuJoCo)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.config import RobotConfig  # noqa: E402
from robots_huayan_e05_lpro.fake import FakeDriver  # noqa: E402
from robots_huayan_e05_lpro.sweep import build_plan, execute_plan  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--half-range", type=float, default=None)
    args = parser.parse_args()
    config = RobotConfig.from_yaml(REPO_ROOT / "config/robot.example.yaml")
    driver = FakeDriver(config)
    driver.connect()
    plan = build_plan(config, args.half_range)
    records = execute_plan(
        driver, config, plan,
        log_path=Path(__file__).parent / "validation_output" / "sim_sweep_offline.jsonl",
    )
    print(json.dumps({"ok": True, "records": len(records)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
