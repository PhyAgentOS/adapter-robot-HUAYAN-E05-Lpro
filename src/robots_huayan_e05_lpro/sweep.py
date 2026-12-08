"""Per-joint sweep plan shared by simulation and real-machine tests.

The plan never uses the vendor hard limits: it clips to ``safe_sweep_half_range_deg``
around the measured home pose. The on-site lead must confirm that half range first.
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any

from .config import RobotConfig
from .constants import JOINT_NAMES


def build_plan(config: RobotConfig, half_range_deg: float | None = None) -> list[dict[str, Any]]:
    half = abs(float(half_range_deg if half_range_deg is not None else config.safe_sweep_half_range_deg))
    plan: list[dict[str, Any]] = []
    for index, name in enumerate(JOINT_NAMES):
        low, high = config.limits_deg[index]
        home = float(config.home_deg[index])
        minimum = max(low, home - half)
        maximum = min(high, home + half)
        targets = sorted({round(minimum, 4), round(home, 4), round(maximum, 4)})
        plan.append(
            {
                "joint": name,
                "index": index,
                "home_deg": home,
                "targets_deg": targets,
                "half_range_deg": half,
            }
        )
    return plan


def execute_plan(
    driver: Any,
    config: RobotConfig,
    plan: list[dict[str, Any]],
    speed_deg_s: float | None = None,
    acc_deg_s2: float | None = None,
    log_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for entry in plan:
        index = int(entry["index"])
        for target_deg in entry["targets_deg"]:
            joints = [float(v) for v in config.home_deg]
            joints[index] = float(target_deg)
            started = time.time()
            driver.move_joints_deg(joints, speed_deg_s=speed_deg_s, acc_deg_s2=acc_deg_s2)
            records.append(
                {
                    "ts": started,
                    "joint": entry["joint"],
                    "target_deg": float(target_deg),
                    "joints_deg": joints,
                    "ok": True,
                }
            )
    if log_path is not None:
        path = Path(log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return records
