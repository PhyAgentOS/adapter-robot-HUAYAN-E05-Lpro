#!/usr/bin/env python3
"""Run the narrowed per-joint sweep. Dry-run unless --execute is passed."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from _sdk_common import VALIDATION_DIR, make_driver  # noqa: E402
from robots_huayan_e05_lpro.sweep import build_plan, execute_plan  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--half-range", type=float, default=None)
    parser.add_argument("--speed", type=float, default=5.0)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--fake", action="store_true")
    args = parser.parse_args()

    driver, config = make_driver(args.fake)
    plan = build_plan(config, args.half_range)
    print(json.dumps({"dry_run": not args.execute, "plan": plan}, ensure_ascii=False, indent=2))
    if not args.execute:
        return 0
    driver.connect()
    records = execute_plan(
        driver, config, plan, speed_deg_s=args.speed,
        log_path=VALIDATION_DIR / "real_sweep.jsonl",
    )
    print(json.dumps({"ok": True, "records": len(records)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
