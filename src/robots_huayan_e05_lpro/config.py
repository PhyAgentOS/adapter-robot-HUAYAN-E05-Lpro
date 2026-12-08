"""Configuration loading for the HUAYAN E05-Lpro adapter."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .constants import (
    DEFAULT_ACC_DEG_S2,
    DEFAULT_MOVE_TIMEOUT_S,
    DEFAULT_SPEED_DEG_S,
    HOME_DEG,
    JOINT_LIMITS_DEG,
    JOINT_NAMES,
    MAX_SPEED_DEG_S,
    SAFE_SWEEP_HALF_RANGE_DEG,
)


@dataclass
class RobotConfig:
    robot_name: str = "huayan_e05_lpro"
    ip: str = "192.0.2.10"
    port: int = 10003
    box_id: int = 0
    rbt_id: int = 0
    tcp_name: str = "TCP"
    ucs_name: str = "Base"
    sdk_path: str = ""
    home_deg: tuple[float, ...] = field(default_factory=lambda: tuple(HOME_DEG))
    limits_deg: tuple[tuple[float, float], ...] = field(
        default_factory=lambda: tuple(JOINT_LIMITS_DEG)
    )
    max_speed_deg_s: tuple[float, ...] = field(default_factory=lambda: tuple(MAX_SPEED_DEG_S))
    safe_sweep_half_range_deg: float = SAFE_SWEEP_HALF_RANGE_DEG
    speed_deg_s: float = DEFAULT_SPEED_DEG_S
    acc_deg_s2: float = DEFAULT_ACC_DEG_S2
    timeout_s: float = DEFAULT_MOVE_TIMEOUT_S
    log_dir: str = "validation_output"

    def __post_init__(self) -> None:
        if len(self.home_deg) != len(JOINT_NAMES):
            raise ValueError(f"home_deg must have {len(JOINT_NAMES)} values")
        if len(self.limits_deg) != len(JOINT_NAMES):
            raise ValueError(f"limits_deg must have {len(JOINT_NAMES)} entries")
        for index, (value, (low, high)) in enumerate(zip(self.home_deg, self.limits_deg), start=1):
            if not low <= value <= high:
                raise ValueError(f"home_deg J{index}={value} outside limit [{low}, {high}]")

    @classmethod
    def from_yaml(cls, path: str | Path) -> "RobotConfig":
        document = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        controller = document.get("controller") or {}
        frames = document.get("frames") or {}
        sdk = document.get("sdk") or {}
        joints = document.get("joints") or {}
        motion = document.get("motion") or {}
        logging_cfg = document.get("logging") or {}
        return cls(
            robot_name=str(document.get("robot_name") or "huayan_e05_lpro"),
            ip=str(controller.get("ip") or "192.0.2.10"),
            port=int(controller.get("port") or 10003),
            box_id=int(controller.get("box_id") or 0),
            rbt_id=int(controller.get("rbt_id") or 0),
            tcp_name=str(frames.get("tcp_name") or "TCP"),
            ucs_name=str(frames.get("ucs_name") or "Base"),
            sdk_path=str(sdk.get("path") or ""),
            home_deg=tuple(float(v) for v in (joints.get("home_deg") or HOME_DEG)),
            limits_deg=tuple(
                (float(pair[0]), float(pair[1]))
                for pair in (joints.get("limits_deg") or JOINT_LIMITS_DEG)
            ),
            max_speed_deg_s=tuple(
                float(v) for v in (joints.get("max_speed_deg_s") or MAX_SPEED_DEG_S)
            ),
            safe_sweep_half_range_deg=float(
                joints.get("safe_sweep_half_range_deg", SAFE_SWEEP_HALF_RANGE_DEG)
            ),
            speed_deg_s=float(motion.get("speed_deg_s", DEFAULT_SPEED_DEG_S)),
            acc_deg_s2=float(motion.get("acc_deg_s2", DEFAULT_ACC_DEG_S2)),
            timeout_s=float(motion.get("timeout_s", DEFAULT_MOVE_TIMEOUT_S)),
            log_dir=str(logging_cfg.get("dir") or "validation_output"),
        )

    def with_env(self) -> "RobotConfig":
        """Apply HUAYAN_* environment overrides (real machine config stays out of git)."""
        overrides: dict[str, Any] = {}
        if os.environ.get("HUAYAN_IP"):
            overrides["ip"] = os.environ["HUAYAN_IP"]
        if os.environ.get("HUAYAN_PORT"):
            overrides["port"] = int(os.environ["HUAYAN_PORT"])
        if os.environ.get("HUAYAN_BOX_ID"):
            overrides["box_id"] = int(os.environ["HUAYAN_BOX_ID"])
        if os.environ.get("HUAYAN_RBT_ID"):
            overrides["rbt_id"] = int(os.environ["HUAYAN_RBT_ID"])
        if os.environ.get("HUAYAN_TCP"):
            overrides["tcp_name"] = os.environ["HUAYAN_TCP"]
        if os.environ.get("HUAYAN_UCS"):
            overrides["ucs_name"] = os.environ["HUAYAN_UCS"]
        if os.environ.get("HUAYAN_SDK_PATH"):
            overrides["sdk_path"] = os.environ["HUAYAN_SDK_PATH"]
        if not overrides:
            return self
        return RobotConfig(**{**self.__dict__, **overrides})

    def joint_limit_deg(self, index: int) -> tuple[float, float]:
        return self.limits_deg[index]

    def clip_joints_deg(self, joints_deg: list[float]) -> list[float]:
        return [
            max(low, min(high, float(value)))
            for value, (low, high) in zip(joints_deg, self.limits_deg)
        ]
