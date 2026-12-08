#!/usr/bin/env python3
"""Joint sweep through the driver (fake by default; real with --real --execute)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT / "examples/01_sdk_tests"))

from _sdk_common import make_driver  # noqa: E402
from robots_huayan_e05_lpro.sweep import build_plan, execute_plan  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--real", action="store_true")
    parser.add_argument("--half-range", type=float, default=None)
    args = parser.parse_args()
    driver, config = make_driver(fake=not args.real)
    plan = build_plan(config, args.half_range)
    if not args.execute:
        print(f"dry-run: {sum(len(e['targets_deg']) for e in plan)} steps")
        return 0
    driver.connect()
    execute_plan(driver, config, plan, log_path=REPO_ROOT / "validation_output" / "sim_sweep.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
