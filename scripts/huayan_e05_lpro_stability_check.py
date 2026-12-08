#!/usr/bin/env python3
"""MuJoCo stability check: step the model for N seconds with bounded random ctrl."""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from robots_huayan_e05_lpro.constants import JOINT_LIMITS_DEG  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=float, default=30.0)
    parser.add_argument("--amplitude", type=float, default=0.2)
    parser.add_argument("--model", default=str(REPO_ROOT / "assets/mjcf/huayan_e05_lpro.xml"))
    args = parser.parse_args()
    model_path = Path(args.model)
    if not model_path.is_file():
        print(f"blocked: MJCF not found at {model_path}", file=sys.stderr)
        return 2
    try:
        import mujoco  # type: ignore
    except ImportError:
        print("mujoco is not installed: pip install mujoco", file=sys.stderr)
        return 2
    model = mujoco.MjModel.from_xml_path(str(model_path))
    data = mujoco.MjData(model)
    steps = int(args.seconds / model.opt.timestep)
    for step in range(steps):
        data.ctrl[:] = [
            args.amplitude * math.sin(2 * math.pi * 0.1 * step * model.opt.timestep + index)
            for index in range(model.nu)
        ]
        mujoco.mj_step(model, data)
        if not math.isfinite(float(data.qpos.sum())) or not math.isfinite(float(data.qacc.sum())):
            print(f"FAIL: non-finite state at step {step}", file=sys.stderr)
            return 1
    print(f"ok: {steps} steps ({args.seconds}s), no NaN/Inf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
