"""Command line entry point: ``robot-huayan-e05-lpro``.

Motion subcommands are dry-run unless ``--execute`` is passed. Real motion additionally
requires the robot to be enabled and the controller override to be 1.0.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

from .config import RobotConfig
from .driver import DriverError, HuayanDriver
from .fake import FakeDriver
from .constants import HOME_DEG
from .sim_check import check_model
from .sweep import build_plan, execute_plan

REPO_ROOT = Path(__file__).resolve().parents[2]


def _default_config() -> Path:
    candidate = REPO_ROOT / "config" / "robot.example.yaml"
    return candidate if candidate.is_file() else Path("config/robot.example.yaml")


def _driver(config: RobotConfig, fake: bool) -> Any:
    if fake:
        return FakeDriver(config)
    return HuayanDriver(config, log_path=Path(config.log_dir) / "driver.jsonl")


def _print(document: Any) -> None:
    print(json.dumps(document, ensure_ascii=False, indent=2))


def cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="robot-huayan-e05-lpro")
    parser.add_argument("--config", default=str(_default_config()))
    parser.add_argument("--fake", action="store_true", help="no hardware, in-memory driver")
    sub = parser.add_subparsers(dest="command", required=True)

    read = sub.add_parser("read-state")
    read.add_argument("--count", type=int, default=1)

    sub.add_parser("enable")

    move_joints = sub.add_parser("move-joints")
    move_joints.add_argument("--degrees", nargs=6, type=float, required=True)
    move_joints.add_argument("--speed", type=float, default=None)
    move_joints.add_argument("--execute", action="store_true")

    move_linear = sub.add_parser("move-linear")
    move_linear.add_argument("--target", nargs=6, type=float, required=True,
                             help="absolute TCP target x y z rx ry rz (mm/deg)")
    move_linear.add_argument("--speed", type=float, default=10.0)
    move_linear.add_argument("--execute", action="store_true")

    sweep = sub.add_parser("sweep")
    sweep.add_argument("--half-range", type=float, default=None)
    sweep.add_argument("--speed", type=float, default=None)
    sweep.add_argument("--execute", action="store_true")

    home = sub.add_parser("home")
    home.add_argument("--speed", type=float, default=None)
    home.add_argument("--execute", action="store_true")

    run = sub.add_parser("run")
    run.add_argument("--config", dest="run_config", default=str(_default_config()))

    sim = sub.add_parser("sim-check")
    sim.add_argument("--model", default=str(REPO_ROOT / "assets/mjcf/huayan_e05_lpro.xml"))
    sim.add_argument("--scene", default=None)

    args = parser.parse_args(argv)
    config = RobotConfig.from_yaml(args.config).with_env()
    driver = _driver(config, args.fake)

    try:
        if args.command == "read-state":
            driver.connect()
            frames = [driver.read_state() for _ in range(max(1, args.count))]
            _print({"ok": True, "frames": frames})
        elif args.command == "enable":
            driver.connect()
            _print(driver.enable())
        elif args.command == "move-joints":
            targets = list(args.degrees)
            for index, (value, (low, high)) in enumerate(zip(targets, config.limits_deg), start=1):
                if not low <= value <= high:
                    raise DriverError(f"J{index}={value} outside limit [{low}, {high}]")
            current = driver.read_state()["joints_deg"] if driver.connected else list(config.home_deg)
            plan = {
                "dry_run": not args.execute,
                "joints_target_deg": targets,
                "joints_current_deg": current,
                "max_delta_deg": max(abs(a - b) for a, b in zip(current, targets)),
                "speed_deg_s": args.speed or config.speed_deg_s,
            }
            if args.execute:
                plan["result"] = driver.move_joints_deg(targets, speed_deg_s=args.speed)
            _print(plan)
        elif args.command == "move-linear":
            current = driver.read_state()["tcp_mm_deg"]
            step = math.dist(current[:3], args.target[:3])
            plan = {
                "dry_run": not args.execute,
                "target_mm_deg": list(args.target),
                "current_mm_deg": current,
                "step_mm": step,
                "speed_mm_s": args.speed,
            }
            if args.execute:
                plan["result"] = driver.move_linear_mm_deg(list(args.target), speed_mm_s=args.speed)
            _print(plan)
        elif args.command == "sweep":
            plan = build_plan(config, args.half_range)
            _print({"dry_run": not args.execute, "plan": plan})
            if args.execute:
                records = execute_plan(
                    driver, config, plan, speed_deg_s=args.speed,
                    log_path=Path(config.log_dir) / "real_sweep.jsonl",
                )
                _print({"ok": True, "records": records})
        elif args.command == "home":
            plan = {
                "dry_run": not args.execute,
                "joints_target_deg": list(HOME_DEG),
                "speed_deg_s": args.speed or config.speed_deg_s,
            }
            if args.execute:
                plan["result"] = driver.move_joints_deg(list(HOME_DEG), speed_deg_s=args.speed)
            _print(plan)
        elif args.command == "run":
            from .dora_node import run_node
            return run_node(args.run_config)
        elif args.command == "sim-check":
            _print(check_model(args.model, args.scene))
        return 0
    except (DriverError, ValueError, FileNotFoundError) as exc:
        _print({"ok": False, "error": f"{type(exc).__name__}: {exc}"})
        return 2


if __name__ == "__main__":
    raise SystemExit(cli())
