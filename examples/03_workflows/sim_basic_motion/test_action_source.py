#!/usr/bin/env python3
"""Emit the per-joint sweep action sequence as JSONL (offline, no Dora)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.config import RobotConfig  # noqa: E402
from robots_huayan_e05_lpro.sweep import build_plan  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=str(REPO_ROOT / "config/robot.example.yaml"))
    parser.add_argument("--output", default=str(Path(__file__).parent / "validation_output" / "sim_plan.jsonl"))
    args = parser.parse_args()
    config = RobotConfig.from_yaml(args.config)
    plan = build_plan(config)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as handle:
        for entry in plan:
            for target in entry["targets_deg"]:
                handle.write(json.dumps({
                    "joint": entry["joint"],
                    "index": entry["index"],
                    "target_deg": target,
                }, ensure_ascii=False) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
